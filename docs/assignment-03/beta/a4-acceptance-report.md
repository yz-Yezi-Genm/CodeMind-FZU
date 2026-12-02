# A4 学院资源导航 · 批次判断专项验收报告（v1.5 口径）

> 负责人：颜俊宇（测试与质量保障）　｜　日期：**2026-12-02**（#65 合并后复验）
> 基线：**main `fd7abc2`**（#65 已合并 —— 本测试套件即来自该 PR；另含 #72）
> 依据：**A4 矩阵 v1.5**（2026-11-29 组长九项裁决）
> 口径来源：A4 矩阵 v1.5（#67 `b187d3e`，由组长维护，本报告不修改口径）
> 关联：`business-rules.md` §2.6/§7.2-§7.4、`resource-navigation-design.md` v1.15
> 测试代码：`tests/test_a4_batch_judgment.py`　｜　合成数据：`a4-test-fixtures.md`
> 环境：Python 3.10.11 / Windows 11 / pytest 9.2.0

---

## 0. 执行摘要

| 项 | 数量 |
| --- | --- |
| 测试方法合计 | **53** |
| ✅ 通过（符合 v1.5 口径） | **42** |
| ⚠️ xfail（现实现不符合新口径，已登记缺陷） | **11** |
| 🔒 pytest skip（技术性跳过） | **0**（B22 已由 #68 解封） |
| ⚠️ **业务验收状态 BLOCKED** | **1**（S4-17：P3 前置未满足） |
| 自动化结果 | `42 passed, 11 xfailed` |

> **两种 BLOCKED 口径必须分开看**：
> - **pytest 层**：`0 skipped` —— 指没有用例被技术性跳过，53 个方法全部实际执行（通过或 xfail）。
> - **业务验收层**：**S4-17 仍为 BLOCKED** —— 它因 P3（R1 通知目录未入库）未满足而无法验收，
>   当前实现返回 `insufficient` 属**前置未达成**，不是产品缺陷、也不是通过。
>   没有 pytest skip **不等于**前置条件已解除；P3 满足前不得记为通过。

> **重要**：main 上此前的 `439 passed, 1 skipped` 是 **v1.4 旧口径**结果，不能计入 A4 通过。
> 本报告的 42 项通过均为**按 v1.5 新口径断言**后得到的。

**结论**（`main@fd7abc2` 复验）：53 个测试方法中 **42 通过 / 11 xfail / 0 pytest skip / 0 失败**；
**业务验收层另有 1 项 BLOCKED（S4-17，P3 前置未满足）**，不因无 pytest skip 视为解除。
11 个 xfail 归并为 **8 个缺陷编号**（B5①三例同属 D-A4-02，B25-a/b 同属 D-A4-08）。

**#66/#68 已修复 3 项**（原缺陷 → 现通过）：
- D-A4-04 → B18-a 现在正确继承上轮年度；
- D-A4-09 → S4-23b 现状返回 `answered`/`current_policy`；
- D-A4-10 → B22 五类（有效/未签核/不可追溯/含学年/原文冲突）全部通过，BLOCKED 解除。

**新增 1 项回归**：
- **D-A4-13（P1）** → S4-08「2026 年青禾计划报名截止了吗」在 `081eac4` 可答
  `answered/historical`，`718039d`（#66 引入 `_PUBLIC_LAB_UNSAFE` 含「报名|截止」）后
  退化为 `insufficient` + `REQUESTED_FACT_NOT_FOUND`。

A4 仍**不能宣布通过**，需实现侧修复 D-A4-02/05/06/13 等 P1 缺陷后复测。

> **「失败」与「BLOCKED」的记录口径**：矩阵 v1.5 §6.3 与「执行表回填口径（2026-11-29）」
> 已明确——**已实测且拿到确定行为但不符新口径的，记「失败 + 缺陷编号」；依赖未满足、
> 无法测试或实现尚未读取字段的，记 BLOCKED；两者都不算通过**，不得把失败改写成 BLOCKED
> 掩盖实现缺口。本报告严格按此执行。

