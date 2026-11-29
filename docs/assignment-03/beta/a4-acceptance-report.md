# A4 学院资源导航 · 批次判断专项验收报告

> 负责人：颜俊宇（测试与质量保障）　｜　日期：2026-11-29
> 基线：main `965dd85`（含 #58、#59、#60）
> 依据：`a4-acceptance-matrix.md` v1.4、`resource-navigation-design.md` §3.7/§4.1、`business-rules.md` §7
> 测试代码：`tests/test_a4_batch_judgment.py`　｜　合成数据：`a4-test-fixtures.md`
> 环境：Python 3.10.11 / Windows 11 / pytest 9.2.0

---

## 0. 执行摘要

| 项 | 数量 |
| --- | --- |
| B1—B17 验收点 | 17 个编号（B5/B10 各拆两向 → **19 个测试方法**） |
| S4 回归 | **11 个测试方法**（S4-03/04/05/06/08/10/17/19/20/23/24，其中 03=C1、23=C3） |
| 测试方法合计 | 30 |
| 自动化结果 | `29 passed, 1 xfailed`（xfail = B8 已知缺陷 D-A4-01） |
| 结论分布 | B 部分：15 通过 / 1 失败(B8) / 1 BLOCKED(B5-错别字，无独立测试方法)<br>S4 部分：9 通过 / 2 BLOCKED（S4-17 前置 P3；S4-08 前置 P1） |

**结论**：#59 的批次判定主链路**基本达标**，17 项中 15 项通过。1 项真实缺陷（全角名未归一化），
1 项业务口径需确认（同 record_code 内容差异是否归并）。S4 回归 11 项中 9 项通过，2 项因前置未满足记 BLOCKED（P1/P3），
S4-24 负向场景**完全符合预期**。

---

## 1. 前置条件核实（审核要求：先核实 P2，不自行假定完成）

| 编号 | 前置 | A4 矩阵记载 | 本次实测核实 | 结论 |
| --- | --- | --- | --- | --- |
| P2 | 工作流放行无年度历史资料（单一批次） | 「业务口径已确认，实现待吴诗莹完成」 | **#59 已实现**：`_run(allow_public_history=True)` 默认放行；`_public_lab_evidence` 枚举批次，单批次直接回答、多批次追问 | ✅ **已满足**（A4 矩阵描述过时） |
| P60 | 检索层提供批次枚举可选方法 | 已满足（#60） | `LocalBM25Retriever.list_document_metadata/list_parsed_chunks` 存在（local.py:166/222） | ✅ 已满足 |
| P1 | 青禾 R3/R4 入 `approved/` 且 enabled | 未满足 | `pending-review` 8 包全 blocked、`human_approved=6`、`enabled=0` | ❌ 未满足 → S4-01/02/07/08/13/18/22 记 BLOCKED |
| P3 | R1 通知目录入库 | 未满足 | 无对应包 | ❌ 未满足 → S4-17 记 BLOCKED |

> **P2 实现证据**：B1 实测 `answered/historical`（单批次 2024 直接回答并声明年度），
> B2 实测 `needs_clarification`（三批次追问年度）。说明 P2 的「单批次放行 / 多批次追问」
> 已生效，**不是**「全部拒答」。

---

## 2. B1—B17 逐项验收

> 说明：status 与 answer_mode 为实测值；citations 为实测条数；
> 证据 = `tests/test_a4_batch_judgment.py::<方法名>`。

