# A4 学院资源导航 · 批次判断专项验收报告（v1.5 口径）

> 负责人：颜俊宇（测试与质量保障）　｜　日期：**2026-12-04**（最终验收材料）
> 测试基线：**`394587d`**（main，含 #73/#74/#75/#80/#81/#83/#84/#85/#86）
> 依据：A4 矩阵 v1.5（#67 `b187d3e`）+ #75 的 D4/U5 + #86 的 U6 裁定
> 矩阵维护：由林彦翔（#82）与实现侧负责；**本报告不修改矩阵**，只记录实测结果
> 测试代码：`tests/test_a4_batch_judgment.py`（**72 个方法**）　｜　合成数据：`a4-test-fixtures.md`
> 环境：Python 3.10.11 / Windows 11 / pytest 9.2.0

---

## 0. 执行摘要

| 项 | 数量 |
| --- | --- |
| 测试方法合计 | **72** |
| ✅ 通过（符合 v1.5 口径） | **68** |
| ⚠️ xfail（范围外未修，按组长要求保留） | **4** |
| 🔒 pytest skip（技术性跳过） | **0** |
| ⚠️ **业务验收状态 BLOCKED** | **1**（S4-17：P3 前置未满足） |
| 自动化结果 | `68 passed, 4 xfailed` |
| 全量 | **0 failed** / 829 passed / 3 skipped / 4 xfailed / 477 subtests / 2 warnings（详见 §6.2.1） |

> **两种 BLOCKED 口径必须分开看**：
> - **pytest 层**：`0 skipped` —— 指没有用例被技术性跳过，72 个方法全部实际执行（通过或 xfail）。
> - **业务验收层**：**S4-17 仍为 BLOCKED** —— 它因 P3（R1 通知目录未入库）未满足而无法验收，
>   当前实现返回 `insufficient` 属**前置未达成**，不是产品缺陷、也不是通过。
>   没有 pytest skip **不等于**前置条件已解除；P3 满足前不得记为通过。

> **重要**：main 上此前的 `439 passed, 1 skipped` 是 **v1.4 旧口径**结果，不能计入 A4 通过。
> 本报告的 **68 项通过**均为**按 v1.5 新口径断言**后得到的。

**结论**（`394587d`，2026-12-04）：72 个测试方法中
**68 通过 / 4 xfail / 0 pytest skip / 0 失败**；全量 **0 failed**。
**业务验收层另有 1 项 BLOCKED（S4-17，P3 前置未满足）**，不因无 pytest skip 视为解除。

**累计 8 项缺陷已修复**（均由实现侧 PR 修复，逐一复验 xfail → PASS）：
D-A4-02 / D-A4-12（#74）、D-A4-05 / D-A4-06（#73）、D-A4-13（#75，另 #86 补 U6）、
D-A4-04 / D-A4-09（#66/#68）、D-A4-10（#68）。

**剩余 4 个 xfail 全为已知「范围外未修」项**，按组长要求保留、不删除、不并入通过：
B8（D-A4-01 全角 NFKC）、B24-a（D-A4-07 届别换算）、B25-a/b（D-A4-08 统计句 N/K）。

**前置条件未满足**：#81 放行的 7 个正式包（466 片段）不含青禾 R3/R4 与 R1 通知目录，
故 P1、P3 均未满足 —— S4-01/02/07/08/13/18/22 正式资料验收仍受 P1 阻塞，S4-17 仍因 P3 BLOCKED。

A4 仍**不能宣布通过**：4 项范围外缺陷未修 + P1/P3 前置未满足。

> **「失败」与「BLOCKED」的记录口径**：矩阵 v1.5 §6.3 与「执行表回填口径（2026-11-29）」
> 已明确——**已实测且拿到确定行为但不符新口径的，记「失败 + 缺陷编号」；依赖未满足、
> 无法测试或实现尚未读取字段的，记 BLOCKED；两者都不算通过**，不得把失败改写成 BLOCKED
> 掩盖实现缺口。本报告严格按此执行。