---

## 1. 前置条件核实

| 编号 | 前置 | v1.5 记载 | 本次核实 |
| --- | --- | --- | --- |
| P2 | 放行无年度历史资料 | 实现已随 #59 合并；A4 独立验收未执行 | ✅ 实现确认（B1 单批次放行、B2 多批次追问实测通过） |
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
| **B5①(p)** | 仅**标点**差异 → 归并 | insufficient（`POLICY_VERSION_CONFLICT`） | ❌ **xfail**（D-A4-02） | `test_b5a1_...` |
| **B5①(t)** | 仅**错别字**差异 → 归并 | insufficient（`POLICY_VERSION_CONFLICT`） | ❌ **xfail**（D-A4-02） | `test_b5a2_...` |
| **B5①(l)** | 仅**排版**差异（名称内部空格）→ 归并 | insufficient（`POLICY_VERSION_CONFLICT`） | ❌ **xfail**（D-A4-02） | `test_b5a3_...` |
| **B5②** | **跨类别业务批次身份归一化**（不代表跨类别枚举） | R3/R4 → 相同 `PublicLabBatch(year=2026)` | ✅ 通过 | `test_b5b_...` |
| B6 | blocked 不参与 | answered，仅 2025；枚举层已过滤 review_only | ✅ 通过 | `test_b6_...` |
| B7 | 无方法 vs 返回空 可区分 | `PUBLIC_LAB_INDEX_UNAVAILABLE` vs `NO_ELIGIBLE_EVIDENCE` | ✅ 通过 | `test_b7_...` |
| B8 | 全角归一化命中 | insufficient（query 侧未 NFKC） | ❌ **xfail**（D-A4-01） | `test_b8_...` |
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
| **B19-①** | #2 | 仅标点/错别字差异 → 归并 | insufficient（`POLICY_VERSION_CONFLICT`） | ❌ **xfail**（D-A4-02，与 B5① 同源） |
| B19-② | #2 | 相关事实不同 → 版本冲突 | insufficient（`POLICY_VERSION_CONFLICT`） | ✅ 通过 |
| B19-③ | #2 | 仅 version_no 不同 → 归并 | answered，1 citation | ✅ 通过 |
| **B19-④** | #2 | 仅 `original_locator` 不同 → 不构成冲突 | insufficient（`POLICY_VERSION_CONFLICT`） | ❌ **xfail**（D-A4-12） |
| **B20-a** | #3 | 同批次联系人冲突 → insufficient，不合并不追问 | answered，合并「乙老师、甲老师」 | ❌ **xfail**（D-A4-05） |
| B20-b | #3 | 同一原文多共同联系人 → 不按冲突 | answered，含甲乙 | ✅ 通过 |
| **B21-a** | #4 | 两批都 current、未指定 → 先追问 | insufficient（`LAB_CONTACT_CONFLICT`，未追问） | ❌ **xfail**（D-A4-06） |
| **B22-a** | #7 | 双签核 + 来源可追溯 → 参与识别 | answered，答「2026年第2批」 | ✅ **通过** |
| **B22-b** | #7 | 字段级未签核 → 不参与 | answered，无「第2批」 | ✅ **通过** |
| **B22-c** | #7 | 来源不可追溯 → 不参与（fail-closed） | answered，无「第2批」 | ✅ **通过** |
| **B22-d** | #7 | 批次名含学年 → 不合格 | answered，无「第2批」 | ✅ **通过** |
| **B22-e** | #7 | 原文与元数据冲突 → 以原文为准 + warning | answered「2026年第1批」+ `BATCH_METADATA_CONFLICT` | ✅ **通过** |
| **B23** | #8 | R3/R4 并存时实际问句严格类别隔离（批次身份归一化由 B5② 覆盖） | 问名录只枚举 R4、问联系人只枚举 R3，无跨类别取证 | ✅ **通过** |
| **B24-a** | #9 | 2027届 → 批次年 2026 | answered，但写「以下为2027年历史名录」（未换算） | ❌ **xfail**（D-A4-07） |
| B24-b | #9 | 届别无法换算 → 按缺失：不生成虚构年度、不用不合格证据 | `insufficient`，citations=0，无「20xx年历史」 | ✅ 通过 |
| **B25-a** | #6 | 「共 24 条实验室记录，本次展示 20 条，完整表见来源」 | 「已核验 24 条…以下列出 20 条，完整资料见来源」 | ❌ **xfail**（D-A4-08） |
| **B25-b** | #6 | N=完整枚举数(5)、K=展示数(5)，不虚报 24、不把 K 当 N | 「已核验 5 条…」文案不符 | ❌ **xfail**（D-A4-08，同 B25-a） |
| **S4-23b** | #5 | 有 current R3 → `answered` / `current_policy` | answered / current_policy | ✅ **通过**（#66/#68 已修复 D-A4-09） |