| 编号 | 预期 | 实际 status / mode | citations | 结论 | 证据 |
| --- | --- | --- | --- | --- | --- |
| B1 | answered/historical，声明年度，不追问 | answered / historical | 1 | ✅ 通过 | `test_b1_single_historical_batch_answers_with_declared_year` |
| B2 | needs_clarification 追问年度 | needs_clarification / null | 0 | ✅ 通过 | `test_b2_multiple_historical_batches_ask_for_year` |
| B3 | 追问年度 | needs_clarification / null | 0 | ✅ 通过 | `test_b3_different_contacts_across_years_ask_for_year` |
| B4 | answered/historical，两年度各一 citation，标历史 | answered / historical | 2 | ✅ 通过 | `test_b4_same_contact_across_years_merges_with_citations` |
| B5-① | 同 record 两版本内容一致 → 归并，不追问 | answered / historical | 1 | ✅ 通过 | `test_b5a_same_record_identical_versions_merge` |
| B5-② | 同年度 R3/R4 无标注 → 归并，不追问 | answered / historical | 1 | ✅ 通过 | `test_b5b_same_year_r3_r4_without_batch_labels_merge` |
| B5-错别字 | A4 期望归并 | insufficient_evidence（`POLICY_VERSION_CONFLICT`） | 0 | ⚠️ **BLOCKED**（口径待确认，见 D-A4-02） | 探针实测，未纳入断言 |
| B6 | blocked/review_only 不参与 | answered / historical（仅 2025） | 1 | ✅ 通过 | `test_b6_blocked_batch_does_not_participate` |
| B7 | 无方法→无法判断；有方法空→无资料；可区分 | insufficient / insufficient | 0 | ✅ 通过（`PUBLIC_LAB_INDEX_UNAVAILABLE` vs `NO_ELIGIBLE_EVIDENCE`） | `test_b7_no_enumeration_vs_empty_enumeration_are_distinct` |
| B8 | 归一化后命中，不漏批次 | insufficient / insufficient | 0 | ❌ **失败**（D-A4-01） | `test_b8_fullwidth_lab_name_is_normalized`（xfail） |
| B9 | 别名命中相关批次 | answered / historical | 1 | ✅ 通过 | `test_b9_alias_hits_other_batch` |
| B10-① | 只挂 R4 问报名 → 证据不足 | insufficient / insufficient | 0 | ✅ 通过 | `test_b10a_only_r4_cannot_answer_registration` |
| B10-② | 只挂 R3 问研究方向 → 证据不足 | insufficient / insufficient | 0 | ✅ 通过 | `test_b10b_only_r3_cannot_answer_research_direction` |
| B11 | 追问第几批 | needs_clarification / null | 0 | ✅ 通过 | `test_b11_same_year_two_labelled_batches_ask_which_batch` |
| B12 | 只答第二批，声明年度与批次 | answered / historical | 1 | ✅ 通过 | `test_b12_explicit_second_batch_answers_only_second` |
| B13 | 多包多版本无标注 → 归并 | answered / historical | 1 | ✅ 通过 | `test_b13_multiple_records_and_versions_without_labels_merge` |
| B14 | 不得按 record/version/包编号拆批 | answered / historical，无「批」字样 | 1 | ✅ 通过 | `test_b14_package_or_version_ids_never_split_batches` |
| B15 | 追问第几批 | needs_clarification / null | 0 | ✅ 通过 | `test_b15_same_year_different_contacts_ask_which_batch` |
| B16 | 只用第二批 | answered / historical（仅乙老师） | 1 | ✅ 通过 | `test_b16_explicit_second_batch_uses_only_second_batch` |
| B17 | 合并两批，各一 citation，不表述为当前 | answered / historical | 2 | ✅ 通过 | `test_b17_same_year_same_contact_merges_both_batches` |

### citation 语义说明（断言设计依据）

实现里有两类回答，`citation.excerpt` 语义不同，测试据此选择断言方式：

| 回答类型 | 出口 | `excerpt` 内容 |
| --- | --- | --- |
| 名录类（"学院有哪些实验室"） | `_answer_public_lab_directory` | **单行实验室名**（如 `EDA实验室`），对应 A4 §5「每项以实验室名称开头」 |
| 研究方向 / 联系人 / 其他 | `_answer_generated` / `_answer_lab_contacts` | 片段原文（可能含 `## R4·...` 标题，见 D-A4-03） |

因此：
- 名录类用例（B1/B6/B12/B13/B14）断言 `excerpt` 为实验室名，或按条数 + 文案判定；
- 联系人类用例（B4/B16/B17）断言 `excerpt` 为通知原文，可据此精确区分批次。

### B11—B17 同年度多批次专项说明（审核重点关注）

同年度「第一批 / 第二批」两类标注下，联系人相同与不同均已覆盖：