---

## 1. 前置条件核实

| 编号 | 前置 | v1.5 记载 | 本次核实 |
| --- | --- | --- | --- |
| P2 | 放行无年度历史资料 | 实现已随 #59 合并；**本轮 B1、B2 已实测通过**（B1 单批次放行 `answered/historical`、B2 多批次追问 `needs_clarification`） | ✅ **已满足**（2026-12-04 复验） |
| P60 | 批次枚举方法 | 已满足（#60） | ✅ `list_document_metadata` / `list_parsed_chunks` 存在 |
| P1 | 青禾 R3/R4 入 approved | 未满足 | ❌ → S4-01/02/07/08/13/18/22、S4-23b 正式验收 BLOCKED |
| P3 | R1 通知目录入库 | 未满足 | ❌ → S4-17 BLOCKED |

---

## 2. B1—B17 按 v1.5 复核

| 编号 | v1.5 预期 | 实际 | 结论 | 证据 |
| --- | --- | --- | --- | --- |
| B1 | answered/historical，声明年度 | answered / historical，1 citation | ✅ 通过 | `test_b1_...` |
| B2 | 追问年度 | needs_clarification | ✅ 通过 | `test_b2_...` |
| B3 | 追问年度 | needs_clarification | ✅ 通过 | `test_b3_...` |
| B4 | 合并两年度，各一 citation | answered / historical，2 citation | ✅ 通过 | `test_b4_...` |
| **B5①(p)** | 仅**标点**差异 → 归并 | answered / historical，1 citation | ✅ **通过**（#74 修复 D-A4-02） | `test_b5a1_...` |
| **B5①(t)** | 仅**错别字**差异 → 归并 | answered / historical，1 citation | ✅ **通过**（#74 修复 D-A4-02） | `test_b5a2_...` |
| **B5①(l)** | 仅**排版**差异（名称内部空格）→ 归并 | answered / historical，1 citation | ✅ **通过**（#74 修复 D-A4-02） | `test_b5a3_...` |
| **B5②** | **跨类别业务批次身份归一化**（不代表跨类别枚举） | R3/R4 → 相同 `PublicLabBatch(year=2026)` | ✅ 通过 | `test_b5b_...` |
| B6 | blocked 不参与 | answered，仅 2025；枚举层已过滤 review_only | ✅ 通过 | `test_b6_...` |
| B7 | 无方法 vs 返回空 可区分 | `PUBLIC_LAB_INDEX_UNAVAILABLE` vs `NO_ELIGIBLE_EVIDENCE` | ✅ 通过 | `test_b7_...` |
| **B8** | 全角归一化命中 | insufficient（query 侧未 NFKC） | ❌ **xfail**（D-A4-01，**范围外保留**） | `test_b8_...` |
| B9 | 别名命中 | answered / historical | ✅ 通过 | `test_b9_...` |
| B10① / ② | 类别隔离 | 均为 insufficient | ✅ 通过 | `test_b10a/b_...` |
| B11 | 追问第几批 | needs_clarification | ✅ 通过 | `test_b11_...` |
| B12 | 只答第二批 | answered，1 citation，仅第 2 批 | ✅ 通过 | `test_b12_...` |
| B13 | 多包多版本无标注归并 | answered，不追问 | ✅ 通过 | `test_b13_...` |
| B14 | 不得按 record/version/URL/包编号拆批 | answered，无「第 N 批」序号 | ✅ 通过 | `test_b14_...` |
| B15 | 追问第几批 | needs_clarification | ✅ 通过 | `test_b15_...` |
| B16 | 只用第二批 | answered，citation 含乙不含甲 | ✅ 通过 | `test_b16_...` |
| B17 | 合并两批，各一 citation | answered，2 citation | ✅ 通过 | `test_b17_...` |

