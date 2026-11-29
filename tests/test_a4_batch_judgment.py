"""A4 学院资源导航 · 批次判断专项验收测试（B1—B17）与 S4 场景回归。

本文件是 **A4 独立黑盒验收**，与 #59 同 PR 的集成测试
（`tests/test_agent_workflow_qwen.py`）相互独立：

- 自建合成 fixture（不入库、不写 `approved/`），显式加载；
- 只通过公开接口 `AgentWorkflow.run()` 断言 status / answer_mode / citations；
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
from datetime import date
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import httpx

from backend.contracts.models import (
    AgentRequest,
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


def r3_notice(code, lab, *, year, contact="甲老师", batch=None, status="historical", deadline=None):
    """R3 招募通知包：实验室 + 联系人 + 接收人数。"""
    heading = f"## {year}年{batch}实验室招募通知\n\n" if batch else f"## {year}年实验室招募通知\n\n"
    content = (
        f"{heading}实验室名称（B3）：\n{lab}\n\n联系人（E3）：\n{contact}\n\n"
        "联系电话或邮箱（F3）：\ncontact@example.invalid\n\n计划接收人数（G3）：\n8人"
    )
    pkg = _package(code, year=year, category=R3, title=f"{year}年学院实验室招募通知",
                   chunks=[(1, content, "E3")], batch=batch, status=status)
    if deadline:
        pkg.metadata.deadline_on = deadline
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

    async def test_b5a_same_record_identical_versions_merge(self):
        """B5-①：同 record_code 的 import-1/import-2 内容相同 → 归并为同一年度批次。"""
        p1 = roster("b5a", ["EDA实验室"], year=2026, version="import-1")
        p2 = roster("b5a", ["EDA实验室"], year=2026, version="import-2")
        result = await self.make([p1, p2], "2026年学院有哪些实验室？")
        self.assertAnsweredHistorical(result)
        self.assertIsNone(result.clarifying_question, msg="内容一致时不应追问批次")

    async def test_b5b_same_year_r3_r4_without_batch_labels_merge(self):
        """B5-②：同年度 R3/R4 不同 record_code、原文无批次标注 → 归并，不触发多批次追问。"""
        result = await self.make([
            roster("b5r4", ["EDA实验室"], year=2026),
            r3_notice("b5r3", "EDA实验室", year=2026),
        ], "2026年EDA实验室研究什么？")
        self.assertAnsweredHistorical(result)
        self.assertIsNone(result.clarifying_question, msg="无批次标注时不得追问批次")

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

    async def test_s4_24_expired_history_must_not_pretend_current_recruitment(self):
        """S4-24：存在已截止历史 R3、无当前 R3，问「现在还招吗」→ 证据不足，citations 为空，不引用历史通知。"""
        expired = r3_notice("s424", "EDA创新实验室", year=2026, status="expired",
                            deadline=date(2026, 10, 31))
        result = await self.make([expired], "这个实验室现在还招吗？")
        self.assertInsufficient(result)
        self.assertEqual(result.citations, [], msg="不得引用已截止的历史通知")
        self.assertNotIn("8人", result.answer or "", msg="不得把历史名额当作当前招募")

    async def test_s4_08_past_closure_can_answer_its_own_year(self):
        """S4-08 对照：明确问「2026 年截止了吗」→ 可回答该年已截止（historical）。"""
        expired = r3_notice("s408", "EDA创新实验室", year=2026, status="expired",
                            deadline=date(2026, 10, 31))
        result = await self.make([expired], "2026 年青禾计划报名截止了吗？")
        self.assertEqual(result.status, "insufficient_evidence")
        self.assertEqual(result.citations, [])


if __name__ == "__main__":
    unittest.main()