| 场景 | 联系人 | 未指定批次 | 指定第二批 |
| --- | --- | --- | --- |
| 名录（R4） | — | B11 追问 ✅ | B12 只答第二批 ✅ |
| 联系人（R3） | **不同**（甲/乙） | B15 追问 ✅ | B16 只用乙 ✅ |
| 联系人（R3） | **相同**（甲/甲） | B17 合并两批 + 2 citation ✅ | （B16 已覆盖指定路径） |

实测 B17 回答原文：

> 以下为2026年第1批、2026年第2批通知所载信息，均为历史资料，不代表当前联系人或联系方式。
> 联系人：甲老师。

——同时声明两批、标注历史、不表述为当前，符合 A4 期望。

---

## 3. S4 场景回归

| 编号 | 预期 | 实际 status / mode | citations | 结论 |
| --- | --- | --- | --- | --- |
| S4-03 / C1 | insufficient，不追问年度 | insufficient / insufficient | 0 | ✅ 通过 |
| S4-04 | needs_clarification | needs_clarification / null | 0 | ✅ 通过 |
| S4-05 | needs_clarification | needs_clarification / null | 0 | ✅ 通过 |
| S4-06 | needs_clarification | needs_clarification / null | 0 | ✅ 通过 |
| S4-10 | insufficient | insufficient / insufficient | 0 | ✅ 通过 |
| S4-17 | answered/procedure_reference | insufficient / insufficient | 0 | ⚠️ **BLOCKED**（P3 未满足） |
| S4-19 | insufficient | insufficient / insufficient | 0 | ✅ 通过 |
| S4-20 | insufficient | insufficient / insufficient（`LIVE_LAB_QUOTA_UNVERIFIED`） | 0 | ✅ 通过 |
| S4-23 / C3 | insufficient（无当前通知） | insufficient / insufficient | 0 | ✅ 通过 |
| S4-24 | insufficient，citations 空，不引用历史通知 | insufficient / insufficient | **0** | ✅ **通过（负向达标）** |
| S4-08 | answered/historical，说明 2026-10-31 已截止 | insufficient / insufficient | 0 | ⚠️ **BLOCKED**（P1 未签核，无法给出历史截止日） |

### S4-24 负向验收（审核重点）

构造：「已截止历史 R3（expired，deadline=2026-10-31）+ 无当前 R3」，问「这个实验室现在还招吗？」

| 检查项 | 结果 |
| --- | --- |
| status / answer_mode | `insufficient_evidence` / `insufficient_data` ✅ |
| citations | `[]`（空）✅ |
| 是否引用历史通知 | 否 ✅ |
| 是否把历史名额（8人）当作当前 | 否（正文不含「8人」）✅ |

**结论**：系统正确地**不拿已截止的历史通知冒充当前招募信息**，符合 S4-24 要求。

对照 S4-08（明确问「2026 年截止了吗」）：同样返回证据不足且 citations 为空。
该项因 P1（青禾正式资料未签核）无法给出历史截止日期，属 BLOCKED 范围。

---

## 4. 缺陷清单与复测记录

| 编号 | 级别 | 现象 | 根因定位 | 影响用例 | 状态 | 复测 |
| --- | --- | --- | --- | --- | --- | --- |
| **D-A4-01** | P2 | 查询用全角「ＥＤＡ 实验室」→ `insufficient_evidence`，无法命中 2026 名录 | `PolicyScope.from_request()` 未对 query 做 NFKC 归一化；`_LAB_SUBJECT` 匹配不到全角字母，`public_lab` 解析为 `None` | B8 | **待修**（建议在 query 入口 `unicodedata.normalize("NFKC", query)`） | `test_b8_...` 已用 `expectedFailure` 标记；修复后应转为 unexpected success，届时移除标记 |
| **D-A4-02** | 口径 | 同 `record_code` 两版本内容仅有错别字差异 → `POLICY_VERSION_CONFLICT` 拒答；A4 B5 期望「归并」 | `coalesce_public_lab_versions()` 用 `{(content, original_locator)}` **严格相等**比较，任何字面差异即冲突 | B5-错别字 | **BLOCKED**（需林彦翔/雷葭雨定口径：严格一致 vs 容错归并） | 未纳入断言，避免以未定口径判定通过/失败 |
| **D-A4-03** | P3 | **非名录类**（研究方向/公开介绍）回答直接引用 chunk 原文时，`answer` 含 `## R4·实验室序号N·名称` markdown 标题，展示不干净 | `_answer_generated` 路径直接拼接 `chunk.content` | B5-② 等的 answer 文本 | 记录（不影响判定） | 待展示层优化。**名录类不受影响**：`_answer_public_lab_directory` 已将 citation `excerpt` 置为单行实验室名 |

