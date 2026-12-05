"""Compose the Retriever, business rules and LLMClient for campus Q&A."""
from __future__ import annotations

import asyncio
import logging
import math
import re
from collections.abc import Callable, Iterable
from datetime import date
from functools import partial
from pathlib import Path
from uuid import UUID, uuid4

from pydantic import ValidationError

from backend.contracts.models import (
    AgentRequest, AgentResult, AnswerMode, AnswerStatus, DocumentMetadata, DocumentPackage,
    ChunkIndexStatus, IndexingStatus, LLMResult, LLMRole, ParsedChunk, RetrievalRequest,
    RetrievedChunk, RetrievalStatus, SourceVerificationStatus,
    TimelinessVerificationStatus, WarningItem,
)
from backend.contracts.protocols import LLMClient, Retriever
from backend.retrieval import local as local_retrieval
from backend.services.agent_generation import (
    scholarship_conditions, scholarship_selection_fact, selection_request, verify_selection, Evidence, GenerationAbstained, generation_request, requested_facts, supports_fact, verify_answer,
)
from backend.services.agent_policy_context import (
    PolicyScope, _R3_CATEGORY, _R4_CATEGORY, contextual_request, recruitment_excerpt_deadlines,
    recruitment_rule_request, separate_live_lab_quota,
)
from backend.services.agent_public_lab_history import (
    PublicLabBatch, PublicLabDirectoryConflict, PublicLabVersionConflict, coalesce_public_lab_versions,
    has_lab_directory, indexed_version_chunks, lab_contact_values, public_lab_batch, public_lab_directory, public_lab_index,
)
from backend.services.alpha_business_rules import (
    QUESTION_TOPIC, QUESTION_RESOURCE_TYPE, VolunteerScoreKind, VolunteerScoringRequest,
    contextual_volunteer_request, volunteer_scoring_evidence, format_volunteer_hours,
    is_lab_admission_question,
    volunteer_scoring_request, volunteer_service_raw_score,
)
from backend.services.errors import KnowledgeBaseUnavailableError, LLMTimeoutError, LLMUnavailableError, ServiceError
from backend.services.resource_team_names import r3_team_names

logger = logging.getLogger(__name__)
ClarificationRule = Callable[[AgentRequest], str | None]
EvidenceCheck = Callable[[AgentRequest, RetrievedChunk], bool]


def _human_approved(metadata: DocumentMetadata) -> bool:
    return (isinstance(metadata.temporal_notes, dict)
            and metadata.temporal_notes.get("human_approved") is True)


_TOPIC = re.compile(r"奖学金|综评|综合素质|学分|推免|保研|转专业|辅修|选课|重修|学位|毕业|学生证|学籍|课程|英语|竞赛|创新创业|实验室|学院资源|培养方案|办事渠道|青禾计划")
_YEAR = re.compile(r"20\d{2}(?!\s*级)|本学年|本学期|今年|这学期|当前学年|去年|前年|上学年")
_GRADE = re.compile(r"20\d{2}\s*级|大[一二三四五]|[一二三四五]年级")
_PERSONAL = re.compile(r"我|本人|能否|有没有资格|是否符合|能不能")


def _user_context(request: AgentRequest) -> str:
    """Only user turns can supply missing slots; assistant prose is not evidence."""
    previous = [turn.content for turn in request.history if turn.role == LLMRole.USER]
    return "\n".join([*previous, request.query])


def default_clarification_rule(request: AgentRequest) -> str | None:
    """Default for direct callers. The runtime injects the business rules."""
    context = _user_context(request)
    if not (_TOPIC.search(context) or r3_team_names(context)):
        return "请问你具体咨询哪项学校政策或办理事项？"
    if re.search(r"奖学金|综评|综合素质", context) and not _YEAR.search(context):
        return "请问你咨询的是哪一学年的评定？"
    if _PERSONAL.search(context) and not _GRADE.search(context):
        return "请问你是哪个入学年级的学生？"
    return None



def _insufficient(code: str, message: str) -> AgentResult:
    return AgentResult(
        status=AnswerStatus.INSUFFICIENT_EVIDENCE,
        answer=message,
        answer_mode=AnswerMode.INSUFFICIENT_DATA,
        warnings=[WarningItem(code=code, message=message)],
    )


def _lab_batch_question(
    scope: PolicyScope, batches: dict[PublicLabBatch, list[Evidence]],
) -> AgentResult:
    if len({batch.year for batch in batches}) == 1:
        labels = "、".join(batch.name for batch in batches if batch.name)
        question = f"你想查第几批实验室资料？可选批次为{labels}。"
    else:
        question = "你想查哪一年度的实验室资料？"
        if scope.public_batch_name:
            question = f"你想查哪一年度的{scope.public_batch_name}实验室资料？"
    return AgentResult(status=AnswerStatus.NEEDS_CLARIFICATION, clarifying_question=question)