> S4-23b 用**合成 current R3**（timeliness=current、deadline 未来）验证代码分支；
> 正式验收仍待 P1 当前通知入库。缺陷已可确认：current 通知被答成 `procedure_reference`。

---

## 4. S4 场景回归

| 编号 | 预期 | 实际 | 结论 |
| --- | --- | --- | --- |
| S4-03 / C1 | insufficient，不追问年度 | 同 | ✅ 通过 |
| S4-04 / 05 / 06 | needs_clarification | 同 | ✅ 通过 |
| S4-08 | answered/historical，说明 2026-10-31 已截止 | insufficient（`REQUESTED_FACT_NOT_FOUND`，`topic=None`） | ❌ **xfail**（D-A4-13 回归） |
| S4-08 阻塞态 | 资料未开放检索 → insufficient | insufficient / insufficient_data，citations=0 | ✅ 通过（P1 状态单独覆盖） |
| S4-10 | insufficient | 同 | ✅ 通过 |
| S4-17 | answered / procedure_reference | insufficient | ⚠️ BLOCKED（P3） |
| S4-19 | insufficient | 同 | ✅ 通过 |
| S4-20 | insufficient（`LIVE_LAB_QUOTA_UNVERIFIED`） | 同 | ✅ 通过 |
| S4-23 / C3 | 无当前通知 → insufficient | 同 | ✅ 通过 |
| S4-24 | insufficient，citations 空，不引用历史 | 同（**负向达标**） | ✅ 通过 |

---

## 5. 缺陷清单