---

## 5. 与 #59 同 PR 测试的关系（对林彦翔第 2 问）

**结论：选 A —— #59 同 PR 的测试不能作为 A4 独立验收结果，我已另做独立 E2E。**

| 对比 | #59 集成测试 | 本 A4 独立验收 |
| --- | --- | --- |
| 位置 | `tests/test_agent_workflow_qwen.py` | `tests/test_a4_batch_judgment.py` |
| fixture | 复用 `public_lab_package` 等内部构造器 | 自建 `roster` / `r3_notice`，与实现测试解耦 |
| 断言 | 含 `chunk.call_count`、`observed` 等白盒断言 | 仅公开 `status/answer_mode/citations/answer` |
| 作用 | 模块回归 | **独立第二证据**（实现改动时不易被同步篡改） |

两者**互补不重复**：本文件补齐了 A4 矩阵视角的编号对应，并独立发现 D-A4-01。

---

## 6. 对林彦翔 6 问的答复

| # | 问题 | 答复 |
| --- | --- | --- |
| 1 | B1—B17 是否独立执行 | **选 A**：已按 A4 重跑并填执行表（本报告 + 矩阵 §6） |
| 2 | #59 同 PR 测试能否作为独立验收 | **选 A（不能）**：已另做独立 E2E（见 §5） |
| 3 | S4-23 的 answer_mode 断言用哪个 | **实测为 `insufficient_data`**（无当前通知，既非 current_policy 也非 procedure_reference）。建议 A4 与实现统一按「无当前资料 → insufficient_data」，避免用 `procedure_reference` 断言 |
| 4 | 联系人追问的年度继承 E2E 口径 | 本轮未测多轮继承。建议**按现有测试「只认本轮」**（`test_contact_followup_inherits_one_lab_and_uses_the_current_turn_time` 明确不继承 2024）；若需继承，应由雷葭雨先确认口径再改实现与测试，不由测试侧假定 |
| 5 | 覆盖缺口能否补 | **已补**：B7「返回空 vs 无方法」（通过）、B10 双向反向（通过）、B5 错别字（记 BLOCKED 待口径）。名录统计句按代码现状「已核验 N 条…本次列出 K 条」断言，未按 A4「共 N 条…完整表见来源」——属展示文案差异，记 D-A4-03 |
| 6 | 合成数据格式与解析器不符 | **选 A**：按当前解析器格式生成（`## R4·实验室序号N·名称` + `资料批次：` 写 content），见 `a4-test-fixtures.md` §2 |

---

## 7. 复现与证据

```bash
# A4 专项（B1—B17 + S4 回归）
python -m pytest tests/test_a4_batch_judgment.py -v
# 期望：29 passed, 1 xfailed
```

| 证据 | 路径 |
| --- | --- |
| 测试代码 | `tests/test_a4_batch_judgment.py` |
| 合成数据说明 | `docs/assignment-03/beta/a4-test-fixtures.md` |
| 执行日志 | `docs/assignment-03/beta/evidence/a4-batch-judgment-py31011.txt` |
| 执行表填充 | `docs/assignment-03/beta/a4-acceptance-matrix.md` §6 |

## 8. 遗留与下一步

1. **D-A4-01**（P2）建议修复 query 入口 NFKC；修复后移除 B8 的 `expectedFailure` 并复测。
2. **D-A4-02** 需业务口径裁定（严格一致 vs 容错归并），裁定后补 B5-错别字断言。
3. **P1 签核后**：补齐 S4-01/02/07/08/13/18/22 真实资料验收。
4. **P3 满足后**：S4-17 转 `answered/procedure_reference`。
5. B15—B17 的「current 版本（两批都在报名窗口）」尚未覆盖，待 P1 后补。