class AgentWorkflow:
    """Apply the source and time gates before consulting the injected business rules."""

    def __init__(
        self,
        retriever: Retriever,
        llm_client: LLMClient,
        *,
        clarification_rule: ClarificationRule = default_clarification_rule,
        evidence_check: EvidenceCheck | None = None,
        top_k: int = 5,
        timeout_seconds: float = 30.0,
        max_evidence_chars: int = 24000,
        today: Callable[[], date] = date.today,
    ) -> None:
        # Reuse the contract for top_k validation; do not duplicate its bounds.
        RetrievalRequest(query="configuration", top_k=top_k)
        if not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive and finite")
        if max_evidence_chars < 1:
            raise ValueError("max_evidence_chars must be positive")
        if not callable(clarification_rule):
            raise ValueError("clarification_rule must be callable")
        if evidence_check is not None and not callable(evidence_check):
            raise ValueError("evidence_check must be callable")
        self.retriever = retriever
        self.llm_client = llm_client
        self.clarification_rule = clarification_rule
        self.evidence_check = evidence_check
        self.top_k = top_k
        self.timeout_seconds = timeout_seconds
        self.max_evidence_chars = max_evidence_chars
        self.today = today

    async def run(self, request: AgentRequest) -> AgentResult:
        request = contextual_volunteer_request(request) or contextual_request(request)
        remaining_query = separate_live_lab_quota(request)
        if remaining_query is None:
            return await self._run(request)

        code = "LIVE_LAB_QUOTA_UNVERIFIED"
        message = "暂无经过核验的实时剩余名额，请以实验室或学院当前通知为准。"
        if not remaining_query:
            return _insufficient(code, message)

        history = []
        for turn in request.history:
            remaining = separate_live_lab_quota(request.model_copy(update={"query": turn.content, "history": history}))
            if remaining is None:
                history.append(turn)
            elif remaining:
                history.append(turn.model_copy(update={"content": remaining}))
        result = await self._run(
            request.model_copy(update={"query": remaining_query, "history": history}), allow_public_history=False,
        )
        return result.model_copy(update={
            "answer": f"{result.answer}\n\n{message}" if result.answer else None,
            "warnings": [*result.warnings, WarningItem(code=code, message=message)],
        })

    async def _run(self, request: AgentRequest, *, allow_public_history: bool = True) -> AgentResult:
        scope = PolicyScope.from_request(request, self.today())
        if scope.unresolved_current_lab_contact:
            return _insufficient("NO_ELIGIBLE_EVIDENCE", "没有能确认该实验室当前联系人的已审核招募通知。")
        try:
            question = self.clarification_rule(request.model_copy(deep=True))
            if (question in {QUESTION_TOPIC, QUESTION_RESOURCE_TYPE}
                    and (scope.public_lab is not None or scope.lab_recruitment is not None)):
                # A bare lab alias (for example "EDA研究什么") is already a
                # complete S4 public-lab question in the business layer; do not
                # let the generic scenario fallback ask for an unrelated topic.
                question = None
            if question is not None and (not isinstance(question, str) or not question.strip()):
                raise ValueError("Clarification rule must return a nonblank question or None")
        except Exception:
            logger.warning("Clarification rule failed; request_id=%s", request.request_id)
            return _insufficient("CLARIFICATION_RULE_FAILED", "必要信息检查暂时不可用，本次不生成政策答案。")
        directory = scope.public_lab is not None and scope.public_lab.subject is None
        check_public_index = bool(scope.lab_contact or scope.lab_recruitment or directory or (
            allow_public_history and scope.public_lab and (
                scope.infer_public_history or scope.periods or scope.public_batch_name
            )
        ))
        if (not question and scope.historical and not scope.periods and not scope.current
                and not scope.lab_contact and scope.lab_recruitment is None
                and not is_lab_admission_question(scope.fact_question)):
            question = "请问你想查哪一年或哪一学年的历史资料？"
        if question:
            return AgentResult(
                status=AnswerStatus.NEEDS_CLARIFICATION,
                clarifying_question=question.strip(),
            )

        volunteer = volunteer_scoring_request(request)
        context = _user_context(request)
        if self.evidence_check is None and (volunteer or scope.historical or scope.asks_deadline or scope.needs_window
                                            or _PERSONAL.search(context) or re.search(r"冲突|矛盾", context)):
            return _insufficient("APPLICABILITY_NOT_VERIFIED", "本次无法核验资料的适用范围、历史版本或办理期限。")

        try:
            retrieval_request = RetrievalRequest(query=context, top_k=self.top_k)
        except ValidationError:
            return _insufficient("RETRIEVAL_QUERY_TOO_LONG", "问题与用户历史合计超过检索接口的 2000 字符限制，请缩短问题或开启新会话。")

        try:
            raw_chunks = await asyncio.wait_for(
                self.retriever.retrieve(retrieval_request), self.timeout_seconds,
            )
        except Exception:
            logger.warning("Retriever failed; request_id=%s", request.request_id)
            return _insufficient("RETRIEVAL_UNAVAILABLE", "检索服务暂时不可用，无法取得可靠证据，请稍后重试。")

        try:
            if not isinstance(raw_chunks, list):
                raise ValueError("Retriever must return list[RetrievedChunk]")
            evidence: list[Evidence] = []
            closed_notices: list[Evidence] = []
            seen: dict[UUID, RetrievedChunk] = {}
            versions: dict[UUID, UUID] = {}
            version_documents: dict[UUID, UUID] = {}
            documents: dict[UUID, str] = {}
            records: dict[str, UUID] = {}
            evidence_chars = 0
            for raw in raw_chunks:
                # model_copy/model_construct can bypass validators. Revalidate a
                # snapshot and apply gates again even if an adapter returns models.
                if not isinstance(raw, RetrievedChunk):
                    raise ValueError("Unexpected retrieval item type")
                snapshot = raw.model_dump()
                # Validate the public base contract even for a typed extension,
                # then retain that extension for the business owner's callback.
                RetrievedChunk.model_validate({
                    key: value for key, value in snapshot.items()
                    if key in RetrievedChunk.model_fields
                })
                chunk = type(raw).model_validate(snapshot)
                if chunk.chunk_id in seen:
                    if chunk != seen[chunk.chunk_id]:
                        raise ValueError("Conflicting duplicate chunk identity")
                    continue
                seen[chunk.chunk_id] = chunk
                if check_public_index:
                    continue
                eligible = self._eligible(request, chunk, scope)
                if eligible is None:
                    continue
                if eligible.recruitment_closed:
                    if len(chunk.content) <= self.max_evidence_chars:
                        closed_notices.append(eligible)
                    continue
                record_code = eligible.metadata.record_code
                if (documents.get(chunk.document_id, record_code) != record_code
                        or records.get(record_code, chunk.document_id) != chunk.document_id
                        or version_documents.get(chunk.version_id, chunk.document_id) != chunk.document_id):
                    raise ValueError("Conflicting document identity")
                if chunk.document_id in versions and versions[chunk.document_id] != chunk.version_id:
                    return _insufficient("POLICY_VERSION_CONFLICT", "同一文档有多个符合时间范围的版本，需核对版本关系后才能回答。")
                versions[chunk.document_id] = chunk.version_id
                version_documents[chunk.version_id] = chunk.document_id
                documents[chunk.document_id] = record_code
                records[record_code] = chunk.document_id
                evidence_chars += len(chunk.content)
                if evidence_chars > self.max_evidence_chars or len(evidence) >= self.top_k:
                    return _insufficient("EVIDENCE_BUDGET_EXCEEDED", "检索结果超出工作流证据预算，请缩小问题范围后重试。")
                evidence.append(eligible)
        except Exception:
            logger.warning("Evidence validation failed; request_id=%s", request.request_id)
            return _insufficient("INVALID_RETRIEVAL_RESULT", "检索结果不符合公共契约或存在片段冲突，本次不生成政策答案。")

        public_batch = None
        batch_warnings = []
        if check_public_index:
            if self.evidence_check is None:
                return _insufficient("APPLICABILITY_NOT_VERIFIED", "本次无法核验实验室资料的适用范围。")
            metadata_conflicts: set[str] = set()
            try:
                batches = self._public_lab_evidence(
                    request, scope, seen, allow_history=allow_public_history, metadata_conflicts=metadata_conflicts,
                )
            except PublicLabVersionConflict:
                logger.warning("Public lab source version conflict; request_id=%s", request.request_id)
                return _insufficient("POLICY_VERSION_CONFLICT", "同一份实验室资料的可用版本内容不一致，需核对版本后再回答。")
            except Exception:
                logger.warning("Public lab batch lookup failed; request_id=%s", request.request_id)
                return _insufficient("PUBLIC_LAB_INDEX_UNAVAILABLE", "无法完整枚举已审核的实验室资料，暂无法核验可用批次。")
            if metadata_conflicts:
                logger.warning("BATCH_METADATA_CONFLICT request_id=%s version_ids=%s",
                               request.request_id, sorted(metadata_conflicts))
                batch_warnings.append(WarningItem(
                    code="BATCH_METADATA_CONFLICT", message="资料批次标注与原文不一致，按原文认定，请核对元数据。",
                ))
            if batches:
                if scope.lab_contact:
                    result = self._answer_lab_contacts(scope, batches)
                    return result.model_copy(update={"warnings": [*result.warnings, *batch_warnings]})
                if len(batches) > 1:
                    if scope.lab_recruitment is not None:
                        result = _insufficient(
                            "LAB_RECRUITMENT_BATCH_AMBIGUOUS",
                            "库内存在多个相关实验室报名批次，且未指定年度或批次，无法唯一确定应使用的通知。",
                        )
                    else:
                        result = _lab_batch_question(scope, batches)
                    return result.model_copy(update={"warnings": [*result.warnings, *batch_warnings]})
                public_batch, public_evidence = next(iter(batches.items()))
                if directory:
                    result = self._answer_public_lab_directory(public_batch, public_evidence)
                    return result.model_copy(update={"warnings": [*result.warnings, *batch_warnings]})
                subject = getattr(scope.lab_recruitment or scope.public_lab, "subject", None)
                rows = {match.group(1): match.group(2) for item in public_evidence
                        if (match := re.match(r"## R[34]·实验室序号(\d+)·([^\n]+)", item.chunk.content))}
                if subject and subject != "青禾计划实验室" and len(rows) > 1:
                    return AgentResult(status=AnswerStatus.NEEDS_CLARIFICATION,
                                       clarifying_question="历史资料中有多个匹配记录，请指定原表序号：" +
                                       "；".join(f"{number}：{name}" for number, name in sorted(rows.items())))
                for item in public_evidence[:self.top_k]:
                    if evidence_chars + len(item.chunk.content) > self.max_evidence_chars:
                        break
                    evidence.append(item)
                    evidence_chars += len(item.chunk.content)
                if not evidence:
                    return _insufficient("EVIDENCE_BUDGET_EXCEEDED", "实验室资料片段超出证据预算，请缩小问题范围后重试。")

        complete_scholarship = scholarship_conditions(context)
        if complete_scholarship:
            try:
                evidence = self._scholarship_condition_evidence(request, scope)
            except Exception:
                return _insufficient("REQUESTED_FACT_NOT_FOUND", "无法核验完整参评条款，暂无法确认申请条件。")

        dimension = scholarship_selection_fact(context)
        if dimension is not None and not complete_scholarship and isinstance(self.retriever, local_retrieval.LocalBM25Retriever):
            try:
                expanded = self._scholarship_condition_evidence(request, scope)
                evidence = [item for item in expanded if supports_fact(dimension, item.chunk.content)]
            except Exception:
                return _insufficient("REQUESTED_FACT_NOT_FOUND", "无法核验对应奖项的完整政策来源，暂无法确认。")

        if not evidence:
            if closed_notices:
                return self._answer_closed_recruitment(request, scope, closed_notices)
            result = _insufficient("NO_ELIGIBLE_EVIDENCE", "未找到通过审核且符合本次问题适用范围和时间的资料，无法给出确定结论。")
            return result.model_copy(update={"warnings": [*result.warnings, *batch_warnings]})
        if not check_public_index and self._local_version_conflict(request, scope, evidence):
            return _insufficient("POLICY_VERSION_CONFLICT", "同一文档有多个符合时间范围的版本，需核对版本关系后才能回答。")
        if volunteer:
            return self._answer_volunteer_scoring(request, volunteer, evidence)
        fact_question = scope.fact_question
        if any("国家奖学金" in turn.content for turn in request.history):
            fact_question = "国家奖学金 " + fact_question
        facts = requested_facts(fact_question, recruitment_deadline=scope.asks_recruitment_deadline)
        if facts and not any(supports_fact(fact, item.chunk.content) for fact in facts for item in evidence):
            return _insufficient("REQUESTED_FACT_NOT_FOUND", "通过审核的资料未载明所询问的具体信息，暂无法确认。")

        # A fresh namespace per invocation rejects IDs copied from another turn,
        # even when the request UUID or the retrieved chunks are the same.
        namespace = uuid4().hex
        evidence_by_id = {f"E{index}-{namespace}": item for index, item in enumerate(evidence, 1)}
        prompt = generation_request(request.query, [turn.content for turn in request.history], evidence_by_id)
        selection_fact = scholarship_selection_fact(context)
        # The structured row schema supplies a field-level coverage check, while
        # the public index has already enforced category, batch and lab identity.
        if selection_fact is None and check_public_index and evidence:
            if scope.public_lab is not None and scope.public_lab.subject is not None:
                selection_fact = re.compile(r"实验室简介[^\n]*[：:]\s*\n(?!无(?:\s|$))\S")
            elif scope.lab_recruitment is not None:
                selection_fact = (re.compile(r"计划接收人数 接收条件[^\n]*[：:]\s*\n(?!无(?:\s|$))\S")
                                  if re.search(r"接收条件|当时.*条件", request.query)
                                  else re.compile(r"本批报名及选拔流程（官方通知原文，历史流程）：[\s\S]*报名方式[：:][^\n]+"))
            if selection_fact is not None and not all(supports_fact(selection_fact, item.chunk.content) for item in evidence):
                selection_fact = None

        if selection_fact is not None:
            prompt = selection_request(prompt, complete_bundle=complete_scholarship)
        try:
            generated = await asyncio.wait_for(
                self.llm_client.generate(prompt), self.timeout_seconds,
            )
        except ServiceError:
            # Preserve the backend adapter's sanitized error code and HTTP status.
            raise
        except (asyncio.TimeoutError, TimeoutError) as exc:
            raise LLMTimeoutError() from exc
        except Exception as exc:
            logger.warning("LLM failed; request_id=%s", request.request_id)
            raise LLMUnavailableError() from exc

        try:
            if not isinstance(generated, LLMResult):
                raise ValueError("LLMClient must return LLMResult")
            generated = LLMResult.model_validate(generated.model_dump())
            answer, selected, partial = (verify_selection(generated.content, evidence_by_id, selection_fact, facts, complete_bundle=complete_scholarship)
                                         if selection_fact is not None else verify_answer(generated.content, evidence_by_id, facts))
        except GenerationAbstained:
            return _insufficient("NO_ELIGIBLE_EVIDENCE", "未找到能直接支持本次问题答案的资料，暂无法确认。")
        except (ValueError, TypeError, RecursionError) as exc:
            reasons = {"Answer differs from the selected evidence", "Invalid generation shape",
                       "Unknown or repeated evidence ID", "Answer contains unsupported extra text",
                       "Selected evidence does not cover the requested facts",
                       "Expected a new line between answer passages", "No usable evidence IDs",
                       "Blank or invalid answer", "Repeated JSON key"}
            reason = str(exc) if type(exc) is ValueError and str(exc) in reasons else "invalid_generation_payload"
            kind = "ValueError" if isinstance(exc, ValueError) else "TypeError" if isinstance(exc, TypeError) else "RecursionError"
            logger.warning("Generation rejected; request_id=%s exception_type=%s reason=%s",
                           request.request_id, kind, reason)
            return _insufficient("UNSUPPORTED_GENERATION", "模型未返回能由本次资料核对的答案和有效引用，暂时无法确认。")

        if complete_scholarship:
            try:
                fresh_bundle = self._scholarship_condition_evidence(request, PolicyScope.from_request(request, self.today()))
                if fresh_bundle != selected:
                    return _insufficient("EVIDENCE_APPROVAL_CHANGED", "完整参评条款已改变，本次不生成政策答案。")
            except Exception:
                return _insufficient("EVIDENCE_APPROVAL_CHANGED", "完整参评条款无法复核，本次不生成政策答案。")

        # Recheck the same index and rule after the await. A review can be
        # withdrawn or a notice can close while the model is running.
        if not self._evidence_unchanged(
            request, selected, public_batch=public_batch, check_public_index=check_public_index,
            allow_history=allow_public_history,
        ):
            return _insufficient("EVIDENCE_APPROVAL_CHANGED", "引用资料或适用状态已改变，本次不生成政策答案。")

        mode = AnswerMode.CURRENT_POLICY
        warnings = batch_warnings
        if any(item.mode == AnswerMode.HISTORICAL for item in selected):
            if any(item.mode != AnswerMode.HISTORICAL for item in selected):
                return _insufficient("POLICY_PERIOD_CONFLICT", "资料涉及不同的政策时效，请分别查询历史和现行政策。")
            mode = AnswerMode.HISTORICAL
            periods = "、".join(dict.fromkeys(item.period for item in selected if item.period))
            replaced = any(item.metadata.timeliness_verification_status == TimelinessVerificationStatus.SUPERSEDED
                           for item in selected)
            note = "其中有政策版本已被替代。" if replaced else "相关通知已结束或仅保留历史效力。"
            if all(scope.expired_team_registration_mode(item.metadata) for item in selected):
                note = "所引通知对应年度的报名已截止。"
            message = f"以下为{periods}历史资料。{note}请勿用于当前办理。"
            if scope.public_lab is not None or scope.lab_recruitment is not None:
                if public_batch is not None:
                    periods = public_batch.label(selected)
                message = f"以下为{periods}历史资料所反映的实验室情况，不代表当前状态。"
            answer = f"{message}\n\n{answer}"
            warnings.append(WarningItem(code="HISTORICAL_POLICY", message=message))
        elif any(item.mode == AnswerMode.PROCEDURE_REFERENCE for item in selected):
            mode = AnswerMode.PROCEDURE_REFERENCE
        if partial:
            warnings.append(WarningItem(code="PARTIAL_EVIDENCE", message="可核验资料仅覆盖部分问题。"))
        return AgentResult(
            status=AnswerStatus.ANSWERED,
            answer=answer,
            answer_mode=mode,
            citations=[item.citation() for item in selected],
            warnings=warnings,
        )

    def _answer_volunteer_scoring(
        self, request: AgentRequest, scoring: VolunteerScoringRequest, evidence: list[Evidence],
    ) -> AgentResult:
        by_kind = {}
        for item in evidence:
            for kind in volunteer_scoring_evidence(item.metadata.record_code, item.chunk, scoring):
                by_kind.setdefault(kind, item)
        if not scoring.kinds or scoring.invalid_hours or not scoring.kinds <= by_kind.keys():
            return _insufficient("VOLUNTEER_SCORING_NOT_VERIFIED", "缺少支持本次志愿服务计分问题的已审核资料。")
        selected = []
        for kind in VolunteerScoreKind:
            item = by_kind.get(kind)
            if item is not None and item not in selected:
                selected.append(item)
        if not self._evidence_unchanged(request, selected):
            return _insufficient("EVIDENCE_APPROVAL_CHANGED", "引用资料或适用状态已改变，本次不生成政策答案。")

        answer = ["以下适用于 2027 届推免推荐资格方案。"]
        warnings = []
        if selected[0].mode == AnswerMode.HISTORICAL:
            answer.append("本届方案为历史资料，当期办理已结束。")
            warnings.append(WarningItem(code="HISTORICAL_POLICY", message="仅供 2027 届历史口径参考。"))
        if VolunteerScoreKind.RAW in by_kind:
            if scoring.raw_max:
                scores = f"原始分最高档为 {volunteer_service_raw_score(60)} 分（60 小时及以上）"
            elif scoring.hours:
                scores = "；".join(
                    f"{format_volunteer_hours(hours)} 小时的原始分为 {volunteer_service_raw_score(hours)} 分"
                    for hours in scoring.hours
                )
            else:
                scores = "0 ≤ h < 30 计 2 分，30 ≤ h < 60 计 4 分，h ≥ 60 计 6 分（h 的单位为小时）"
            answer.append(f"按组长确认的项目解释口径，志愿服务{scores}。各档不重复累加。"
                          "区间端点是项目解释，官方原文未明确采用左闭右开区间。")
        if VolunteerScoreKind.PERCENT in by_kind:
            answer.append("志愿服务百分制成绩 =（60 + 个人志愿服务原始分）÷"
                          "（60 + 本专业推免入围学生的志愿服务最高原始分）× 100。"
                          "计算具体成绩需要这两项原始分。")
        if VolunteerScoreKind.WEIGHT in by_kind:
            answer.append("0.3% 是换算为百分制后的志愿服务成绩计入综合测评总成绩的权重，"
                          "不能直接用志愿服务原始分乘以 0.3% 得出总评贡献。")
        return AgentResult(
            status=AnswerStatus.ANSWERED, answer="\n\n".join(answer), answer_mode=selected[0].mode,
            citations=[item.citation() for item in selected], warnings=warnings,
        )

    def _answer_public_lab_directory(self, batch: PublicLabBatch, evidence: list[Evidence]) -> AgentResult:
        try:
            directory = public_lab_directory(evidence)
        except PublicLabDirectoryConflict:
            return _insufficient("PUBLIC_LAB_DIRECTORY_CONFLICT", "同一原表记录的序号或实验室名称不一致，需核对资料后再回答。")
        if not directory:
            return _insufficient("NO_ELIGIBLE_EVIDENCE", "暂无可核验的实验室名称。")
        names, citations = [], []
        for number, name, items in directory[:self.top_k]:
            names.append(f"- {name}" + (f"（原表序号 {number}）" if number else ""))
            for item in items:
                citation = item.citation().model_copy(update={"excerpt": name})
                if citation not in citations:
                    citations.append(citation)
        message = f"已核验 {len(directory)} 条实验室记录，以下列出 {len(names)} 条，完整资料见来源。"
        warnings = []
        if evidence[0].mode == AnswerMode.HISTORICAL:
            historical = f"以下为{batch.label(evidence)}历史名录，不代表当前状态。"
            message = historical + message
            warnings.append(WarningItem(code="HISTORICAL_POLICY", message=historical))
        return AgentResult(
            status=AnswerStatus.ANSWERED, answer="\n\n".join((message, "\n".join(names))),
            answer_mode=evidence[0].mode, citations=citations, warnings=warnings,
        )

    def _answer_lab_contacts(
        self, scope: PolicyScope, batches: dict[PublicLabBatch, list[Evidence]],
    ) -> AgentResult:
        assert scope.lab_contact is not None
        contacts, selected = [], []
        for batch, evidence in batches.items():
            values = set()
            per_source: list[dict[str, set[str]]] = []
            for item in evidence:
                fields = lab_contact_values(item.chunk.content, scope.lab_contact.fields)
                if fields - values:
                    selected.append(item)
                    values.update(fields)
                fields_by_key: dict[str, set[str]] = {}
                for key, value in fields:
                    fields_by_key.setdefault(key, set()).add(value)
                per_source.append(fields_by_key)
            # Sources that share one business batch must agree on every contact
            # field. A single source that lists co-contacts stays valid.
            for index, left in enumerate(per_source):
                for right in per_source[index + 1:]:
                    for key in left.keys() & right.keys():
                        if left[key] != right[key] and not left[key] <= right[key] and not right[key] <= left[key]:
                            return _insufficient(
                                "LAB_CONTACT_CONFLICT",
                                "同一批次的多份招募通知所载联系人信息不一致，需核对资料后再回答。",
                            )
            if not values:
                return _insufficient("LAB_CONTACT_NOT_VERIFIED", "相应通知未载明可核验的联系人或联系方式。")
            contacts.append(values)
        if any(values != contacts[0] for values in contacts[1:]):
            if evidence[0].mode == AnswerMode.HISTORICAL:
                return _lab_batch_question(scope, batches)
            if len(batches) > 1:
                # Several current batches are genuinely different sources: ask
                # which one the user means before comparing their contacts.
                # The same batch name may recur across years, so count batches,
                # not distinct names; the helper then asks for the year.
                return _lab_batch_question(scope, batches)
            return _insufficient("LAB_CONTACT_CONFLICT", "可用的现行招募通知所载联系方式不一致。")
        if len(selected) > self.top_k or sum(len(item.chunk.content) for item in selected) > self.max_evidence_chars:
            return _insufficient("EVIDENCE_BUDGET_EXCEEDED", "联系人资料超出证据预算，请缩小查询范围。")
        labels = "、".join(label for batch, items in batches.items() if (label := batch.label(items)))
        answer = "；".join(f"{field}：{'、'.join(sorted(value for key, value in contacts[0] if key == field))}"
                          for field in ("联系人", "电话", "邮箱") if any(key == field for key, _ in contacts[0]))
        warnings = []
        if evidence[0].mode == AnswerMode.HISTORICAL:
            message = f"以下为{labels}通知所载信息，均为历史资料，不代表当前联系人或联系方式。"
            warnings.append(WarningItem(code="HISTORICAL_POLICY", message=message))
        else:
            deadlines = {item.metadata.deadline_on for items in batches.values() for item in items}
            if len(deadlines) != 1 or None in deadlines:
                return _insufficient("LAB_CONTACT_CONFLICT", "可用的现行招募通知所载截止日期不一致或缺失。")
            deadline = next(iter(deadlines))
            try:
                source_dates = {
                    value for item in selected
                    for value in recruitment_excerpt_deadlines(item.chunk.content, deadline.year)
                }
                if source_dates - {deadline}:
                    raise ValueError("Recruitment deadline disagrees with the indexed source")
            except ValueError:
                return _insufficient("LAB_CONTACT_CONFLICT", "引用原文与现行招募通知的截止日期不一致。")
            message = f"以下为{labels}已审核招募通知所载信息。"
            if source_dates:
                message += f"报名截止日期为{deadline:%Y-%m-%d}。"
        return AgentResult(
            status=AnswerStatus.ANSWERED, answer=f"{message}\n\n{answer}。",
            answer_mode=evidence[0].mode, citations=[item.citation() for item in selected], warnings=warnings,
        )

    def _public_lab_evidence(
        self, request: AgentRequest, scope: PolicyScope, ranked: dict[UUID, RetrievedChunk], *, allow_history: bool = True,
        metadata_conflicts: set[str] | None = None,
    ) -> dict[PublicLabBatch, list[Evidence]]:
        """Enumerate relevant records, check versions, then group by source batch."""
        question = scope.lab_contact or scope.lab_recruitment or scope.public_lab
        indexed = public_lab_index(
            self.retriever,
            _R3_CATEGORY if (scope.lab_contact or scope.lab_recruitment) else _R4_CATEGORY,
        )
        if indexed is None or question is None:
            raise ValueError("Complete public lab enumeration is unavailable")
        versions: dict[str, dict[str, list[Evidence]]] = {}
        version_sources: dict[UUID, list[ParsedChunk]] = {}
        unknown = False
        for snapshot in indexed:
            hit = ranked.get(snapshot.chunk_id)
            chunk = snapshot.model_copy(update={"score": hit.score}) if hit else snapshot
            item = self._eligible(
                request, chunk, scope,
                inspect_public_history=allow_history and (
                    scope.infer_public_history or bool(scope.periods) or scope.lab_recruitment is not None
                ),
            )
            if item is None:
                continue
            version_sources.setdefault(chunk.version_id, []).append(item.parsed)
            version = versions.setdefault(item.metadata.record_code, {}).setdefault(item.metadata.version_no, [])
            related = question.includes(item.metadata, item.chunk.content)
            row = re.search(r"（原表序号([0-9]+)）$", request.query)
            if row:
                source_row = re.match(r"## R[34]·实验室序号([0-9]+)·", item.chunk.content)
                related = bool(related and source_row and int(source_row[1]) == int(row[1]))
            if related is None:
                unknown |= item.mode == AnswerMode.HISTORICAL
            elif related:
                version.append(item)

        current: dict[PublicLabBatch, list[Evidence]] = {}
        historical: dict[PublicLabBatch, list[Evidence]] = {}
        directory = scope.public_lab is not None and scope.public_lab.subject is None
        for record in versions.values():
            if not any(record.values()):
                continue
            batch_by_version = {
                number: public_lab_batch(
                    items[0], version_items=items, version_sources=version_sources[items[0].chunk.version_id],
                    metadata_conflicts=metadata_conflicts,
                )
                for number, items in record.items() if items
            }
            items = coalesce_public_lab_versions(list(record.values()), batch_by_version)
            batch = batch_by_version[items[0].metadata.version_no]
            if scope.public_batch_name and batch.name != scope.public_batch_name:
                continue
            for item in items:
                groups = historical if item.mode == AnswerMode.HISTORICAL else current
                groups.setdefault(batch, []).append(item)
        if directory and not (scope.periods or scope.public_batch_name):
            current = {batch: items for batch, items in current.items() if has_lab_directory(items)}
        if current and not (scope.periods or scope.public_batch_name):
            groups = current
        elif unknown or any(batch.year is None for batch in historical):
            return {}
        else:
            groups = current or historical
        # An unlabelled source cannot prove another named batch or be attributed
        # to one. Keep it as the year's batch only where no labelled source exists.
        labelled_years = {batch.year for batch in groups if batch.name}
        return {
            batch: sorted(items, key=lambda item: (-item.chunk.score, item.chunk.chunk_id))
            for batch, items in sorted(groups.items(), key=lambda entry: (entry[0].year or 0, entry[0].name or ""))
            if batch.name or batch.year not in labelled_years
        }

    def _scholarship_condition_evidence(self, request: AgentRequest, scope: PolicyScope) -> list[Evidence]:
        """Expand complete semantic articles from one approved policy version."""
        bundles = []
        for metadata in self.retriever.list_document_metadata():
            if "奖学金" not in metadata.title:
                continue
            chunks = indexed_version_chunks(self.retriever, self.retriever.list_parsed_chunks, metadata)
            groups = []
            current = []
            for chunk in chunks:
                body = re.sub(r"^## [^\n]*\n+", "", chunk.content).strip()
                if re.match(r"第[一二三四五六七八九十百]+条", body):
                    if current:
                        groups.append(current)
                    current = []
                current.append((chunk, body))
            if current:
                groups.append(current)
            selected = []
            kinds = set()
            for group in groups:
                heading = group[0][1]
                kind = ("basic" if "基本条件" in heading and "奖学金" in heading else
                        "excluded" if "不具备" in heading and "奖学金" in heading else
                        "award" if re.fullmatch(r"第[一二三四五六七八九十百]+条\s*优秀学生综合奖学金", heading) else None)
                if kind:
                    kinds.add(kind)
                    selected.extend(chunk for chunk, _ in group)
            if kinds != {"basic", "excluded", "award"}:
                continue
            eligible = [self._eligible(request, chunk, scope) for chunk in selected]
            if any(item is None or item.recruitment_closed for item in eligible):
                continue
            if not any("评定标准" in item.chunk.content for item in eligible):
                continue
            if sum(len(item.chunk.content) for item in eligible) > self.max_evidence_chars:
                raise ValueError("Incomplete evidence budget")
            bundles.append(eligible)
        if len(bundles) != 1:
            raise ValueError("Missing or ambiguous complete policy")
        return bundles[0]

    def _local_version_conflict(self, request: AgentRequest, scope: PolicyScope, evidence: list[Evidence]) -> bool:
        if not isinstance(self.retriever, local_retrieval.LocalBM25Retriever):
            return False
        # A conflicting version may be outside the ranked top_k or may have
        # been indexed while Qwen was running. Check only the selected records.
        selected_versions = {item.metadata.record_code: item.metadata.version_no for item in evidence}
        try:
            versions = self.retriever.list_document_metadata()
            if not isinstance(versions, list) or any(not isinstance(item, DocumentMetadata) for item in versions):
                raise ValueError("Unexpected type in the indexed version list")
            for metadata in versions:
                selected_version = selected_versions.get(metadata.record_code)
                if selected_version is None or selected_version == metadata.version_no:
                    continue
                if metadata.retrieval_status != RetrievalStatus.ENABLED or not _human_approved(metadata):
                    continue
                if any(day is not None and day > scope.today for day in (metadata.published_on, metadata.effective_on)):
                    continue
                chunks = indexed_version_chunks(self.retriever, self.retriever.list_parsed_chunks, metadata)
                if any(self._eligible(request, chunk, scope) is not None for chunk in chunks):
                    return True
        except Exception as exc:
            raise KnowledgeBaseUnavailableError("暂时无法核对已审核资料的版本。") from exc
        return False

    def _evidence_unchanged(
        self, request: AgentRequest, selected: list[Evidence], *, public_batch: PublicLabBatch | None = None,
        check_public_index: bool = False, allow_history: bool = True,
    ) -> bool:
        fresh_scope = PolicyScope.from_request(request, self.today())
        if not check_public_index and self._local_version_conflict(request, fresh_scope, selected):
            return False
        try:
            if check_public_index:
                batches = self._public_lab_evidence(
                    request, fresh_scope, {item.chunk.chunk_id: item.chunk for item in selected},
                    allow_history=allow_history,
                )
                if len(batches) != 1:
                    return False
                refreshed = batches.get(public_batch, [])
                return all(item in refreshed for item in selected)
            return all(self._eligible(request, item.chunk, fresh_scope) == item for item in selected)
        except Exception:
            return False

    @staticmethod
    def _deadline_year_context(content: str) -> int | None:
        """Use a year from the cited source body only, never from package metadata.

        Strict D4/U6: the traceable evidence is the retrieved chunk content,
        including any heading it contains.  ``metadata.title`` (and the copy in
        ``RetrievedChunk.title``) is an ingestion label and may be manually
        filled, so it cannot supply a missing year.  The question year and
        ``deadline_on`` remain cross-checks, not sources.
        """
        years = {int(match) for match in re.findall(r"(?<!\d)(20\d{2})\s*年", content)}
        return next(iter(years)) if len(years) == 1 else None

    def _answer_closed_recruitment(
        self, request: AgentRequest, scope: PolicyScope, notices: list[Evidence],
    ) -> AgentResult:
        if self._local_version_conflict(request, scope, notices):
            return _insufficient("POLICY_VERSION_CONFLICT", "同年度招募资料有多个可用版本，需核对版本后再回答。")
        source_notices = []
        try:
            for item in notices:
                if not item.period:
                    continue
                recorded = item.metadata.deadline_on
                source_body = item.chunk.content
                marker = "本批报名及选拔流程（官方通知原文，历史流程）："
                if marker in source_body:
                    source_body = source_body.split(marker, 1)[1]
                default_year = self._deadline_year_context(source_body)
                dates = recruitment_excerpt_deadlines(source_body, default_year)
                if dates and (len(dates) != 1 or (recorded is not None and dates != {recorded})):
                    raise ValueError("Recruitment deadline disagrees with the indexed source")
                if dates:
                    source_notices.append((item, next(iter(dates))))
        except ValueError:
            return _insufficient("POLICY_VERSION_CONFLICT", "招募资料的截止日期与引用原文不一致。")
        if not source_notices:
            return _insufficient("REQUESTED_FACT_NOT_FOUND", "缺少载明该年度招募截止日期的可引用原文。")
        if len({(item.period, deadline) for item, deadline in source_notices}) != 1:
            return _insufficient("POLICY_VERSION_CONFLICT", "同年度招募资料所载的截止情况不一致。")
        notice, deadline = source_notices[0]
        if deadline >= scope.today:
            return _insufficient("POLICY_VERSION_CONFLICT", "招募资料的截止日期与已截止状态不一致。")
        if not self._evidence_unchanged(request, [notice]):
            return _insufficient("EVIDENCE_APPROVAL_CHANGED", "引用资料或适用状态已改变，本次不生成政策答案。")
        period = notice.period or ""
        if period.endswith("年") and not period.endswith("学年"):
            period += "度"
        message = "此处仅说明该年度通知的截止情况。"
        return AgentResult(
            status=AnswerStatus.ANSWERED,
            answer=f"{period}报名已于{deadline.year}年{deadline.month}月{deadline.day}日截止。{message}",
            answer_mode=AnswerMode.HISTORICAL,
            citations=[notice.citation()],
            warnings=[WarningItem(code="HISTORICAL_POLICY", message=message)],
        )

    def _eligible(
        self, request: AgentRequest, chunk: RetrievedChunk, scope: PolicyScope, *, inspect_public_history: bool = False,
    ) -> Evidence | None:
        basic = (
            chunk.retrieval_status == RetrievalStatus.ENABLED
            and chunk.source_verification_status == SourceVerificationStatus.VERIFIED
            and (chunk.effective_on is None or chunk.effective_on <= scope.today)
            and (chunk.published_on is None or chunk.published_on <= scope.today)
            and math.isfinite(chunk.score)
            and bool(chunk.title.strip() and chunk.content.strip() and chunk.source_url.strip())
        )
        if not basic:
            return None
        metadata_lookup = getattr(self.retriever, "get_document_metadata", None)
        parsed_lookup = getattr(self.retriever, "get_parsed_chunk", None)
        if not callable(metadata_lookup) or not callable(parsed_lookup):
            return None
        try:
            metadata = metadata_lookup(chunk.version_id)
            parsed = parsed_lookup(chunk.chunk_id)
            if not isinstance(metadata, DocumentMetadata) or not isinstance(parsed, ParsedChunk):
                return None
            metadata = DocumentMetadata.model_validate(metadata.model_dump())
            parsed = ParsedChunk.model_validate(parsed.model_dump())
            if isinstance(self.retriever, local_retrieval.LocalBM25Retriever) and (
                chunk.document_id, chunk.version_id, chunk.file_id, chunk.chunk_id
            ) != local_retrieval.local_index_chunk_ids(metadata, parsed):
                return None
            matches_metadata = all(
                getattr(metadata, field) == getattr(chunk, field)
                for field in ("title", "source_url", "publisher", "published_on", "effective_on",
                              "retrieval_status", "source_verification_status", "timeliness_verification_status")
            )
            matches_chunk = all(getattr(parsed, field) == getattr(chunk, field)
                                for field in ("content", "locator", "original_locator"))
            if (not matches_metadata or not matches_chunk or not _human_approved(metadata)
                    or parsed.index_status in {ChunkIndexStatus.DISABLED, ChunkIndexStatus.FAILED}
                    or not parsed.source_file_key.strip()):
                return None
            if not scope.current_recruitment_matches(metadata, chunk.content):
                return None
            scope_result = scope.evidence_mode(metadata, inspect_public_history=inspect_public_history)
            closed_period = None
            if scope_result is None and self.evidence_check is not None:
                closed_period = scope.closed_recruitment_period(metadata, chunk.content)
                if closed_period:
                    scope_result = AnswerMode.HISTORICAL, closed_period
                else:
                    scope_result = scope.expired_team_registration_mode(metadata)
        except Exception:
            return None
        if scope_result is None or (metadata.applicability_raw is None and self.evidence_check is None):
            return None
        if (scope_result[0] == AnswerMode.PROCEDURE_REFERENCE and scope.current
                and metadata.category_name == _R3_CATEGORY and is_lab_admission_question(scope.fact_question)):
            scope_result = AnswerMode.CURRENT_POLICY, scope_result[1]
        if (not inspect_public_history and scope.public_lab is not None
                and (scope.public_lab.subject is None or scope.infer_public_history or scope.periods
                     or scope_result[0] == AnswerMode.HISTORICAL)
                and scope.public_lab.includes(metadata, chunk.content) is not True):
            return None
        if self.evidence_check is not None:
            rule_request = recruitment_rule_request(request, metadata, chunk.content)
            applicable = self.evidence_check(rule_request.model_copy(deep=True), chunk.model_copy(deep=True))
            if not isinstance(applicable, bool):
                raise ValueError("Evidence rule must return bool")
            if not applicable:
                return None
        return Evidence(chunk, metadata, *scope_result, parsed=parsed, recruitment_closed=bool(closed_period))


