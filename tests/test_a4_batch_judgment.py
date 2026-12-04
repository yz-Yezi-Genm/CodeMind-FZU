"""A4 学院资源导航 · 批次判断专项验收测试（B1—B25）与 S4 场景回归。

本文件是 **A4 独立验收**，与实现同 PR 的集成测试
（`tests/test_agent_workflow_qwen.py`）相互独立：

- 自建合成 fixture（不入库、不写 `approved/`），显式加载；
- **主体为黑盒**：经 `AgentWorkflow.run()` 断言公开响应字段
  （`status` / `answer_mode` / `citations` / `answer` / `clarifying_question` / `warnings`）；
- **另含两处函数级 / 调用级只读检查**（不改变业务行为，不与主体混算）：
  - **B5②** 直接调用 `public_lab_batch()` 比较 `PublicLabBatch`，验证 R3/R4 批次身份归一化；
  - **B23** 用 `unittest.mock.patch` 包裹 `list_document_metadata`，校验 `category_name`
    实参范围（问名录只传 R4、问联系人只传 R3），验证实际问句的类别隔离；
- 不复制 #59 的 fixture 构造器与断言，用于在实现侧回归时提供第二证据。

数据来源：`docs/assignment-03/beta/a4-test-fixtures.md`。
逐项结论：`docs/assignment-03/beta/a4-acceptance-report.md`。

设计约束（审核要求）：
- 不写入正式 `approved/`；不改业务预期；不用 Mock 结果冒充真实 Qwen 或真实资料验收。
- 前置未满足的场景（如 P1/P3）记 BLOCKED，不记为失败或通过。
- P2（工作流放行无年度历史资料）已由 #59 实现，本文件据此断言。
"""
from __future__ import annotations

import json
import re
import unittest
from unittest.mock import patch
from datetime import date
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import httpx

from backend.contracts.models import (
    AgentRequest,
    AnswerMode,
    ConversationTurn,
    DocumentPackage,
    FileProcessingStatus,
    ParsedChunk,
    ParsedFile,
    RetrievalStatus,
    TimelinessVerificationStatus,
)
from backend.services import alpha_business_rules
from backend.services.agent_workflow import AgentWorkflow, create_alpha_workflow
from backend.services.qwen_client import QwenLLMClient, QwenSettings

ROOT = Path(__file__).resolve().parents[1]
SYNTHETIC_BASE = json.loads(
    (ROOT / "docs/assignment-03/alpha/examples/retrieval-synthetic-packages.json").read_bytes()
)[0]

R4 = "研究方向与公开介绍"
R3 = "实验室与科研团队"
TODAY = date(2026, 11, 19)


# --------------------------------------------------------------------------
# 合成 fixture 构造器（独立于 #59 测试）
# --------------------------------------------------------------------------

def _package(code, *, year, category, title, chunks, batch=None,
             status="historical", retrieval="enabled", approved=True, version="v1"):
    """合成 DocumentPackage。chunks: list[(chunk_no, content, locator)]。"""
    pkg = DocumentPackage.model_validate(SYNTHETIC_BASE)
    meta = pkg.metadata
    meta.temporal_notes = {"human_approved": approved}
    meta.record_code = f"SYNTH-A4-{code}"
    meta.version_no = version
    meta.title = title
    meta.category_name = category
    meta.business_direction_codes = [alpha_business_rules.RESOURCE_DIRECTION_CODE]
    meta.source_url = f"https://ccds.fzu.edu.cn/test/{code}.htm"
    meta.timeliness_verification_status = TimelinessVerificationStatus(status)
    meta.retrieval_status = RetrievalStatus(retrieval)
    meta.applicability_raw = {"适用年度": f"{year}年", "适用对象": "全体本科生"}
    if batch:
        meta.temporal_notes["资料批次"] = batch
    storage = f"synthetic/a4-{code}/{version}.md"
    pkg.files = [ParsedFile(file_role="extracted", storage_key=storage, original_name="policy.md",
                            processing_status=FileProcessingStatus.EXTRACTED)]
    pkg.chunks = [
        ParsedChunk(chunk_no=n, content=c, source_file_key=storage, locator=loc)
        for n, c, loc in chunks
    ]
    return pkg


def roster(code, names, *, year, batch=None, version="v1", suffix="", **kw):
    """R4 名录包：每行一个 `## R4·实验室序号N·名称`。"""
    chunks = [
        (i,
         (f"资料批次：{batch}\n\n" if batch else "")
         + f"## R4·实验室序号{i}·{name}\n\n实验室名称（B{i + 2}）：\n{name}\n\n"
           f"研究方向为合成测试内容{suffix}。",
         f"Sheet1!A{i + 2}")
        for i, name in enumerate(names, 1)
    ]
    return _package(code, year=year, category=R4, title=f"{year}年学院实验室名录",
                    chunks=chunks, batch=batch, version=version, **kw)


def r3_notice(code, lab, *, year, contact="甲老师", batch=None, status="historical",
              deadline=None, **kw):
    """R3 招募通知包：实验室 + 联系人 + 接收人数。"""
    heading = f"## {year}年{batch}实验室招募通知\n\n" if batch else f"## {year}年实验室招募通知\n\n"
    content = (
        f"{heading}实验室名称（B3）：\n{lab}\n\n联系人（E3）：\n{contact}\n\n"
        "联系电话或邮箱（F3）：\ncontact@example.invalid\n\n计划接收人数（G3）：\n8人"
    )
    pkg = _package(code, year=year, category=R3, title=f"{year}年学院实验室招募通知",
                   chunks=[(1, content, "E3")], batch=batch, status=status, **kw)
    if deadline:
        pkg.metadata.deadline_on = deadline
    return pkg


def reviewed_batch(pkg, batch_name, *, field_approved=True, traceable=True):
    """给包挂上「已审核」的 `temporal_notes["资料批次"]`（B22）。

    按王智洋 2026-11-29 约定：
    - `资料批次` 只存原文批次名，不存学年；
    - 审核需文档级 `human_approved` **且** 字段级 `资料批次_human_approved` 严格 True；
    - 来源定位唯一用 `{original_file_key, original_locator}`，且必须能追溯到 ParsedChunk。
    """
    chunk = pkg.chunks[0]
    chunk.original_file_key = chunk.original_file_key or chunk.source_file_key
    chunk.original_locator = chunk.original_locator or (chunk.locator or "E3")
    notes = dict(pkg.metadata.temporal_notes or {})
    notes["human_approved"] = True
    notes["资料批次_human_approved"] = field_approved
    notes["资料批次"] = batch_name
    notes["资料批次_来源"] = {
        "original_file_key": chunk.original_file_key if traceable else "other/untraceable.md",
        "original_locator": chunk.original_locator if traceable else "Z99!Z99",
    }
    pkg.metadata.temporal_notes = notes
    return pkg


class _StubRetriever:
    """包装真实检索器，剥离 list_* 枚举方法（B7）。"""

    def __init__(self, inner):
        self.inner = inner

    async def retrieve(self, request):
        return await self.inner.retrieve(request)

    def get_document_metadata(self, version_id):
        return self.inner.get_document_metadata(version_id)

    def get_parsed_chunk(self, chunk_id):
        return self.inner.get_parsed_chunk(chunk_id)


class _EmptyEnumRetriever(_StubRetriever):
    """提供 list_* 方法但返回空列表（B7 对照）。"""

    def list_document_metadata(self, **_):
        return []

    def list_parsed_chunks(self, **_):
        return []