| 编号 | 级别 | 对应裁决/用例 | 现象 | 根因定位 | 状态 |
| --- | --- | --- | --- | --- | --- |
| **D-A4-01** | P2 | B8 | 查询用全角「ＥＤＡ 实验室」→ 证据不足 | `PolicyScope.from_request` 未对 query 做 NFKC | 待修 |
| **D-A4-02** | **P1** | #2 → B5①(p/t/l)/B19① | 同 record 多版本仅**标点/错别字/排版**差异即报 `POLICY_VERSION_CONFLICT` | `coalesce_public_lab_versions` 按 `(content, original_locator)` 全文严格比较，未只比业务事实 | 待修 |
| **D-A4-03** | P3 | B5② 等 | 研究方向类回答 `answer` 含 `## R4·实验室序号N·` 标题 | `_answer_generated` 直拼 `chunk.content` | 待展示优化 |
| ~~D-A4-04~~ | P1 | #1 → B18-a | 上轮明确年度未被本轮继承 | `contextual_request` 曾只继承实验室名 | ✅ **已修复**（#66/#68，B18-a 通过） |
| **D-A4-05** | **P1** | #3 → B20-a | 同批次两份 R3 联系人不同被合并成「乙、甲」 | `_answer_lab_contacts` 合并多份证据，未做同批次冲突判定 | 待修 |
| **D-A4-06** | **P1** | #4 → B21-a | 同年度两批都 current 时直接 `LAB_CONTACT_CONFLICT`，未先追问 | 同批次冲突分支早于批次追问分支 | 待修 |
| **D-A4-07** | P2 | #9 → B24-a | `适用届别=2027届` 未换算，批次年输出 2027 | 无届别→学年换算 | 待修 |
| **D-A4-08** | P3 | #6 → B25-a / B25-b | 统计句为「已核验 N 条…以下列出 K 条，完整资料见来源」 | `_answer_public_lab_directory` 文案未按裁决固定 | 待修 |
| ~~D-A4-09~~ | P1 | #5 → S4-23b | current R3 被答成 `procedure_reference` | 曾命中流程类回答分支 | ✅ **已修复**（#66/#68，S4-23b 通过） |
| **D-A4-12** | **P1** | #2 → B19-④ | 仅 `original_locator` 不同即报 `POLICY_VERSION_CONFLICT`；且未保留两个来源各自定位 | 同 D-A4-02：signature 把 `(content, original_locator)` 一起严格比较 | 待修（验收要求 citations 同时保留两个真实定位） |
| **D-A4-13** | **P1** | S4-08 | 「2026 年青禾计划报名截止了吗」退化为 `insufficient`（`REQUESTED_FACT_NOT_FOUND`，`topic=None`） | #66 引入 `_PUBLIC_LAB_UNSAFE`（含「报名」「截止」），把该问句整体排除在实验室主题外；`081eac4` 上同一 fixture 可正常 `answered/historical` | **回归，待修** |
| ~~D-A4-10~~ | — | #7 → B22 | `temporal_notes["资料批次"]` 读取与三类校验未实现 | 由赵紫龙 #68 实现 | ✅ **已解封**（B22 五类全通过） |
| ~~D-A4-11~~ | 协作项 | #8 → B23 | 测试侧已补「R3/R4 并存时类别隔离」并通过；仅业务层归一化**单测**待吴诗莹补 | 不阻塞验收 | **转协作项** |

> **D-A4-02 的补充说明**：本轮实测发现 `ContractModel` 配置了
> `str_strip_whitespace=True`，**首尾空白差异在契约层已被归一化**——这本身符合裁决
> 「排版不冲突」的精神。因此该缺陷用**标点差异**（句号→感叹号）构造，能稳定复现冲突。

---

### 5.1 未解决缺陷跟踪（8 项，2026-12-02 基线）

> 每项修复后按「对应测试 → 断言是否满足 v1.5 预期 → 移除 xfail」三步复验；
> **未实际达标不得移除 xfail**，也不得为通过而放宽断言。

| 编号 | 对应测试 | 当前状态 | 复验要求（达标才可解除 xfail） |
| --- | --- | --- | --- |
| D-A4-01 | `test_b8_fullwidth_lab_name_is_normalized` | ❌ xfail | 全角「ＥＤＡ 实验室」经 NFKC 后能命中资料 |
| D-A4-02 | `test_b5a1/b5a2/b5a3`、B19① | ❌ xfail | 同 record 多版本仅标点/错别字/排版差异时归并，不报 `POLICY_VERSION_CONFLICT` |
| D-A4-05 | `test_b20a_...` | ❌ xfail | 同批次两份 R3 联系人不同 → `insufficient`，不合并、不追问批次 |
| D-A4-06 | `test_b21a_...` | ❌ xfail | 两批都 current 且联系人不同 → 先 `needs_clarification` 追问批次 |
| D-A4-07 | `test_b24a_...` | ❌ xfail | `适用届别=2027届` → 批次年归一化为 2026 |
| D-A4-08 | `test_b25a_...`、`test_b25b_...` | ❌ xfail | 固定句「共 N 条实验室记录，本次展示 K 条，完整表见来源」 |
| D-A4-12 | `test_b19d_...` | ❌ xfail | 仅 `original_locator` 不同不视为冲突；citations 保留两个来源定位 |
| D-A4-13 | `test_s4_08_past_closure_...` | ❌ xfail | 「2026 年青禾计划报名截止了吗」→ `answered`/`historical` + 2026-10-31 + citation |