> B5② 的通过方式：分别用 `public_lab_index(retriever, R3/R4)` 取 Evidence，各自传入
> `public_lab_batch()`，断言两者返回相同 `PublicLabBatch` —— 即**批次身份归一化**，
> 不代表实际问句跨类别取证据（实际问句仍类别隔离，见 B10）。

---

## 3. B18—B25 + S4-23b（裁决新增）

| 编号 | 裁决 | v1.5 预期 | 实际 | 结论 |
| --- | --- | --- | --- | --- |
| **B18-a** | #1 | 上轮「2025…」→ 本轮「联系人是谁」继承 2025 | answered / historical，含 2025 与甲老师 | ✅ **通过**（#66/#68 已修复 D-A4-04） |
| B18-b | #1 | 上轮「2026 第一批…」→ 继承第一批 | answered / historical，甲老师 | ✅ 通过 |
| B18-c | #1 | 换主题不继承 | 未 answered（追问） | ✅ 通过 |
| **B19-①** | #2 | 仅标点/错别字差异 → 归并 | answered / historical，1 citation | ✅ **通过**（#74，与 B5① 同源） |
| B19-② | #2 | 相关事实不同 → 版本冲突 | insufficient（`POLICY_VERSION_CONFLICT`） | ✅ 通过 |
| B19-③ | #2 | 仅 version_no 不同 → 归并 | answered，1 citation | ✅ 通过 |
| **B19-④** | #2 | 仅 `original_locator` 不同 → 不构成冲突，保留双定位 | answered / historical，citations 保留两个真实定位 | ✅ **通过**（#74 修复 D-A4-12） |
| **B20-a** | #3 | 同批次联系人冲突 → insufficient，不合并不追问 | insufficient / insufficient_data，未追问 | ✅ **通过**（#73 修复 D-A4-05） |
| B20-b | #3 | 同一原文多共同联系人 → 不按冲突 | answered，含甲乙 | ✅ 通过 |
| **B21-a** | #4 | 两批都 current、未指定 → 先追问 | needs_clarification，追问批次 | ✅ **通过**（#73 修复 D-A4-06） |
| **B22-a** | #7 | 双签核 + 来源可追溯 → 参与识别 | answered，答「2026年第2批」 | ✅ **通过** |
| **B22-b** | #7 | 字段级未签核 → 不参与 | answered，无「第2批」 | ✅ **通过** |
| **B22-c** | #7 | 来源不可追溯 → 不参与（fail-closed） | answered，无「第2批」 | ✅ **通过** |
| **B22-d** | #7 | 批次名含学年 → 不合格 | answered，无「第2批」 | ✅ **通过** |
| **B22-e** | #7 | 原文与元数据冲突 → 以原文为准 + warning | answered「2026年第1批」+ `BATCH_METADATA_CONFLICT` | ✅ **通过** |
| **B23** | #8 | R3/R4 并存时实际问句严格类别隔离（批次身份归一化由 B5② 覆盖） | 问名录只枚举 R4、问联系人只枚举 R3，无跨类别取证 | ✅ **通过** |
| **B24-a** | #9 | 2027届 → 批次年 2026 | answered，但写「以下为2027年历史名录」（未换算） | ❌ **xfail**（D-A4-07，**范围外保留**） |
| B24-b | #9 | 届别无法换算 → 按缺失：不生成虚构年度、不用不合格证据 | `insufficient`，citations=0，无「20xx年历史」 | ✅ 通过 |
| **B25-a** | #6 | 「共 24 条实验室记录，本次展示 20 条，完整表见来源」 | 「已核验 24 条…以下列出 20 条，完整资料见来源」 | ❌ **xfail**（D-A4-08，**范围外保留**） |
| **B25-b** | #6 | N=完整枚举数(5)、K=展示数(5)，不虚报 24、不把 K 当 N | 「已核验 5 条…」文案不符 | ❌ **xfail**（D-A4-08，**范围外保留**，同 B25-a） |
| **S4-23b** | #5 | 有 current R3 → `answered` / `current_policy` | answered / current_policy | ✅ **通过**（#66/#68 已修复 D-A4-09） |