class A4TestCase(unittest.IsolatedAsyncioTestCase):
    """共享：装配真实检索 + Mock Qwen，绝不调用真实模型。"""

    async def asyncSetUp(self):
        self._tmp = TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.file_root = Path(self._tmp.name)
        self.prompts: list[dict] = []

    def _llm(self):
        def handler(request: httpx.Request) -> httpx.Response:
            payload = json.loads(request.content)
            self.prompts.append(payload)
            evidence = json.loads(payload["messages"][-1]["content"])["evidence"][0]
            return httpx.Response(200, json={
                "model": "offline-fixture-not-qwen",
                "choices": [{"message": {"content": json.dumps(
                    {"answer": evidence["content"],
                     "used_evidence_ids": [evidence["evidence_id"]]}, ensure_ascii=False)}}],
            })

        upstream = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        self.addAsyncCleanup(upstream.aclose)
        return QwenLLMClient(QwenSettings(api_key="offline-fixture-not-a-real-key", max_retries=0),
                             http_client=upstream)

    def _write_files(self, packages):
        for pkg in packages:
            for f in pkg.files:
                path = self.file_root / f.storage_key
                path.parent.mkdir(parents=True, exist_ok=True)
                data = ("SYNTHETIC FIXTURE ONLY\n" + "\n".join(c.content for c in pkg.chunks)).encode()
                path.write_bytes(data)
                f.sha256 = sha256(data).hexdigest()

    async def make(self, packages, query):
        result, _ = await self.make_with_workflow(packages, query)
        return result

    async def make_with_history(self, packages, query, *, history):
        """带多轮历史的单次提问（B18）。"""
        self._write_files(packages)
        wf = await create_alpha_workflow(
            packages, file_root=self.file_root, llm_client=self._llm(), today=lambda: TODAY,
        )
        turns = [ConversationTurn(role="user", content=item) for item in history]
        return await wf.run(AgentRequest(request_id=uuid4(), conversation_id=uuid4(),
                                        query=query, history=turns))

    async def make_with_workflow(self, packages, query):
        """返回 (result, workflow)，供需要核查内部索引状态的用例使用。"""
        self._write_files(packages)
        wf = await create_alpha_workflow(
            packages, file_root=self.file_root, llm_client=self._llm(), today=lambda: TODAY,
        )
        result = await wf.run(AgentRequest(request_id=uuid4(), conversation_id=uuid4(),
                                          query=query, history=[]))
        return result, wf

    async def make_with_retriever(self, packages, query, retriever_factory):
        self._write_files(packages)
        base = await create_alpha_workflow(
            packages, file_root=self.file_root, llm_client=self._llm(), today=lambda: TODAY,
        )
        wf = AgentWorkflow(
            retriever_factory(base.retriever), base.llm_client,
            clarification_rule=base.clarification_rule, evidence_check=base.evidence_check,
            today=lambda: TODAY,
        )
        return await wf.run(AgentRequest(request_id=uuid4(), conversation_id=uuid4(),
                                        query=query, history=[]))

    # 通用断言
    def assertAnsweredHistorical(self, result):
        self.assertEqual((result.status, result.answer_mode), ("answered", "historical"),
                         msg=f"实际 {result.status}/{result.answer_mode}")

    def assertClarification(self, result):
        self.assertEqual(result.status, "needs_clarification",
                         msg=f"实际 {result.status}/{result.answer_mode}")
        self.assertIsNone(result.answer_mode)
        self.assertEqual(result.citations, [])
        self.assertTrue(result.clarifying_question)

    def assertInsufficient(self, result):
        self.assertEqual((result.status, result.answer_mode),
                         ("insufficient_evidence", "insufficient_data"),
                         msg=f"实际 {result.status}/{result.answer_mode}")
        self.assertEqual(result.citations, [])


# --------------------------------------------------------------------------
# B1—B17 批次判定
# --------------------------------------------------------------------------