**已修复（勿回退）**：~~D-A4-04~~（B18-a）、~~D-A4-09~~（S4-23b）、~~D-A4-10~~（B22 五类）。

**业务 BLOCKED（非缺陷）**：S4-17 —— P3（R1 通知目录未入库）未满足，继续标记 BLOCKED，不记通过。

### 5.2 矩阵 §7「未纳入九项裁决的差异」（U1—U5）与本报告的边界

矩阵 §7 列了 5 项**未获裁决**的差异，本报告**不据此推定任何结论**，处理边界如下：

| 编号 | 差异 | 本报告处理 |
| --- | --- | --- |
| U1 | S4-07 无年度、库内唯一历史 R3 批次是否放行 | 未纳入本轮（P1 BLOCKED），不作判断 |
| U2 | S4-22/C2 未提供专业时是否仍回答接收条件 | S4-22 属 P1 BLOCKED，未纳入 |
| U3 | B9 裸 `EDA` 是否作正式别名 | 本报告 B9 只测「EDA实验室 → EDA创新实验室」（现实现支持范围），**未测裸 EDA**，结论不受该项影响 |
| U4 | S4-17 是否纳入本轮 | 按 P3 未满足记 BLOCKED，不记通过也不记失败 |
| U5 | 截止日期事实源（元数据 vs 正文日期） | S4-24 的截止判断只依赖 `deadline_on` 元数据，不依赖正文日期解析，结论稳定 |

## 6. A4 §6 执行表（可直接粘贴回矩阵 v1.5）

> A4 矩阵 v1.5 已于 2026-11-30 合入 main（#67 `b187d3e`）。本 PR **不修改矩阵**，
> 下表供矩阵 §6 执行表**另行同步**使用。
>
> **日期口径**：首次 2026-11-29（`081eac4`）→ 复验 2026-12-01（`718039d`）→
> **本轮 2026-12-02（`fd7abc2`，#65 合并后）**。表格记录**最近一次执行**，结论未变。