> S4-23b 用**合成 current R3**（timeliness=current、deadline 未来）验证代码分支，实测已返回
> `answered` / `current_policy`，**D-A4-09 已由 #66/#68 修复**（此前曾答成
> `procedure_reference`，现不复发）。正式资料验收仍待 P1 当前通知入库。

---

## 4. S4 场景回归

| 编号 | 预期 | 实际 | 结论 |
| --- | --- | --- | --- |
| S4-03 / C1 | insufficient，不追问年度 | 同 | ✅ 通过 |
| S4-04 / 05 / 06 | needs_clarification | 同 | ✅ 通过 |
| S4-08 | answered/historical，说明原文载明的 2026-10-31 已截止 | answered / historical，1 citation，含「2026年10月31日」 | ✅ **通过**（#75 修复 D-A4-13；#86 补 U6） |
| S4-08 阻塞态 | 资料未开放检索 → insufficient | insufficient / insufficient_data，citations=0 | ✅ 通过（P1 状态单独覆盖） |

> **U6（截止日期年份的标题来源）验收结论**：已在本轮实测覆盖并通过 ——
> 「S4-08 原文正文标题唯一 2026 年度」→ `answered`/`historical`（原文正文标题载明年度可补全）；
> 「S4-08 人工包标题有年度」→ `insufficient`（人工填写的资料包标题及其 `RetrievedChunk.title`
> 副本**不得**作为年份依据）。#86 已改为仅使用被引 chunk 正文，行为符合 U6 裁定，
> 不需要再按「待验收」处理。
| S4-10 | insufficient | 同 | ✅ 通过 |
| S4-17 | **待确认（U4 未裁决）** | insufficient_evidence / insufficient_data，citations=0 | ⚠️ **BLOCKED**（P3 未满足 + U4 未裁决，不预设 answered/procedure_reference） |
| S4-19 | insufficient | 同 | ✅ 通过 |
| S4-20 | insufficient（`LIVE_LAB_QUOTA_UNVERIFIED`） | 同 | ✅ 通过 |
| S4-23 / C3 | 无当前通知 → insufficient | 同 | ✅ 通过 |
| S4-24 | insufficient，citations 空，不引用历史 | 同（**负向达标**） | ✅ 通过 |

---

## 5. 缺陷清单