class A4BatchJudgmentTests(A4TestCase):
    """B1—B17：批次判定矩阵（A4 §3）。"""

    async def test_b1_single_historical_batch_answers_with_declared_year(self):
        """B1：只开放一个历史批次 → answered/historical，声明年度，不追问。"""
        result = await self.make([roster("b1", ["EDA实验室"], year=2024)], "学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertIn("2024", result.answer)
        self.assertIsNone(result.clarifying_question)
        self.assertGreaterEqual(len(result.citations), 1)

    async def test_b2_multiple_historical_batches_ask_for_year(self):
        """B2：2024/2025/2026 三批，无年度问名录 → needs_clarification 追问年度。"""
        result = await self.make([
            roster("b2a", ["EDA实验室"], year=2024),
            roster("b2b", ["EDA实验室"], year=2025),
            roster("b2c", ["EDA实验室"], year=2026),
        ], "学院有哪些实验室？")
        self.assertClarification(result)
        self.assertIn("年", result.clarifying_question)

    async def test_b3_different_contacts_across_years_ask_for_year(self):
        """B3：EDA 联系人 2024 与 2026 不同，无年度问联系人 → 追问年度。"""
        result = await self.make([
            r3_notice("b3a", "EDA创新实验室", year=2024, contact="甲老师"),
            r3_notice("b3b", "EDA创新实验室", year=2026, contact="乙老师"),
        ], "EDA实验室联系人是谁？")
        self.assertClarification(result)

    async def test_b4_same_contact_across_years_merges_with_citations(self):
        """B4：数据智能实验室 2025/2026 联系人相同 → 合并回答，逐条 citation，不得表述为当前。"""
        result = await self.make([
            r3_notice("b4a", "数据智能实验室", year=2025, contact="丙老师"),
            r3_notice("b4b", "数据智能实验室", year=2026, contact="丙老师"),
        ], "数据智能实验室联系人是谁？")
        self.assertAnsweredHistorical(result)
        self.assertEqual(len(result.citations), 2, msg="两个年度各一条 citation")
        self.assertIn("丙老师", result.answer)
        self.assertIn("不代表当前", result.answer)
        for year in ("2025", "2026"):
            self.assertIn(year, result.answer)

    async def test_b5a1_punctuation_diff_still_merges(self):
        """B5-①(p)（v1.5 新口径）：同 record 多版本仅**标点**差异 → 归并。

        裁决 #2：只比较相关业务事实（名称/研究方向/联系人），不比较完整正文。
        """
        p1 = roster("b5a", ["EDA实验室"], year=2026, version="p1")
        p2 = roster("b5a", ["EDA实验室"], year=2026, version="p2")
        self.assertIn("研究方向为合成测试内容。", p2.chunks[0].content)
        p2.chunks[0].content = p2.chunks[0].content.replace(
            "研究方向为合成测试内容。", "研究方向为合成测试内容！")
        self.assertNotEqual(p1.chunks[0].content, p2.chunks[0].content)
        result = await self.make([p1, p2], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertIsNone(result.clarifying_question, msg="仅标点差异时不应追问批次")

    async def test_b5a2_typo_diff_still_merges(self):
        """B5-①(t)（v1.5 新口径）：同 record 多版本仅**错别字**差异 → 归并（同 D-A4-02）。"""
        p1 = roster("b5a2", ["EDA实验室"], year=2026, version="t1")
        p2 = roster("b5a2", ["EDA实验室"], year=2026, version="t2")
        self.assertIn("研究方向为合成测试内容。", p2.chunks[0].content)
        # 「试」→「式」：错别字，不改变业务事实
        p2.chunks[0].content = p2.chunks[0].content.replace(
            "研究方向为合成测试内容。", "研究方向为合成测式内容。")
        self.assertNotEqual(p1.chunks[0].content, p2.chunks[0].content)
        result = await self.make([p1, p2], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertIsNone(result.clarifying_question, msg="仅错别字差异时不应追问批次")

    async def test_b5a3_layout_diff_still_merges(self):
        """B5-①(l)（v1.5 新口径）：同 record 多版本仅**排版**差异 → 归并（同 D-A4-02）。

        排版差异用「实验室名称内部多余空格」构造：`_lab_key` 归一化后名称相同，
        业务事实一致；首尾空白无法用来构造（`ContractModel` 会 strip）。
        """
        p1 = roster("b5a3", ["EDA实验室"], year=2026, version="l1")
        p2 = roster("b5a3", ["EDA实验室"], year=2026, version="l2")
        self.assertIn("实验室名称（B3）：\nEDA实验室", p2.chunks[0].content)
        p2.chunks[0].content = p2.chunks[0].content.replace(
            "实验室名称（B3）：\nEDA实验室", "实验室名称（B3）：\nEDA  实验室")
        self.assertNotEqual(p1.chunks[0].content, p2.chunks[0].content)
        result = await self.make([p1, p2], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertIsNone(result.clarifying_question, msg="仅排版差异时不应追问批次")

    async def test_b5a4_extra_punctuation_is_normalised(self):
        """B5-①(x)：破折号、方括号等未列入旧集合的标点差异也应归一化后归并。"""
        p1 = roster("b5a4", ["EDA实验室"], year=2026, version="x1")
        p2 = roster("b5a4", ["EDA实验室"], year=2026, version="x2")
        p2.chunks[0].content = p2.chunks[0].content.replace(
            "研究方向为合成测试内容。", "研究方向为合成测试—内容【】。")
        self.assertNotEqual(p1.chunks[0].content, p2.chunks[0].content)
        result = await self.make([p1, p2], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)

    async def test_b5b_cross_category_batch_identity_is_normalized(self):
        """B5-②（v1.5 新口径）：同年度 R3/R4 不同 record_code → 业务批次身份归一化。

        裁决 #8：仅验证批次身份相同，**不代表实际问句跨类别枚举**；
        实际问句仍按类别隔离（名录只枚举 R4、联系人只枚举 R3）。
        """
        r4_pkg = roster("b5r4", ["EDA实验室"], year=2026)
        r3_pkg = r3_notice("b5r3", "EDA实验室", year=2026)
        _, wf = await self.make_with_workflow([r4_pkg, r3_pkg], "2026年EDA实验室研究什么？")

        from backend.services.agent_public_lab_history import public_lab_batch, public_lab_index
        from backend.services.agent_generation import Evidence

        def first_evidence(category):
            idx = public_lab_index(wf.retriever, category)
            self.assertIsNotNone(idx, msg=f"应能枚举 {category}")
            snap = next(iter(idx))
            return Evidence(
                chunk=snap, metadata=wf.retriever.get_document_metadata(snap.version_id),
                mode=AnswerMode.HISTORICAL, period="2026", parsed=wf.retriever.get_parsed_chunk(snap.chunk_id),
            )

        r4_batch = public_lab_batch(first_evidence(R4))
        r3_batch = public_lab_batch(first_evidence(R3))
        self.assertEqual(r4_batch, r3_batch, msg="同年度 R3/R4 应得到相同业务批次身份")
        self.assertEqual(r4_batch.year, 2026)

    async def test_b6_blocked_batch_does_not_participate(self):
        """B6：review_only/blocked 批次不参与批次判断；结果等同未挂该批次。

        防假阳性：先确认两个包**都已成功索引**（否则「答案无 2026」可能只是没索引），
        再断言 review_only 的 2026 在枚举层被过滤、回答只引用 2025。
        """
        ok_pkg = roster("b6ok", ["EDA实验室"], year=2025)
        blocked_pkg = roster("b6bl", ["EDA实验室"], year=2026, retrieval="review_only")
        result, wf = await self.make_with_workflow([ok_pkg, blocked_pkg], "学院有哪些实验室？")

        # 1) 两个包都已进入索引（review_only 不阻止索引，只阻止检索开放）
        listed = wf.retriever.list_document_metadata(
            business_direction_code=alpha_business_rules.RESOURCE_DIRECTION_CODE,
            category_name=R4,
        )
        record_codes = {m.record_code for m in listed}
        self.assertIn(ok_pkg.metadata.record_code, record_codes, msg="enabled 包应可枚举")
        self.assertNotIn(blocked_pkg.metadata.record_code, record_codes,
                         msg="review_only 包应被枚举过滤")

        # 2) 回答只引用 2025 批次（名录类 citation 的 excerpt 为单行实验室名）
        self.assertAnsweredHistorical(result)
        self.assertIn("2025", result.answer)
        self.assertNotIn("2026", result.answer, msg="blocked 的 2026 不得参与")
        self.assertEqual([c.excerpt for c in result.citations], ["EDA实验室"])

    async def test_b7_no_enumeration_vs_empty_enumeration_are_distinct(self):
        """B7：无枚举方法 → 无法判断；有方法但返回 [] → 无资料；两者可区分。"""
        no_enum = await self.make_with_retriever(
            [roster("b7", ["EDA实验室"], year=2026)], "学院有哪些实验室？", _StubRetriever)
        empty = await self.make_with_retriever(
            [roster("b7", ["EDA实验室"], year=2026)], "学院有哪些实验室？", _EmptyEnumRetriever)

        self.assertEqual((no_enum.status, no_enum.answer_mode),
                         ("insufficient_evidence", "insufficient_data"))
        self.assertEqual([w.code for w in no_enum.warnings], ["PUBLIC_LAB_INDEX_UNAVAILABLE"])

        self.assertEqual((empty.status, empty.answer_mode),
                         ("insufficient_evidence", "insufficient_data"))
        self.assertEqual([w.code for w in empty.warnings], ["NO_ELIGIBLE_EVIDENCE"])

        # 两者 warning 与文案必须可区分
        self.assertNotEqual(no_enum.warnings[0].code, empty.warnings[0].code)
        self.assertNotEqual(no_enum.answer, empty.answer)

    @unittest.expectedFailure
    async def test_b8_fullwidth_lab_name_is_normalized(self):
        """B8：全角「ＥＤＡ 实验室」应归一化后命中，不漏批次。

        已知缺陷 D-A4-01：查询侧未对全角字母做 NFKC，`PolicyScope` 解析不出
        实验室名，导致 insufficient_evidence。缺陷修复后本测试应转为通过。
        """
        result = await self.make([roster("b8", ["EDA实验室"], year=2026)], "ＥＤＡ 实验室研究什么？")
        self.assertAnsweredHistorical(result)

    async def test_b9_alias_hits_other_batch(self):
        """B9：别名（EDA / EDA 实验室 / EDA创新实验室）检索应命中相关批次。"""
        result = await self.make([roster("b9", ["EDA创新实验室"], year=2026)], "EDA实验室研究什么？")
        self.assertAnsweredHistorical(result)
        self.assertIn("EDA创新实验室", result.answer)

    async def test_b10a_only_r4_cannot_answer_registration(self):
        """B10-①：只挂 R4，问报名 → 类别不匹配，证据不足，不混用。"""
        result = await self.make([roster("b10", ["EDA实验室"], year=2026)],
                                 "2026年EDA实验室怎么报名？")
        self.assertInsufficient(result)

    async def test_b10b_only_r3_cannot_answer_research_direction(self):
        """B10-②：只挂 R3，问研究方向 → 类别不匹配，证据不足，不混用。"""
        result = await self.make([r3_notice("b10b", "EDA实验室", year=2026)],
                                 "2026年EDA实验室研究什么？")
        self.assertInsufficient(result)

    async def test_b11_same_year_two_labelled_batches_ask_which_batch(self):
        """B11：同年度原文标注第一批/第二批，未指定批次问名录 → 追问第几批。"""
        result = await self.make([
            roster("b11a", ["EDA实验室"], year=2026, batch="第一批"),
            roster("b11b", ["EDA实验室"], year=2026, batch="第二批"),
        ], "2026年学院有哪些实验室？")
        self.assertClarification(result)
        self.assertIn("批", result.clarifying_question)

    async def test_b12_explicit_second_batch_answers_only_second(self):
        """B12：明确问「2026 年第二批」→ answered/historical，只答第二批并声明年度与批次。"""
        first = roster("b12a", ["EDA实验室"], year=2026, batch="第一批")
        second = roster("b12b", ["EDA实验室"], year=2026, batch="第二批")
        result = await self.make([first, second], "2026年第二批学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertIn("2026", result.answer)
        # 声明的是第 2 批，且不得同时声明第 1 批（名录类 excerpt 为实验室名，两批相同，
        # 故用批次数与文案判定「只答第二批」而非比对 excerpt）
        self.assertIn("第2批", result.answer)
        self.assertNotIn("第1批", result.answer)
        self.assertEqual(len(result.citations), 1, msg="只应引用第二批的一条记录")

    async def test_b13_multiple_records_and_versions_without_labels_merge(self):
        """B13：同年度多 record_code / 多 version_no，无批次标注 → 归并，不追问。"""
        result = await self.make([
            roster("b13a", ["EDA实验室"], year=2026, version="i1"),
            roster("b13b", ["EDA实验室"], year=2026, version="i2"),
        ], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertIsNone(result.clarifying_question)

    async def test_b14_package_or_version_ids_never_split_batches(self):
        """B14：负向断言——仅凭 record_code / version_no / R3-R4 包编号不得拆成多批。"""
        # 四个包：R3/R4 × 两个 record_code × 两个 version，全部无批次标注
        packages = [
            roster("b14r4a", ["EDA实验室"], year=2026, version="v1"),
            roster("b14r4b", ["EDA实验室"], year=2026, version="v2"),
            r3_notice("b14r3a", "EDA实验室", year=2026),
            r3_notice("b14r3b", "EDA实验室", year=2026),
        ]
        result = await self.make(packages, "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertIsNone(result.clarifying_question, msg="未标注批次时不得按包/版本数量拆分追问")
        # 不得出现任何「第 N 批」序号（正则精确匹配，避免 replace 误伤）
        self.assertIsNone(re.search(r"第\s*[0-9一二三四五六七八九十]+\s*批", result.answer or ""),
                          msg=f"不得凭空产生批次序号：{result.answer!r}")

    async def test_b15_same_year_different_contacts_ask_which_batch(self):
        """B15：同年度两批联系人不同，未指定批次问联系人 → 追问第几批。"""
        result = await self.make([
            r3_notice("b15a", "EDA创新实验室", year=2026, contact="甲老师", batch="第一批"),
            r3_notice("b15b", "EDA创新实验室", year=2026, contact="乙老师", batch="第二批"),
        ], "2026年EDA实验室通知里的联系人是谁？")
        self.assertClarification(result)
        self.assertIn("批", result.clarifying_question)

    async def test_b16_explicit_second_batch_uses_only_second_batch(self):
        """B16：明确问「2026 年第二批」联系人 → 只用第二批，声明年度与批次。"""
        result = await self.make([
            r3_notice("b16a", "EDA创新实验室", year=2026, contact="甲老师", batch="第一批"),
            r3_notice("b16b", "EDA创新实验室", year=2026, contact="乙老师", batch="第二批"),
        ], "2026年第二批EDA实验室联系人是谁？")
        self.assertAnsweredHistorical(result)
        self.assertIn("乙老师", result.answer)
        self.assertNotIn("甲老师", result.answer)
        # 精确断言：唯一 citation 的原文来自第二批（含乙老师，不含甲老师）
        self.assertEqual(len(result.citations), 1)
        self.assertIn("乙老师", result.citations[0].excerpt)
        self.assertNotIn("甲老师", result.citations[0].excerpt)
        self.assertIn("第2批", result.answer)

    async def test_b17_same_year_same_contact_merges_both_batches(self):
        """B17：同年度两批联系人相同，未指定批次 → 合并两批，各一条 citation，不得表述为当前。"""
        result = await self.make([
            r3_notice("b17a", "EDA创新实验室", year=2026, contact="甲老师", batch="第一批"),
            r3_notice("b17b", "EDA创新实验室", year=2026, contact="甲老师", batch="第二批"),
        ], "2026年EDA实验室通知里的联系人是谁？")
        self.assertAnsweredHistorical(result)
        self.assertEqual(len(result.citations), 2, msg="两个批次各一条 citation")
        self.assertIn("甲老师", result.answer)
        self.assertIn("不代表当前", result.answer)
        for label in ("2026年第1批", "2026年第2批"):
            self.assertIn(label, result.answer)


# --------------------------------------------------------------------------
# S4 场景回归（A4 §2、§4）
# --------------------------------------------------------------------------

class A4RulingSupplementTests(A4TestCase):
    """B18—B25：2026-11-29 组长九项裁决后的补充用例（A4 v1.5 §3.1）。

    标注约定：
    - `@unittest.expectedFailure` = 现实现不符合新口径，已知缺陷，修复后应转通过；
    - `@unittest.skip` = BLOCKED（实现/前置未满足），不计通过也不计失败。
    """

    # ---- B18 多轮继承（裁决 #1）----

    async def test_b18a_inherits_explicit_year_from_recent_user_turn(self):
        """B18-a：上轮「2025 年 EDA 实验室怎么报名」→ 本轮「联系人是谁」应继承 2025。

        #66/#68 后已修复（原 D-A4-04），本轮转为正常通过断言。
        """
        result = await self.make_with_history(
            [r3_notice("b18a1", "EDA创新实验室", year=2025, contact="甲老师"),
             r3_notice("b18a2", "EDA创新实验室", year=2026, contact="乙老师")],
            "联系人是谁？", history=["2025年 EDA 实验室怎么报名"],
        )
        self.assertAnsweredHistorical(result)
        self.assertIn("2025", result.answer)
        self.assertIn("甲老师", result.answer)

    async def test_b18b_inherits_explicit_batch_from_recent_user_turn(self):
        """B18-b：上轮「2026 年第一批 EDA 实验室…」→ 本轮「联系人是谁」应继承第一批。"""
        result = await self.make_with_history(
            [r3_notice("b18b1", "EDA创新实验室", year=2026, contact="甲老师", batch="第一批"),
             r3_notice("b18b2", "EDA创新实验室", year=2026, contact="乙老师", batch="第二批")],
            "联系人是谁？", history=["2026年第一批 EDA 实验室怎么报名"],
        )
        self.assertAnsweredHistorical(result)
        self.assertIn("甲老师", result.answer)

    async def test_b18c_does_not_inherit_across_topic_change(self):
        """B18-c：中途换主题后不得继承旧年度（换主题/歧义不继承）。"""
        result = await self.make_with_history(
            [r3_notice("b18c1", "EDA创新实验室", year=2025, contact="甲老师")],
            "联系人是谁？", history=["2025年 EDA 实验室怎么报名", "奖学金怎么申请"],
        )
        self.assertNotEqual(result.status, "answered",
                            msg="换主题后不应把旧年度/旧实验室当作本轮上下文")

    # ---- B19 版本冲突只比业务事实（裁决 #2）----

    async def test_b19b_different_business_fact_is_version_conflict(self):
        """B19-②：相关业务事实（实验室名称）不同 → POLICY_VERSION_CONFLICT。"""
        p1 = roster("b19b", ["EDA实验室"], year=2026, version="import-1")
        p2 = roster("b19b", ["EDA实验室"], year=2026, version="import-2")
        p2.chunks[0].content = p2.chunks[0].content.replace("EDA实验室", "数据智能实验室")
        result = await self.make([p1, p2], "2026年学院有哪些实验室？")
        self.assertInsufficient(result)
        self.assertEqual([w.code for w in result.warnings], ["POLICY_VERSION_CONFLICT"])

    async def test_b19c_version_no_alone_does_not_select_version(self):
        """B19-③：仅 version_no 不同、相关事实一致 → 归并，不得凭 version_no 选版。"""
        p1 = roster("b19c", ["EDA实验室"], year=2026, version="v1")
        p2 = roster("b19c", ["EDA实验室"], year=2026, version="v2")
        result = await self.make([p1, p2], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertEqual(len(result.citations), 1, msg="同一实验室只应出一条名录记录")

    async def test_b19d_original_locator_diff_alone_is_not_a_conflict(self):
        """B19-④（v1.5 新增）：仅 `original_locator` 不同、业务事实一致 → 不构成冲突。

        裁决 #2 ④：`original_locator` 不同本身不构成事实冲突；两个定位均可追溯时
        **允许引用并保留各自定位**。本用例据此要求 citations 中同时出现两个真实定位，
        而不是只保留其中一个（合并丢失定位不算满足）。

        """
        p1 = roster("b19d", ["EDA实验室"], year=2026, version="v1")
        p2 = roster("b19d", ["EDA实验室"], year=2026, version="v2")
        # 业务事实（名称/研究方向）完全一致，仅原始定位不同
        # 注意：coalesce 的 signature 比较的是 original_locator（不是 locator）
        p1.chunks[0].original_locator = "Sheet1!A2:C2"
        p2.chunks[0].original_locator = "Sheet2!A99:C99"
        self.assertNotEqual(p1.chunks[0].original_locator, p2.chunks[0].original_locator)
        self.assertEqual(p1.chunks[0].content, p2.chunks[0].content)
        result = await self.make([p1, p2], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        # 业务上是同一条实验室记录（名称一致，归并为一个年度批次）
        self.assertEqual({c.excerpt for c in result.citations}, {"EDA实验室"})
        # A4 ④「两个定位均可追溯时允许引用并保留各自定位」：
        # 两个来源的真实 original_locator 都应出现在 citations 中，不能只留其中一个
        self.assertEqual(
            {c.original_locator for c in result.citations},
            {"Sheet1!A2:C2", "Sheet2!A99:C99"},
            msg="两个来源的真实定位都应保留（不得合并丢失、不得伪造）",
        )

    async def test_b19e_single_character_direction_difference_is_conflict(self):
        """B19-⑤：研究方向只差一个字符但含义不同 → 仍须 POLICY_VERSION_CONFLICT。"""
        p1 = roster("b19e", ["EDA实验室"], year=2026, version="v1")
        p2 = roster("b19e", ["EDA实验室"], year=2026, version="v2")
        p1.chunks[0].content = p1.chunks[0].content.replace("合成测试内容", "图像分类")
        p2.chunks[0].content = p2.chunks[0].content.replace("合成测试内容", "图像分割")
        result = await self.make([p1, p2], "2026年学院有哪些实验室？")
        self.assertInsufficient(result)
        self.assertEqual([w.code for w in result.warnings], ["POLICY_VERSION_CONFLICT"])

    async def test_b19f_different_verified_source_urls_still_merge(self):
        """B19-⑥：来源 URL 不同但业务事实一致、来源均可核验 → 归并并保留两个来源。"""
        p1 = roster("b19f", ["EDA实验室"], year=2026, version="v1")
        p2 = roster("b19f", ["EDA实验室"], year=2026, version="v2")
        p2.metadata.source_url = "https://ccds.fzu.edu.cn/test/b19f-v2.htm"
        p1.chunks[0].original_locator = "Sheet1!A2"
        p2.chunks[0].original_locator = "Sheet2!A2"
        result = await self.make([p1, p2], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertEqual(
            {c.source_url for c in result.citations},
            {p1.metadata.source_url, p2.metadata.source_url},
        )
        self.assertEqual(
            {c.original_locator for c in result.citations},
            {"Sheet1!A2", "Sheet2!A2"},
        )

    async def test_b19j_same_body_and_locator_but_different_urls_keep_both(self):
        """B19-⑩：正文与 original_locator 相同、来源 URL 不同 → 两个来源都要保留。"""
        p1 = roster("b19j", ["EDA实验室"], year=2026, version="v1")
        p2 = roster("b19j", ["EDA实验室"], year=2026, version="v2")
        p2.metadata.source_url = "https://ccds.fzu.edu.cn/test/b19j-v2.htm"
        self.assertEqual(p1.chunks[0].content, p2.chunks[0].content)
        self.assertEqual(p1.chunks[0].original_locator, p2.chunks[0].original_locator)
        result = await self.make([p1, p2], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertEqual(
            {c.source_url for c in result.citations},
            {p1.metadata.source_url, p2.metadata.source_url},
        )

    async def test_b19g_different_contacts_are_version_conflict(self):
        """B19-⑦：同一 record 多版本联系人不同 → POLICY_VERSION_CONFLICT。"""
        p1 = r3_notice("b19g", "EDA创新实验室", year=2026, contact="甲老师", version="v1")
        p2 = r3_notice("b19g", "EDA创新实验室", year=2026, contact="乙老师", version="v2")
        result = await self.make([p1, p2], "2026年EDA实验室联系人是谁？")
        self.assertInsufficient(result)
        self.assertEqual([w.code for w in result.warnings], ["POLICY_VERSION_CONFLICT"])

    async def test_b19i_different_contact_detail_is_version_conflict(self):
        """B19-⑨：同一 record 多版本联系方式不同 → POLICY_VERSION_CONFLICT。"""
        p1 = r3_notice("b19i", "EDA创新实验室", year=2026, version="v1")
        p2 = r3_notice("b19i", "EDA创新实验室", year=2026, version="v2")
        p2.chunks[0].content = p2.chunks[0].content.replace(
            "contact@example.invalid", "other@example.invalid")
        result = await self.make([p1, p2], "2026年EDA实验室联系人是谁？")
        self.assertInsufficient(result)
        self.assertEqual([w.code for w in result.warnings], ["POLICY_VERSION_CONFLICT"])

    async def test_b19h_other_substantive_body_change_is_version_conflict(self):
        """B19-⑧：研究方向之外的正文有实质新增 → POLICY_VERSION_CONFLICT。"""
        p1 = roster("b19h", ["EDA实验室"], year=2026, version="v1")
        p2 = roster("b19h", ["EDA实验室"], year=2026, version="v2")
        p2.chunks[0].content += "\n\n备注：本实验室与某企业联合培养。"
        result = await self.make([p1, p2], "2026年学院有哪些实验室？")
        self.assertInsufficient(result)
        self.assertEqual([w.code for w in result.warnings], ["POLICY_VERSION_CONFLICT"])

    # ---- B20 同批次联系人冲突（裁决 #3）----

    async def test_b20a_same_batch_conflicting_contacts_must_not_merge(self):
        """B20-a：同年度、原文无批次标注、同一实验室联系人不同 → 证据不足，不合并、不追问。"""
        result = await self.make([
            r3_notice("b20a1", "EDA创新实验室", year=2026, contact="甲老师"),
            r3_notice("b20a2", "EDA创新实验室", year=2026, contact="乙老师"),
        ], "2026年EDA实验室联系人是谁？")
        self.assertInsufficient(result)
        self.assertIsNone(result.clarifying_question, msg="同批次冲突不得追问第几批")

    async def test_b20b_multiple_co_contacts_in_one_source_are_not_conflict(self):
        """B20-b：同一原文明确列出多位共同联系人 → 不按冲突处理。"""
        pkg = r3_notice("b20b", "EDA创新实验室", year=2026, contact="甲老师")
        pkg.chunks[0].content = pkg.chunks[0].content.replace(
            "联系人（E3）：\n甲老师", "联系人（E3）：\n甲老师、乙老师")
        result = await self.make([pkg], "2026年EDA实验室联系人是谁？")
        self.assertAnsweredHistorical(result)
        for name in ("甲老师", "乙老师"):
            self.assertIn(name, result.answer)

    # ---- B21 current 两批（裁决 #4）----

    async def test_b21a_current_two_batches_ask_which_batch_first(self):
        """B21-a：同年度两批都 current、联系人不同、未指定 → 追问第一批还是第二批。"""
        fut = date(2027, 3, 31)
        result = await self.make([
            r3_notice("b21a1", "EDA创新实验室", year=2026, contact="甲老师", batch="第一批",
                      status="current", deadline=fut),
            r3_notice("b21a2", "EDA创新实验室", year=2026, contact="乙老师", batch="第二批",
                      status="current", deadline=fut),
        ], "EDA实验室联系人是谁？")
        self.assertClarification(result)
        self.assertIn("批", result.clarifying_question)

    async def test_b21b_explicit_second_batch_uses_only_that_batch(self):
        """B21-b：明确选择第二批后，只引用第二批资料，不得混入第一批联系人。"""
        fut = date(2027, 3, 31)
        first = r3_notice("b21b1", "EDA创新实验室", year=2026, contact="甲老师", batch="第一批",
                          status="current", deadline=fut)
        second = r3_notice("b21b2", "EDA创新实验室", year=2026, contact="乙老师", batch="第二批",
                           status="current", deadline=fut)
        result = await self.make([first, second], "第二批EDA创新实验室的联系人是谁？")
        self.assertEqual((result.status, result.answer_mode), ("answered", "current_policy"))
        self.assertIn("乙老师", result.answer)
        self.assertNotIn("甲老师", result.answer)
        self.assertTrue(result.citations)
        self.assertTrue(all("乙老师" in citation.excerpt for citation in result.citations),
                        msg="citation 只能来自第二批")

    async def test_b21d_year_choice_uses_only_that_years_batch(self):
        """B21-d：先追问年度，再明确选「2027 年第一批」→ 只使用 2027 年第一批证据。"""
        first = r3_notice("b21d1", "EDA创新实验室", year=2026, contact="甲老师", batch="第一批",
                          status="current", deadline=date(2027, 3, 31))
        second = r3_notice("b21d2", "EDA创新实验室", year=2027, contact="乙老师", batch="第一批",
                           status="current", deadline=date(2028, 3, 31))
        asked = await self.make([first, second], "EDA创新实验室联系人是谁？")
        self.assertClarification(asked)
        self.assertIn("年", asked.clarifying_question)
        result = await self.make_with_history(
            [first, second], "2027 年第一批的联系人呢？", history=["EDA创新实验室联系人是谁？"],
        )
        self.assertEqual((result.status, result.answer_mode), ("answered", "current_policy"))
        self.assertIn("乙老师", result.answer)
        self.assertNotIn("甲老师", result.answer)
        self.assertTrue(result.citations)
        self.assertTrue(all("乙老师" in citation.excerpt for citation in result.citations),
                        msg="citation 不得混入 2026 年第一批")

    async def test_b21c_same_batch_name_across_years_asks_the_year(self):
        """B21-c：2026 第一批与 2027 第一批都 current、联系人不同 → 追问年度而非只问批次。"""
        first = r3_notice("b21c1", "EDA创新实验室", year=2026, contact="甲老师", batch="第一批",
                          status="current", deadline=date(2027, 3, 31))
        second = r3_notice("b21c2", "EDA创新实验室", year=2027, contact="乙老师", batch="第一批",
                           status="current", deadline=date(2028, 3, 31))
        result = await self.make([first, second], "EDA创新实验室联系人是谁？")
        self.assertClarification(result)
        self.assertIn("年", result.clarifying_question, msg="批次名相同时必须按年度区分")

    async def test_b21e_current_batch_wins_over_history_batch(self):
        """B21-e：上一轮问第一批，本轮追问第二批 → 第二批必须覆盖历史批次。"""
        first = r3_notice("b21e1", "EDA创新实验室", year=2026, contact="甲老师", batch="第一批")
        second = r3_notice("b21e2", "EDA创新实验室", year=2026, contact="乙老师", batch="第二批")
        result = await self.make_with_history(
            [first, second], "第二批的联系人呢？",
            history=["2026年第一批EDA创新实验室联系人是谁？"],
        )
        self.assertAnsweredHistorical(result)
        self.assertIn("乙老师", result.answer)
        self.assertNotIn("甲老师", result.answer)

    async def test_b21f_multiple_historical_labs_are_not_inherited(self):
        """B21-f：历史出现多个实验室名称、本轮未点名 → 不得擅自继承其中一个。"""
        packages = [
            r3_notice("b21f1", "EDA创新实验室", year=2026, contact="甲老师", batch="第一批"),
            r3_notice("b21f2", "EDA创新实验室", year=2026, contact="乙老师", batch="第二批"),
            r3_notice("b21f3", "数据智能实验室", year=2026, contact="丙老师", batch="第一批"),
            r3_notice("b21f4", "数据智能实验室", year=2026, contact="丁老师", batch="第二批"),
        ]
        result = await self.make_with_history(
            packages, "第二批的联系人呢？",
            history=["2026年第一批EDA创新实验室联系人是谁？",
                     "2026年第一批数据智能实验室联系人是谁？"],
        )
        self.assertNotEqual(result.status, "answered", msg="多个历史实验室时不得猜测")
        self.assertEqual(result.citations, [])

    # ---- B22 批次元数据校验（裁决 #7；#68 已实现，BLOCKED 解除）----

    async def test_b22a_reviewed_batch_field_participates(self):
        """B22-①（裁决 #7）：`资料批次` 经双签核且来源可追溯 → 参与识别并拆批。

        #68 已实现，原先的 BLOCKED skip 已解除。原文无批次标注，批次完全来自元数据；
        能识别为「第 2 批」说明元数据确实被读取并参与判定。
        """
        pkg = reviewed_batch(roster("b22a", ["EDA实验室"], year=2026), "第二批")
        result = await self.make([pkg], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertIn("2026年第2批", result.answer, msg="元数据批次应参与识别")

    async def test_b22b_unsigned_field_does_not_participate(self):
        """B22-②a（裁决 #7）：字段级 `资料批次_human_approved` 不为 True → 不得参与批次判断。"""
        pkg = reviewed_batch(roster("b22b", ["EDA实验室"], year=2026), "第二批", field_approved=False)
        result = await self.make([pkg], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertNotIn("第2批", result.answer, msg="未签核的批次字段不得参与")

    async def test_b22c_untraceable_source_does_not_participate(self):
        """B22-②b（裁决 #7）：来源定位无法追溯到原始片段 → 不得参与批次判断（fail-closed）。"""
        pkg = reviewed_batch(roster("b22c", ["EDA实验室"], year=2026), "第二批", traceable=False)
        result = await self.make([pkg], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertNotIn("第2批", result.answer, msg="不可追溯的批次来源不得参与")

    async def test_b22d_batch_name_containing_year_is_invalid(self):
        """B22-②c（裁决 #7）：`资料批次` 含学年（如「2026年第二批」）→ 不合格，不参与。"""
        pkg = reviewed_batch(roster("b22d", ["EDA实验室"], year=2026), "2026年第二批")
        result = await self.make([pkg], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertNotIn("第2批", result.answer, msg="批次名只存批次名，含学年视为不合格")

    async def test_b22e_source_overrides_metadata_and_warns(self):
        """B22-③（裁决 #7）：原文与元数据冲突 → 以原文为业务事实，并记录冲突 warning。"""
        pkg = roster("b22e", ["EDA实验室"], year=2026)
        pkg.chunks[0].content = "资料批次：第一批\n\n" + pkg.chunks[0].content
        reviewed_batch(pkg, "第二批")  # 元数据说第二批，与原文第一批冲突
        result = await self.make([pkg], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertIn("2026年第1批", result.answer, msg="冲突时应以原文（第一批）为准")
        self.assertIn("BATCH_METADATA_CONFLICT", [w.code for w in result.warnings],
                      msg="冲突应记录 BATCH_METADATA_CONFLICT warning")

    async def test_b23_actual_question_stays_category_isolated(self):
        """B23（裁决 #8）：R3、R4 同时存在时，实际问句仍严格按类别隔离。

        分工说明：
        - **批次身份归一化**已由 B5② 覆盖（R3/R4 分别枚举 → 相同 `PublicLabBatch`），此处不重复；
        - 本用例补 B23 尚缺的部分：问名录只枚举 R4、问联系人只枚举 R3，不跨类别取证据；
        - 业务层归一化**单测**由吴诗莹补，不影响本用例对问句隔离的验收。
        """
        r4_pkg = roster("b23r4", ["EDA实验室"], year=2026)
        r3_pkg = r3_notice("b23r3", "EDA实验室", year=2026, contact="甲老师")
        _, wf = await self.make_with_workflow([r4_pkg, r3_pkg], "学院有哪些实验室？")

        def categories_for(query):
            async def run():
                with patch.object(wf.retriever, "list_document_metadata",
                                  wraps=wf.retriever.list_document_metadata) as spy:
                    result = await wf.run(
                        AgentRequest(request_id=uuid4(), conversation_id=uuid4(),
                                     query=query, history=[]))
                return result, [c.kwargs.get("category_name") for c in spy.call_args_list]
            return run()

        # 问名录 → 只应枚举 R4
        directory, dir_cats = await categories_for("2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(directory)
        self.assertIn(R4, dir_cats)
        self.assertNotIn(R3, dir_cats, msg="问名录不得枚举 R3")
        self.assertEqual([c.excerpt for c in directory.citations], ["EDA实验室"])

        # 问联系人 → 只应枚举 R3
        contact, con_cats = await categories_for("2026年EDA实验室联系人是谁？")
        self.assertAnsweredHistorical(contact)
        self.assertIn(R3, con_cats)
        self.assertNotIn(R4, con_cats, msg="问联系人不得枚举 R4")
        self.assertIn("甲老师", contact.answer)

    # ---- B24 适用届别换算（裁决 #9）----

    @unittest.expectedFailure
    async def test_b24a_cohort_2027_maps_to_batch_year_2026(self):
        """B24-a：`适用届别=2027届` → 归一化批次年为 2026，原文保留 2027 届。

        已知缺陷 D-A4-07：现实现直接按 2027 出批次年（"以下为2027年历史名录"），未换算。
        """
        pkg = roster("b24", ["EDA实验室"], year=None)
        pkg.metadata.applicability_raw = {"适用届别": "2027届", "适用对象": "全体本科生"}
        result = await self.make([pkg], "学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertIn("2026", result.answer, msg="批次年应归一化为 2026")
        self.assertNotIn("以下为2027年历史名录", result.answer)

    async def test_b24b_unconvertible_cohort_is_treated_as_missing(self):
        """B24-b：届别无法换算 → 按缺失处理：不生成虚构批次年度、不使用不合格证据回答。

        裁决 #9：无法换算按缺失；年度冲突拒绝参与批次归并。
        """
        pkg = roster("b24b", ["EDA实验室"], year=None)
        pkg.metadata.applicability_raw = {"适用届别": "某届", "适用对象": "全体本科生"}
        result = await self.make([pkg], "学院有哪些实验室？")
        # 1) 不得生成虚构批次年度（不得出现「20xx 年历史名录」一类表述）
        self.assertNotRegex(result.answer or "", r"20\d{2}\s*年历史",
                            msg="年度无法换算时不得凭空生成批次年")
        self.assertNotIn("历史名录", result.answer or "")
        # 2) 不得用不合格证据作答：既不能答成名录，也不能给出 citation
        self.assertIn(result.status, ("needs_clarification", "insufficient_evidence"),
                      msg=f"实际 {result.status}/{result.answer_mode}")
        self.assertEqual(result.citations, [], msg="不得引用无法确定年度的证据")

    # ---- B25 名录统计句（裁决 #6）----

    @unittest.expectedFailure
    async def test_b25a_directory_statistics_sentence_is_fixed(self):
        """B25-a：24 条记录、top_k=20 → 固定句「共 24 条实验室记录，本次展示 20 条，完整表见来源」。

        已知缺陷 D-A4-08：现实现写「已核验 24 条实验室记录，以下列出 20 条，完整资料见来源」。
        """
        big = roster("b25", [f"实验室{i:02d}" for i in range(1, 25)], year=2026)
        result, wf = await self.make_with_workflow([big], "2026年学院有哪些实验室？")
        wf.top_k = 20
        result = await wf.run(AgentRequest(request_id=uuid4(), conversation_id=uuid4(),
                                          query="2026年学院有哪些实验室？", history=[]))
        self.assertAnsweredHistorical(result)
        self.assertIn("共 24 条实验室记录，本次展示 20 条，完整表见来源", result.answer)

    @unittest.expectedFailure
    async def test_b25b_n_is_enumeration_count_not_display_count(self):
        """B25-b（v1.5 新口径）：不足 24 条时 N=完整枚举去重后的有效记录数，K=实际展示数。

        裁决 #6 + 执行表回填口径：固定句「共 N 条实验室记录，本次展示 K 条，完整表见来源」，
        不得虚报 24，也不得把展示数当 N。
        已知缺陷 D-A4-08（同 B25-a）：现实现写「已核验 N 条…以下列出 K 条」。
        """
        small = roster("b25b", [f"实验室{i}" for i in range(1, 6)], year=2026)
        result = await self.make([small], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertNotIn("共 24 条", result.answer, msg="不得虚报 24 条")
        self.assertEqual(len(result.citations), 5)
        # N=5（完整枚举），K=5（全部展示）
        self.assertIn("共 5 条实验室记录，本次展示 5 条，完整表见来源", result.answer)


class A4S4RegressionTests(A4TestCase):
    """S4 可运行场景回归：状态 / 追问 / 证据不足 / citations。"""

    async def test_s4_03_and_c1_personal_admission_without_year(self):
        """S4-03 / C1：大二能否进 EDA（无年度）→ 证据不足，不追问年度，不用历史 R3。"""
        result = await self.make([roster("s403", ["EDA创新实验室"], year=2026)],
                                 "我大二能进 EDA 实验室吗？")
        self.assertInsufficient(result)
        self.assertIsNone(result.clarifying_question)

    async def test_s4_04_resource_topic_is_clarified(self):
        """S4-04：学院有什么资源？→ needs_clarification。"""
        result = await self.make([roster("s404", ["EDA实验室"], year=2026)], "学院有什么资源？")
        self.assertClarification(result)

    async def test_s4_05_vague_lab_question_is_clarified(self):
        """S4-05：EDA 实验室怎么样？→ needs_clarification。"""
        result = await self.make([roster("s405", ["EDA实验室"], year=2026)], "EDA 实验室怎么样？")
        self.assertClarification(result)

    async def test_s4_06_curriculum_location_is_clarified(self):
        """S4-06：培养方案在哪看？→ needs_clarification。"""
        result = await self.make([roster("s406", ["EDA实验室"], year=2026)], "培养方案在哪看？")
        self.assertClarification(result)

    async def test_s4_10_unknown_lab_is_insufficient(self):
        """S4-10：库内无资料的实验室研究什么？→ 证据不足。"""
        result = await self.make([roster("s410", ["EDA实验室"], year=2026)],
                                 "量子计算实验室研究什么？")
        self.assertInsufficient(result)

    async def test_s4_17_college_notice_blocked_by_p3(self):
        """S4-17：学院的通知在哪看？→ 前置 P3 未满足（R1 通知目录未入库）。

        A4 目标为 answered/procedure_reference，但 P3 未满足时应记 BLOCKED，
        当前实现返回证据不足（不是错误，属前置未达成）。
        """
        result = await self.make([roster("s417", ["EDA实验室"], year=2026)], "学院的通知在哪看？")
        self.assertInsufficient(result)  # BLOCKED：P3 未满足，非产品缺陷

    async def test_s4_19_current_contact_is_insufficient(self):
        """S4-19：现在该联系哪个实验室负责人？→ 证据不足（无当前招募通知）。"""
        result = await self.make([r3_notice("s419", "EDA实验室", year=2026)],
                                 "现在该联系哪个实验室负责人？")
        self.assertInsufficient(result)

    async def test_s4_20_live_quota_is_insufficient(self):
        """S4-20：青禾计划现在还剩几个名额？→ 证据不足（无实时名额资料）。"""
        result = await self.make([roster("s420", ["EDA实验室"], year=2026)],
                                 "青禾计划现在还剩几个名额？")
        self.assertInsufficient(result)
        self.assertEqual([w.code for w in result.warnings], ["LIVE_LAB_QUOTA_UNVERIFIED"])

    async def test_s4_23_and_c3_current_entry_without_current_notice(self):
        """S4-23 / C3：现在能进 EDA 实验室吗？→ 证据不足（无当前通知）。"""
        result = await self.make([roster("s423", ["EDA创新实验室"], year=2026)],
                                 "现在能进 EDA 实验室吗？")
        self.assertInsufficient(result)

    async def test_s4_23b_current_notice_must_be_current_policy(self):
        """S4-23b（v1.5 新口径）：有已审核当前 R3 通知 → answered / current_policy。

        裁决 #5：`procedure_reference` 只用于办理流程参考，不能替代当前招募状态。
        #66/#68 后已修复（原 D-A4-09 返回 procedure_reference），本轮转为正常通过断言。
        说明：本用例用合成 current R3 验证代码分支；正式资料验收仍待 P1 当前通知入库。
        """
        current = r3_notice("s423b", "EDA创新实验室", year=2026, contact="甲老师",
                            status="current", deadline=date(2027, 3, 31))
        result = await self.make([current], "现在能进 EDA 实验室吗？")
        self.assertEqual((result.status, result.answer_mode),
                         ("answered", "current_policy"),
                         msg=f"实际 {result.status}/{result.answer_mode}")

    async def test_s4_24_expired_history_must_not_pretend_current_recruitment(self):
        """S4-24：存在已截止历史 R3、无当前 R3，问「现在还招吗」→ 证据不足，citations 为空，不引用历史通知。"""
        expired = r3_notice("s424", "EDA创新实验室", year=2026, status="expired",
                            deadline=date(2026, 10, 31))
        result = await self.make([expired], "这个实验室现在还招吗？")
        self.assertInsufficient(result)
        self.assertEqual(result.citations, [], msg="不得引用已截止的历史通知")
        self.assertNotIn("8人", result.answer or "", msg="不得把历史名额当作当前招募")

    async def test_s4_08_past_closure_answers_its_own_year(self):
        """S4-08：明确问「2026 年青禾计划报名截止了吗」→ answered/historical。

        合成资料已人工签核且 enabled，按 A4 v1.5 应回答该年度已截止（2026-10-31）并给 citation。
        注意：这是**合成资料**的正向验收；真实资料未签核的阻塞态由下一条用例单独覆盖。

        问句含「报名/截止」，但必须与「现在还招吗」等当前状态问句区分开：
        前者回答历史事实，后者仍判证据不足。
        """
        pkg = r3_notice("s408", "EDA创新实验室", year=2026, status="expired",
                        deadline=date(2026, 10, 31))
        pkg.metadata.title = "2026年青禾计划实验室招募通知"
        pkg.chunks[0].content = (
            pkg.chunks[0].content
            .replace("## 2026年实验室招募通知", "## 2026年青禾计划实验室招募通知")
            .replace("计划接收人数（G3）：\n8人",
                     "计划接收人数（G3）：\n8人\n\n报名截止日期为2026年10月31日。\n\n本通知为青禾计划实验室招募。")
        )
        result = await self.make([pkg], "2026 年青禾计划报名截止了吗？")
        self.assertAnsweredHistorical(result)
        self.assertIn("2026年10月31日", result.answer, msg="应说明该年度的截止日期")
        self.assertIn("截止", result.answer)
        self.assertEqual(len(result.citations), 1, msg="应给出该年度通知的 citation")

    async def test_s4_08_prose_keywords_are_not_a_structured_notice(self):
        """S4-08 负向：普通叙述只提到字段名、没有字段标签和值 → 不得借用 deadline_on。"""
        pkg = r3_notice("s408p", "EDA创新实验室", year=2026, status="expired",
                        deadline=date(2026, 10, 31))
        pkg.metadata.title = "2026年青禾计划实验室招募通知"
        pkg.chunks[0].content = (
            "本通知介绍了实验室名称、联系人、联系电话或邮箱和计划接收人数等事项，具体信息另行通知。"
        )
        result = await self.make([pkg], "2026 年青禾计划报名截止了吗？")
        self.assertInsufficient(result)

    async def test_s4_08_generic_college_notice_is_not_lab_recruitment(self):
        """S4-08 负向：普通学院通知的报名截止问句不得被识别为实验室招募。"""
        pkg = r3_notice("s408g", "EDA创新实验室", year=2026, status="expired",
                        deadline=date(2026, 10, 31))
        pkg.metadata.title = "2026年学院通知"
        result = await self.make([pkg], "2026 年学院通知报名截止了吗？")
        self.assertEqual((result.status, result.answer_mode),
                         ("needs_clarification", None))
        self.assertEqual(result.citations, [])

    async def test_s4_08_structured_notice_without_date_is_insufficient(self):
        """S4-08 负向：结构化 R3 有 deadline_on，但引用原文没有日期 → 证据不足、空 citations。"""
        pkg = r3_notice("s408nd", "EDA创新实验室", year=2026, status="expired",
                        deadline=date(2026, 10, 31))
        pkg.metadata.title = "2026年青禾计划实验室招募通知"
        result = await self.make([pkg], "2026 年青禾计划报名截止了吗？")
        self.assertInsufficient(result)
        self.assertEqual(result.citations, [])

    async def test_s4_08_month_day_with_year_only_in_question_is_insufficient(self):
        """S4-08 严格 D4：原文无年份时，用户问句中的 2026 也不得补全年份。"""
        pkg = r3_notice("s408qy", "EDA创新实验室", year=2026, status="expired",
                        deadline=date(2026, 10, 31))
        pkg.metadata.title = "青禾计划实验室招募通知"
        pkg.chunks[0].content = (
            "## 青禾计划实验室招募通知\n\n实验室名称（B3）：\nEDA创新实验室\n\n"
            "联系人（E3）：\n甲老师\n\n联系电话或邮箱（F3）：\ncontact@example.invalid\n\n"
            "计划接收人数（G3）：\n8人\n\n报名截止日期为10月31日。"
        )
        result = await self.make([pkg], "2026 年青禾计划报名截止了吗？")
        self.assertInsufficient(result)
        self.assertEqual(result.citations, [])
        self.assertEqual([w.code for w in result.warnings], ["REQUESTED_FACT_NOT_FOUND"])

    async def test_s4_08_package_title_year_does_not_fill_source_year(self):
        """S4-08 U6：人工包标题有 2026，但官方原文无年份 → 仍证据不足。"""
        pkg = r3_notice("s408pt", "EDA创新实验室", year=2026, status="expired",
                        deadline=date(2026, 10, 31))
        pkg.metadata.title = "2026年青禾计划实验室招募通知"
        pkg.chunks[0].content = (
            "## 青禾计划实验室招募通知\n\n实验室名称（B3）：\nEDA创新实验室\n\n"
            "联系人（E3）：\n甲老师\n\n联系电话或邮箱（F3）：\ncontact@example.invalid\n\n"
            "计划接收人数（G3）：\n8人\n\n报名截止日期为10月31日。"
        )
        result = await self.make([pkg], "2026 年青禾计划报名截止了吗？")
        self.assertInsufficient(result)
        self.assertEqual(result.citations, [])
        self.assertEqual([w.code for w in result.warnings], ["REQUESTED_FACT_NOT_FOUND"])

    async def test_s4_08_month_day_with_unique_year_in_source_heading_answers(self):
        """S4-08 正向：原文正文标题载明唯一 2026 年、截止只写月日 → 可补全年份。"""
        pkg = r3_notice("s408ty", "EDA创新实验室", year=2026, status="expired",
                        deadline=date(2026, 10, 31))
        pkg.metadata.title = "青禾计划实验室招募通知"
        pkg.chunks[0].content = (
            "## 2026年青禾计划实验室招募通知\n\n实验室名称（B3）：\nEDA创新实验室\n\n"
            "联系人（E3）：\n甲老师\n\n联系电话或邮箱（F3）：\ncontact@example.invalid\n\n"
            "计划接收人数（G3）：\n8人\n\n报名截止日期为10月31日。"
        )
        result = await self.make([pkg], "2026 年青禾计划报名截止了吗？")
        self.assertAnsweredHistorical(result)
        self.assertIn("2026年10月31日", result.answer)
        self.assertEqual(len(result.citations), 1)

    async def test_s4_08_month_day_without_year_context_is_insufficient(self):
        """S4-08 负向：原文只有月日、问句是跨两个自然年的学年 → 不得用 deadline_on 补年份。"""
        pkg = r3_notice("s408my", "EDA创新实验室", year=2025, status="expired",
                        deadline=date(2025, 10, 31))
        pkg.metadata.title = "EDA创新实验室招募通知"
        pkg.chunks[0].content = (
            "## 实验室招募通知\n\n实验室名称（B3）：\nEDA创新实验室\n\n"
            "联系人（E3）：\n甲老师\n\n联系电话或邮箱（F3）：\ncontact@example.invalid\n\n"
            "计划接收人数（G3）：\n8人\n\n报名截止日期为10月31日。"
        )
        result = await self.make([pkg], "2025—2026学年EDA创新实验室报名截止了吗？")
        self.assertInsufficient(result)
        self.assertEqual(result.citations, [])
        self.assertEqual([w.code for w in result.warnings], ["REQUESTED_FACT_NOT_FOUND"])

    async def test_s4_08_blocked_when_source_not_released(self):
        """S4-08 阻塞态（P1）：资料未开放检索（retrieval_status=blocked）→ 证据不足。

        这一态表示「真实资料尚未签核放行」，不能用它反推 S4-08 通过，也不能当作失败。
        """
        pkg = r3_notice("s408b", "EDA创新实验室", year=2026, status="expired",
                        deadline=date(2026, 10, 31), retrieval="blocked")
        pkg.metadata.title = "2026年青禾计划实验室招募通知"
        result = await self.make([pkg], "2026 年青禾计划报名截止了吗？")
        self.assertInsufficient(result)


if __name__ == "__main__":
    unittest.main()