| 用例 | 时间 | status | answer_mode | citations | 文本要点 | 结论 | 证据 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B1 | 2026-12-02 | answered | historical | 1 | 声明 2024 | 通过 | `test_b1_...` |
| B2 | 2026-12-02 | needs_clarification | null | 0 | 追问年度 | 通过 | `test_b2_...` |
| B3 | 2026-12-02 | needs_clarification | null | 0 | 追问年度 | 通过 | `test_b3_...` |
| B4 | 2026-12-02 | answered | historical | 2 | 两年度各一条 | 通过 | `test_b4_...` |
| B5①(p) | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | 标点差异被判版本冲突 | **失败**（D-A4-02） | `test_b5a1_...` |
| B5①(t) | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | 错别字差异被判版本冲突 | **失败**（D-A4-02） | `test_b5a2_...` |
| B5①(l) | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | 排版差异被判版本冲突 | **失败**（D-A4-02） | `test_b5a3_...` |
| B5② | 2026-12-02 | — | — | — | R3/R4 批次身份相同（`PublicLabBatch(2026)`） | 通过 | `test_b5b_...` |
| B6 | 2026-12-02 | answered | historical | 1 | 仅 2025，review_only 被过滤 | 通过 | `test_b6_...` |
| B7 | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | `PUBLIC_LAB_INDEX_UNAVAILABLE` vs `NO_ELIGIBLE_EVIDENCE` | 通过 | `test_b7_...` |
| B8 | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | 全角未归一化 | **失败**（D-A4-01） | `test_b8_...` |
| B9 | 2026-12-02 | answered | historical | 1 | 别名命中 | 通过 | `test_b9_...` |
| B10① / ② | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | 类别隔离 | 通过 | `test_b10a/b_...` |
| B11 | 2026-12-02 | needs_clarification | null | 0 | 追问第几批 | 通过 | `test_b11_...` |
| B12 | 2026-12-02 | answered | historical | 1 | 只答第二批 | 通过 | `test_b12_...` |
| B13 | 2026-12-02 | answered | historical | 1 | 多包多版本归并 | 通过 | `test_b13_...` |
| B14 | 2026-12-02 | answered | historical | 1 | 无「第 N 批」序号 | 通过 | `test_b14_...` |
| B15 | 2026-12-02 | needs_clarification | null | 0 | 追问第几批 | 通过 | `test_b15_...` |
| B16 | 2026-12-02 | answered | historical | 1 | 只用第二批（乙） | 通过 | `test_b16_...` |
| B17 | 2026-12-02 | answered | historical | 2 | 合并两批 | 通过 | `test_b17_...` |
| B18-a | 2026-12-02 | answered | historical | 1 | 继承 2025 年度与甲老师 | 通过（D-A4-04 已修复） | `test_b18a_...` |
| B18-b | 2026-12-02 | answered | historical | 1 | 继承第一批（甲） | 通过 | `test_b18b_...` |
| B18-c | 2026-12-02 | needs_clarification | null | 0 | 换主题不继承 | 通过 | `test_b18c_...` |
| B19-① | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | 标点差异被判冲突 | **失败**（D-A4-02） | `test_b5a_...` |
| B19-② | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | `POLICY_VERSION_CONFLICT` | 通过 | `test_b19b_...` |
| B19-③ | 2026-12-02 | answered | historical | 1 | 仅 version_no 不同→归并 | 通过 | `test_b19c_...` |
| B19-④ | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | 定位不同被判冲突 | **失败**（D-A4-12） | `test_b19d_...` |
| B20-a | 2026-12-02 | answered | historical | 2 | 合并「乙、甲」 | **失败**（D-A4-05） | `test_b20a_...` |
| B20-b | 2026-12-02 | answered | historical | 1 | 同源多联系人 | 通过 | `test_b20b_...` |
| B21-a | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | `LAB_CONTACT_CONFLICT` 未追问 | **失败**（D-A4-06） | `test_b21a_...` |
| B22-a | 2026-12-02 | answered | historical | 1 | 答「2026年第2批」 | 通过 | `test_b22a_...` |
| B22-b | 2026-12-02 | answered | historical | 1 | 未签核→无「第2批」 | 通过 | `test_b22b_...` |
| B22-c | 2026-12-02 | answered | historical | 1 | 不可追溯→无「第2批」 | 通过 | `test_b22c_...` |
| B22-d | 2026-12-02 | answered | historical | 1 | 含学年→无「第2批」 | 通过 | `test_b22d_...` |
| B22-e | 2026-12-02 | answered | historical | 1 | 以原文第1批 + `BATCH_METADATA_CONFLICT` | 通过 | `test_b22e_...` |
| B23 | 2026-12-02 | answered | historical | 1 | R3/R4 并存，问名录只枚举 R4、问联系人只枚举 R3 | 通过 | `test_b23_...` |
| B24-a | 2026-12-02 | answered | historical | 1 | 输出「2027年历史名录」未换算 | **失败**（D-A4-07） | `test_b24a_...` |
| B24-b | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | 未凭空产生批次年 | 通过 | `test_b24b_...` |
| B25-a | 2026-12-02 | answered | historical | 20 | 「已核验 24 条…」文案不符 | **失败**（D-A4-08） | `test_b25a_...` |
| B25-b | 2026-12-02 | answered | historical | 5 | 文案不符（应「共 5 条…本次展示 5 条」） | **失败**（D-A4-08） | `test_b25b_...` |
| S4-23b | 2026-12-02 | answered | current_policy | 1 | 符合 A4 | 通过（D-A4-09 已修复） | `test_s4_23b_...` |
| S4-03/C1 | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | 不追问年度 | 通过 | `test_s4_03_...` |
| S4-04/05/06 | 2026-12-02 | needs_clarification | null | 0 | 追问 | 通过 | `test_s4_04/05/06_...` |
| S4-08 | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | `REQUESTED_FACT_NOT_FOUND` | **失败**（D-A4-13 回归） | `test_s4_08_...` |
| S4-08 阻塞态 | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | 资料未开放检索（P1） | 通过（状态正确） | `test_s4_08_blocked_...` |
| S4-10 | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | 库中无资料 | 通过 | `test_s4_10_...` |
| S4-17 | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | P3 未满足 | **BLOCKED** | `test_s4_17_...` |
| S4-19 / 20 | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | 无当前联系人/名额 | 通过 | `test_s4_19/20_...` |
| S4-23/C3 | 2026-12-02 | insufficient_evidence | insufficient_data | 0 | 无当前通知 | 通过 | `test_s4_23_...` |
| S4-24 | 2026-12-02 | insufficient_evidence | insufficient_data | **0** | 不引用已截止历史通知 | 通过（负向达标） | `test_s4_24_...` |