| 编号 | 级别 | 对应裁决/用例 | 现象 | 根因定位 | 状态 |
| --- | --- | --- | --- | --- | --- |
| **D-A4-01** | P2 | B8 | 查询用全角「ＥＤＡ 实验室」→ 证据不足 | `PolicyScope.from_request` 未对 query 做 NFKC | 待修（**范围外保留**） |
| ~~D-A4-02~~ | **P1** | #2 → B5①(p/t/l)/B19① | 同 record 多版本仅**标点/错别字/排版**差异即报 `POLICY_VERSION_CONFLICT` | `coalesce_public_lab_versions` 按 `(content, original_locator)` 全文严格比较，未只比业务事实 | ✅ **已修复**（#74） |
| **D-A4-03** | P3 | B5② 等 | 研究方向类回答 `answer` 含 `## R4·实验室序号N·` 标题 | `_answer_generated` 直拼 `chunk.content` | 待展示优化 |
| ~~D-A4-04~~ | P1 | #1 → B18-a | 上轮明确年度未被本轮继承 | `contextual_request` 曾只继承实验室名 | ✅ **已修复**（#66/#68，B18-a 通过） |
| ~~D-A4-05~~ | **P1** | #3 → B20-a | 同批次两份 R3 联系人不同被合并成「乙、甲」 | `_answer_lab_contacts` 合并多份证据，未做同批次冲突判定 | ✅ **已修复**（#73） |
| ~~D-A4-06~~ | **P1** | #4 → B21-a | 同年度两批都 current 时直接 `LAB_CONTACT_CONFLICT`，未先追问 | 同批次冲突分支早于批次追问分支 | ✅ **已修复**（#73） |
| **D-A4-07** | P2 | #9 → B24-a | `适用届别=2027届` 未换算，批次年输出 2027 | 无届别→学年换算 | 待修（**范围外保留**） |
| **D-A4-08** | P3 | #6 → B25-a / B25-b | 统计句为「已核验 N 条…以下列出 K 条，完整资料见来源」 | `_answer_public_lab_directory` 文案未按裁决固定 | 待修（**范围外保留**） |
| ~~D-A4-09~~ | P1 | #5 → S4-23b | current R3 被答成 `procedure_reference` | 曾命中流程类回答分支 | ✅ **已修复**（#66/#68，S4-23b 通过） |
| ~~D-A4-12~~ | **P1** | #2 → B19-④ | 仅 `original_locator` 不同即报 `POLICY_VERSION_CONFLICT`；且未保留两个来源各自定位 | 同 D-A4-02：signature 把 `(content, original_locator)` 一起严格比较 | ✅ **已修复**（#74） |
| ~~D-A4-13~~ | **P1** | S4-08 | 「2026 年青禾计划报名截止了吗」退化为 `insufficient`（`REQUESTED_FACT_NOT_FOUND`，`topic=None`） | #66 引入 `_PUBLIC_LAB_UNSAFE`（含「报名」「截止」），把该问句整体排除在实验室主题外；`081eac4` 上同一 fixture 可正常 `answered/historical` | ✅ **已修复**（#75 + #86） |
| ~~D-A4-10~~ | — | #7 → B22 | `temporal_notes["资料批次"]` 读取与三类校验未实现 | 由赵紫龙 #68 实现 | ✅ **已解封**（B22 五类全通过） |
| ~~D-A4-11~~ | 协作项 | #8 → B23 | 测试侧已补「R3/R4 并存时类别隔离」并通过；仅业务层归一化**单测**待吴诗莹补 | 不阻塞验收 | **转协作项** |

> **D-A4-02 的补充说明**：本轮实测发现 `ContractModel` 配置了
> `str_strip_whitespace=True`，**首尾空白差异在契约层已被归一化**——这本身符合裁决
> 「排版不冲突」的精神。因此该缺陷用**标点差异**（句号→感叹号）构造，能稳定复现冲突。

---

### 5.1 缺陷跟踪（2026-12-04 基线）

> 复验三步：跑对应测试 → 核对断言是否真达 v1.5 预期 → 达标才移除 `expectedFailure`。
> 未达标保留 xfail；不得为通过而放宽断言，也不得把未解决失败改标 BLOCKED。

**已修复（8 项，勿回退）**

| 编号 | 用例 | 修复来源 | 复验 |
| --- | --- | --- | --- |
| D-A4-02 | B5①(p/t/l)、B19① | #74 | xfail → PASS |
| D-A4-12 | B19-④ | #74 | xfail → PASS，citations 保留双定位 |
| D-A4-05 | B20-a | #73 | xfail → PASS |
| D-A4-06 | B21-a | #73 | xfail → PASS |
| D-A4-13 | S4-08 | #75（+ #86 补 U6） | xfail → PASS，另 7 个子场景通过 |
| D-A4-04 | B18-a | #66/#68 | PASS |
| D-A4-09 | S4-23b | #66/#68 | PASS |
| D-A4-10 | B22 五类 | #68 | PASS |

**范围外未修（4 个 xfail，按组长要求保留）**

| 编号 | 对应测试 | 说明 |
| --- | --- | --- |
| D-A4-01 | `test_b8_fullwidth_lab_name_is_normalized` | 全角 query 未 NFKC |
| D-A4-07 | `test_b24a_cohort_2027_maps_to_batch_year_2026` | 届别未换算 |
| D-A4-08 | `test_b25a_...`、`test_b25b_...` | 统计句 N/K 文案 |