async def create_alpha_workflow(
    packages: Iterable[DocumentPackage] | None = None,
    *,
    file_root: Path,
    retriever: Retriever | None = None,
    corpus_dir: Path | None = None,
    llm_client: LLMClient | None = None,
    clarification_rule: ClarificationRule | None = None,
    evidence_check: EvidenceCheck | None = None,
    top_k: int = 5,
    timeout_seconds: float = 30.0,
    max_evidence_chars: int = 24000,
    today: Callable[[], date] = date.today,
) -> AgentWorkflow:
    """Assemble the real local retriever, business callbacks and Qwen adapter.

    The default rule module is owned by the business team. A missing module is
    a configuration error, never a silent fallback to the legacy demo rules.
    Explicit callbacks/client support owner handoff and labelled offline tests.
    With no explicit source, use PR #35's approved loader and check its report.
    Direct packages must also carry human_approved is True; indexing is not approval.
    Injected retrievers must expose approved metadata for every accepted version.
    Inject the result with create_app(agent_service=workflow,
    llm_client=workflow.llm_client). The caller loads its approved package list.
    """
    from importlib import import_module

    from backend.services.errors import LLMConfigurationError
    from backend.services.qwen_client import create_qwen_client_from_env

    if sum(source is not None for source in (packages, retriever, corpus_dir)) > 1:
        raise ValueError("Provide only one of packages, retriever or corpus_dir")
    if (clarification_rule is None) != (evidence_check is None):
        raise ValueError("Provide both business callbacks or neither")
    if packages is not None:
        # Validate the entire input before indexing anything or creating a model
        # client. Never turn an enabled flag into an implicit human approval.
        packages = [DocumentPackage.model_validate(package.model_dump()) for package in packages]
        if any(not _human_approved(package.metadata) for package in packages):
            raise ServiceError("政策资料缺少明确的人工审核通过标记。",
                               code="SERVICE_NOT_CONFIGURED", http_status=503)
        retriever = local_retrieval.LocalBM25Retriever(file_root=file_root)
    elif retriever is None:
        try:
            loader = import_module("backend.retrieval.alpha_corpus")
            retriever, report = await loader.load_approved_alpha_retriever(
                corpus_dir=corpus_dir if corpus_dir is not None else file_root / "knowledge_base/processed/alpha/approved",
                file_root=file_root, allow_missing=False,
            )
            if (not report.corpus_dir.is_dir() or not report.loaded_packages
                    or not report.index_results or report.total_indexed_chunks <= 0
                    or any(result.status != IndexingStatus.INDEXED or result.warnings
                           for result in report.index_results)):
                raise ValueError("Approved corpus is not fully indexed")
        except Exception as exc:
            raise ServiceError("正式审核资料目录或加载报告未通过完整性检查。",
                               code="SERVICE_NOT_CONFIGURED", http_status=503) from exc
    for package in packages if packages is not None else ():
        indexed = await retriever.index_document(package)
        if indexed.status != IndexingStatus.INDEXED:
            raise ServiceError(
                "政策资料未完整通过索引检查，不能启用正式工作流。",
                code="SERVICE_NOT_CONFIGURED", http_status=503,
            )
    if clarification_rule is None:
        try:
            rules = import_module("backend.services.alpha_business_rules")
            clarification_rule = partial(rules.alpha_clarification_rule, today=today)
            evidence_check = rules.build_from_retriever(retriever, today=today)
        except (ImportError, AttributeError) as exc:
            raise LLMConfigurationError("Alpha 业务规则模块未就绪，不能启用正式工作流。") from exc
    return AgentWorkflow(
        retriever, llm_client if llm_client is not None else create_qwen_client_from_env(),
        clarification_rule=clarification_rule, evidence_check=evidence_check,
        top_k=top_k, timeout_seconds=timeout_seconds,
        max_evidence_chars=max_evidence_chars, today=today,
    )