---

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
# 期望：42 passed, 11 xfailed
```

### 8.1 全量回归与一个 **main 既有失败**（与 A4 无关）

```bash
python -m pytest tests/ -q
# 实测（main@fd7abc2）：1 failed, 794 passed, 3 skipped, 11 xfailed, 455 subtests
# A4 专项：42 passed, 11 xfailed
# 说明：#65 已合并，A4 套件（42 passed / 11 xfailed）已计入 main 基线；
#       本轮复验结果与合并前一致，未引入新回归
```

那 1 个 `failed` **不是本 PR 引入**，已在**干净 main `718039d`** 上单独复现：

| 项 | 内容 |
| --- | --- |
| 用例 | `test_agent_workflow_qwen.py::MergedRulesRetrieverIntegrationTests::test_beta_volunteer_scoring_respects_evidence_and_non_scoring_questions` |
| 断言 | `assertIs(candidate.metadata.temporal_notes["human_approved"], False)` |
| 实际 | `True` |
| 原因 | #63（`081eac4`）登记第 04 份推免方案签核，把 `pending-review/beta-2026-11-23/recommendation.json` 的 `human_approved` 改为 `true`，但该测试仍断言 `False` |
| 归属 | **#63 的数据变更未同步更新测试**，属该测试负责人范围；本 PR 未修改该文件 |

> 已按要求不擅自修改他人测试。仅在此如实记录，避免被误读为本 PR 的回归。

| 证据 | 路径 |
| --- | --- |
| 测试代码 | `tests/test_a4_batch_judgment.py` |
| 合成数据 | `docs/assignment-03/beta/a4-test-fixtures.md` |
| 执行日志 | `docs/assignment-03/beta/evidence/a4-batch-judgment-py31011.txt` |

## 9. 下一步

1. **P1 级缺陷**（D-A4-02、D-A4-05、D-A4-06、D-A4-12、**D-A4-13**）修复后，
   移除对应 `expectedFailure` 并复测。D-A4-13 是 #66 引入的**回归**，建议优先处理
   （`_PUBLIC_LAB_UNSAFE` 需放行「已截止」类历史状态问句）。
2. `D-A4-01`（全角归一化）、`D-A4-07`（届别换算）、`D-A4-08`（统计句文案）随后修复。
3. **P1 资料签核后**补 S4-01/02/07/13/18/22 真实资料验收；S4-08 正式资料验收同样待 P1，
   但 D-A4-13 的合成回归**已独立成立**，不因 P1 而豁免。
4. **矩阵执行表待另行同步**：main 中的 A4 矩阵 §6 目前仍保留 B18-a 失败、B22 BLOCKED、
   S4-23b 失败等**旧结果**（矩阵于 #67 合入时尚未包含 #68 复验结论），与本报告 §6 不一致。
   本 PR 不改矩阵；待实现侧修复 D-A4-13 等缺陷后，由矩阵负责人按本报告 §6 一并回填。