**业务 BLOCKED（非缺陷）**：S4-17 —— P3（R1 通知目录未入库）未满足；
#81 放行的 7 包不含 R1 与青禾，P1 亦未满足。

## 6. 实际执行记录（可复核）

> 逐行执行表由矩阵 §6 维护（负责人：林彦翔 #82 / 实现侧）；本节只记录**这次实际跑了什么、结果是什么**。

### 6.1 基线

| 项 | 值 |
| --- | --- |
| **基线 SHA** | **`394587d`**（main） |
| 该基线包含 | #73 / #74 / #75 / #80 / #81 / #83 / **#84** / #85 / #86 |
| 环境 | Python 3.10.11 · Windows 11 · pytest 9.2.0 |
| 执行日期 | 2026-12-04 |

### 6.2 命令与结果

```bash
# ① A4 专项
python -m pytest tests/test_a4_batch_judgment.py -v
# → 68 passed, 4 xfailed in 7.95s

# ② 全量回归
python -X utf8 -m pytest tests/ -q
# → 829 passed, 3 skipped, 4 xfailed, 2 warnings, 477 subtests passed in 73.49s   （0 failed）
```

**执行证据（可追溯）**：

| 日志 | 内容 |
| --- | --- |
| `docs/assignment-03/beta/evidence/a4-batch-judgment-py31011.txt` | A4 专项逐用例结果（`-v`，含 xfail 明细） |
| `docs/assignment-03/beta/evidence/a4-full-regression-py31011.txt` | 全量回归输出（含 passed/skipped/xfailed/subtests 汇总与耗时） |

两份日志均已脱敏（`<REPO>` / `<PYTHON_HOME>` / `<USER_HOME>`），头部标注基线 SHA、
命令、环境与结论，可直接复核。

### 6.2.1 全量回归中的 2 条 warning（不影响结论）

全量执行同时报出 **2 条 warning**，均**不在 A4 范围内**，也未导致任何测试失败：

| # | 类型 | 出处 | 说明 |
| --- | --- | --- | --- |
| 1 | `StarletteDeprecationWarning` | `fastapi/testclient.py:1` | 第三方依赖：`starlette.testclient` 用 `httpx` 已弃用，建议换 `httpx2`。与 A4 无关，不改依赖。 |
| 2 | `PytestUnhandledThreadExceptionWarning` | `tests/test_alpha_corpus.py::test_corpus_dir_link_to_external_directory_is_rejected` | Windows 下子进程输出按 UTF-8 解码失败（`UnicodeDecodeError: byte 0xb4`，实为本地 GBK 编码）触发 `subprocess._readerthread` 线程异常。**该用例本身 PASSED**，属他人测试在 Windows 环境的既有现象。 |

> 两者都不构成 A4 的验收依据变化：A4 专项执行本身（`a4-batch-judgment-py31011.txt`）
> **无 warning**；全量 0 failed、4 xfailed 均为范围外已知项。

| 维度 | 数量 |
| --- | --- |
| A4 测试方法 | 72 |
| A4 passed | 68 |
| A4 xfailed | 4 |
| A4 pytest skip | 0 |
| A4 failed | 0 |
| 全量 passed | 829 |
| 全量 skipped | 3 |
| 全量 xfailed | 4 |
| **全量 failed** | **0** |

### 6.3 4 个 xfail 明细（范围外，按组长要求保留）

| 测试 | 缺陷 | 保留理由 |
| --- | --- | --- |
| `test_b8_fullwidth_lab_name_is_normalized` | D-A4-01 | 全角 NFKC 未修 |
| `test_b24a_cohort_2027_maps_to_batch_year_2026` | D-A4-07 | 届别换算未修 |
| `test_b25a_directory_statistics_sentence_is_fixed` | D-A4-08 | 统计句 N/K 未改 |
| `test_b25b_n_is_enumeration_count_not_display_count` | D-A4-08 | 同上 |

### 6.4 基线演进（历史保留，不作当前结论）

`081eac4` 36/1/12 → `718039d` 42/11 → `fd7abc2`（#65 合并）42/11
→ `ed22c78`（#73/#74）60/5 → `d3a0c61`（#75/#80/#81）67/4 → `2e4d532`（#86）68/4
→ **`394587d`（#84）68/4，全量 829 passed / 477 subtests**

> 旧基线结果不得直接充当最新结论；本轮全部在 `394587d` 上重跑。

## 7. 与 #59 同 PR 测试的关系

本报告全部结论来自 `tests/test_a4_batch_judgment.py`
（独立文件、自建 fixture；以 `AgentWorkflow.run()` 公开响应断言为主体，
另含 B5② 函数级与 B23 调用级只读检查），
**不计入** #59 的 `test_agent_workflow_qwen.py` 结果。旧口径测试（含 `439 passed`）
不构成本次 A4 通过依据。

组长裁决涉及的旧断言（由各自负责人更新，本 PR 不代改）：

| 旧断言 | 位置 | 新口径 |
| --- | --- | --- |
| 联系人追问「不继承年度」 | `test_agent_workflow.py:102` | 继承明确年度/批次（#1） |
| 多版本一律 `POLICY_VERSION_CONFLICT` | `test_agent_workflow_qwen.py` 同名用例 | 只比业务事实（#2） |
| 名录统计句「已核验 N 条」 | `test_agent_workflow_qwen.py:1170/1258` | 「共 N 条…本次展示 K 条」（#6） |
| S4-23 用 `procedure_reference` | `test_agent_workflow_qwen.py:1655/1697/1804` | `current_policy`（#5） |

---

## 8. 复现

```bash
python -m pytest tests/test_a4_batch_judgment.py -v
# 期望：68 passed, 4 xfailed
```

### 8.1 全量回归（**0 failed**）

```bash
python -X utf8 -m pytest tests/ -q
# → 829 passed, 3 skipped, 4 xfailed, 477 subtests（main@394587d）
```

全量**无 failed**。此前 `test_agent_workflow_qwen.py` 中两个 `human_approved` 断言
（第 2381、3115 行）已随 #80「对齐已签核候选资料的隔离断言」修复，本轮实测均通过。

A4 自身的 4 个 xfail 见 §6.3，均为范围外未修项，不是失败。

| 证据 | 路径 |
| --- | --- |
| 测试代码 | `tests/test_a4_batch_judgment.py` |
| 合成数据 | `docs/assignment-03/beta/a4-test-fixtures.md` |
| 执行日志 | `docs/assignment-03/beta/evidence/a4-batch-judgment-py31011.txt` |

## 9. 下一步

**已无待修 P1 缺陷。** 原 D-A4-02 / D-A4-05 / D-A4-06 / D-A4-12 / D-A4-13
均已在 #73 / #74 / #75（+#86）修复并经复验转 PASS，见 §5.1。

1. **剩余范围外缺陷（4 个 xfail，按组长要求保留）**：
   `D-A4-01`（B8 全角 NFKC）、`D-A4-07`（B24-a 届别换算）、
   `D-A4-08`（B25-a/b 统计句 N/K）。这三项不在本轮验收范围内，修复后我再逐项复验。
2. **P1 正式资料验收**：青禾 R3/R4 目前仍 `blocked`（#84 关闭技术复核标记但保持 blocked），
   待其入 `approved/` 且 `retrieval_status=enabled` 后，补 S4-01/02/07/08/13/18/22 的
   真实资料验收。S4-08 的合成回归已通过，不因 P1 而回退。
3. **P3 正式资料验收**：S4-17 需 R1 通知目录入库后重新验收，当前保持业务 BLOCKED。
4. **矩阵同步**：`a4-acceptance-matrix.md` 由林彦翔（#82）与实现侧维护，本 PR 不修改。
   待矩阵 §6 与本报告 §6 结论合并后，由矩阵负责人按本报告实测结果回填。
