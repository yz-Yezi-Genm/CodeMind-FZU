# A4 学院资源导航 · 批次判断专项验收报告（v1.5 口径）

> 负责人：颜俊宇（测试与质量保障）　｜　日期：2026-11-29（v1.5 裁决版）
> 基线：main `081eac4`（#58/#59/#60/#63 已合并）
> 依据：**A4 矩阵 v1.5**（2026-11-29 组长九项裁决）
> 口径来源：PR #67 / **`d3bc95d`**（3 文件 +127/−46，patch 66,545 B / SHA-256 `330B44FE…8DFC4D54`）
> 关联：`business-rules.md` §2.6/§7.2-§7.4、`resource-navigation-design.md` v1.15
> 测试代码：`tests/test_a4_batch_judgment.py`　｜　合成数据：`a4-test-fixtures.md`
> 环境：Python 3.10.11 / Windows 11 / pytest 9.2.0

---

## 0. 执行摘要

| 项 | 数量 |
| --- | --- |
| 测试方法合计 | **49** |
| ✅ 通过（符合 v1.5 口径） | **36** |
| ⚠️ xfail（现实现不符合新口径，已登记缺陷） | **12** |
| 🔒 skip（BLOCKED，实现/前置未满足） | **1**（B22） |
| 自动化结果 | `36 passed, 1 skipped, 12 xfailed` |

> **重要**：main 上此前的 `439 passed, 1 skipped` 是 **v1.4 旧口径**结果，不能计入 A4 通过。
> 本报告的 36 项通过均为**按 v1.5 新口径断言**后得到的。

**结论**：B1—B17 主体仍成立（15/17 编号通过，B5①、B8 不符）；裁决新增的 B18—B25 中，
**7 个测试方法不符新口径、6 个通过、2 个 BLOCKED**；S4-23b 不符。合计 10 个 xfail 归并为
**9 个缺陷编号**（B25-a/B25-b 同属 D-A4-08）。A4 目前**不能宣布通过**，需实现侧按裁决修复后复测。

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
| **B18-a** | #1 | 上轮「2025…」→ 本轮「联系人是谁」继承 2025 | needs_clarification（只继承实验室名，年度未继承） | ❌ **xfail**（D-A4-04） |
| B18-b | #1 | 上轮「2026 第一批…」→ 继承第一批 | answered / historical，甲老师 | ✅ 通过 |
| B18-c | #1 | 换主题不继承 | 未 answered（追问） | ✅ 通过 |
| **B19-①** | #2 | 仅标点/错别字差异 → 归并 | insufficient（`POLICY_VERSION_CONFLICT`） | ❌ **xfail**（D-A4-02，与 B5① 同源） |
| B19-② | #2 | 相关事实不同 → 版本冲突 | insufficient（`POLICY_VERSION_CONFLICT`） | ✅ 通过 |
| B19-③ | #2 | 仅 version_no 不同 → 归并 | answered，1 citation | ✅ 通过 |
| **B19-④** | #2 | 仅 `original_locator` 不同 → 不构成冲突 | insufficient（`POLICY_VERSION_CONFLICT`） | ❌ **xfail**（D-A4-12） |
| **B20-a** | #3 | 同批次联系人冲突 → insufficient，不合并不追问 | answered，合并「乙老师、甲老师」 | ❌ **xfail**（D-A4-05） |
| B20-b | #3 | 同一原文多共同联系人 → 不按冲突 | answered，含甲乙 | ✅ 通过 |
| **B21-a** | #4 | 两批都 current、未指定 → 先追问 | insufficient（`LAB_CONTACT_CONFLICT`，未追问） | ❌ **xfail**（D-A4-06） |
| **B22** | #7 | 批次字段 有效/不合格/冲突 三类（批次名不留学年、字段级双签核、`{original_file_key, original_locator}` 定位） | — | 🔒 **BLOCKED**（D-A4-10，待吴诗莹实现） |
| **B23** | #8 | R3/R4 并存时实际问句严格类别隔离（批次身份归一化由 B5② 覆盖） | 问名录只枚举 R4、问联系人只枚举 R3，无跨类别取证 | ✅ **通过** |
| **B24-a** | #9 | 2027届 → 批次年 2026 | answered，但写「以下为2027年历史名录」（未换算） | ❌ **xfail**（D-A4-07） |
| B24-b | #9 | 届别无法换算 → 按缺失：不生成虚构年度、不用不合格证据 | `insufficient`，citations=0，无「20xx年历史」 | ✅ 通过 |
| **B25-a** | #6 | 「共 24 条实验室记录，本次展示 20 条，完整表见来源」 | 「已核验 24 条…以下列出 20 条，完整资料见来源」 | ❌ **xfail**（D-A4-08） |
| **B25-b** | #6 | N=完整枚举数(5)、K=展示数(5)，不虚报 24、不把 K 当 N | 「已核验 5 条…」文案不符 | ❌ **xfail**（D-A4-08，同 B25-a） |
| **S4-23b** | #5 | 有 current R3 → `answered` / `current_policy` | answered / **`procedure_reference`** | ❌ **xfail**（D-A4-09） |

> S4-23b 用**合成 current R3**（timeliness=current、deadline 未来）验证代码分支；
> 正式验收仍待 P1 当前通知入库。缺陷已可确认：current 通知被答成 `procedure_reference`。

---

## 4. S4 场景回归

| 编号 | 预期 | 实际 | 结论 |
| --- | --- | --- | --- |
| S4-03 / C1 | insufficient，不追问年度 | 同 | ✅ 通过 |
| S4-04 / 05 / 06 | needs_clarification | 同 | ✅ 通过 |
| S4-08 | answered/historical，说明 2026-10-31 已截止 | answered / historical，1 citation，含「2026年10月31日」 | ✅ **通过**（合成资料已签核） |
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
| **D-A4-04** | **P1** | #1 → B18-a | 上轮明确年度未被本轮继承 | `contextual_request` 注释「read time markers only from this contact turn」，只继承实验室名 | 待修 |
| **D-A4-05** | **P1** | #3 → B20-a | 同批次两份 R3 联系人不同被合并成「乙、甲」 | `_answer_lab_contacts` 合并多份证据，未做同批次冲突判定 | 待修 |
| **D-A4-06** | **P1** | #4 → B21-a | 同年度两批都 current 时直接 `LAB_CONTACT_CONFLICT`，未先追问 | 同批次冲突分支早于批次追问分支 | 待修 |
| **D-A4-07** | P2 | #9 → B24-a | `适用届别=2027届` 未换算，批次年输出 2027 | 无届别→学年换算 | 待修 |
| **D-A4-08** | P3 | #6 → B25-a / B25-b | 统计句为「已核验 N 条…以下列出 K 条，完整资料见来源」 | `_answer_public_lab_directory` 文案未按裁决固定 | 待修 |
| **D-A4-09** | **P1** | #5 → S4-23b | current R3 被答成 `procedure_reference` | 命中流程类回答分支，未走 current gate | 待修 |
| **D-A4-12** | **P1** | #2 → B19-④ | 仅 `original_locator` 不同即报 `POLICY_VERSION_CONFLICT`；且未保留两个来源各自定位 | 同 D-A4-02：signature 把 `(content, original_locator)` 一起严格比较 | 待修（验收要求 citations 同时保留两个真实定位） |
| **D-A4-10** | — | #7 → B22 | `temporal_notes["资料批次"]` 读取与三类校验未实现 | 待吴诗莹实现 | **BLOCKED** |
| ~~D-A4-11~~ | 协作项 | #8 → B23 | 测试侧已补「R3/R4 并存时类别隔离」并通过；仅业务层归一化**单测**待吴诗莹补 | 不阻塞验收 | **转协作项** |

> **D-A4-02 的补充说明**：本轮实测发现 `ContractModel` 配置了
> `str_strip_whitespace=True`，**首尾空白差异在契约层已被归一化**——这本身符合裁决
> 「排版不冲突」的精神。因此该缺陷用**标点差异**（句号→感叹号）构造，能稳定复现冲突。

---

### 5.1 矩阵 §7「未纳入九项裁决的差异」（U1—U5）与本报告的边界

矩阵 §7 列了 5 项**未获裁决**的差异，本报告**不据此推定任何结论**，处理边界如下：

| 编号 | 差异 | 本报告处理 |
| --- | --- | --- |
| U1 | S4-07 无年度、库内唯一历史 R3 批次是否放行 | 未纳入本轮（P1 BLOCKED），不作判断 |
| U2 | S4-22/C2 未提供专业时是否仍回答接收条件 | S4-22 属 P1 BLOCKED，未纳入 |
| U3 | B9 裸 `EDA` 是否作正式别名 | 本报告 B9 只测「EDA实验室 → EDA创新实验室」（现实现支持范围），**未测裸 EDA**，结论不受该项影响 |
| U4 | S4-17 是否纳入本轮 | 按 P3 未满足记 BLOCKED，不记通过也不记失败 |
| U5 | 截止日期事实源（元数据 vs 正文日期） | S4-24 的截止判断只依赖 `deadline_on` 元数据，不依赖正文日期解析，结论稳定 |

## 6. A4 §6 执行表（可直接粘贴回矩阵 v1.5）

> 本分支不占改 `a4-acceptance-matrix.md`（避免与组长 v1.5 文档分支冲突）。
> 待 v1.5 入库后，将下表并入其 §6 执行表即可。时间统一 `2026-11-29`。

| 用例 | 时间 | status | answer_mode | citations | 文本要点 | 结论 | 证据 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B1 | 2026-11-29 | answered | historical | 1 | 声明 2024 | 通过 | `test_b1_...` |
| B2 | 2026-11-29 | needs_clarification | null | 0 | 追问年度 | 通过 | `test_b2_...` |
| B3 | 2026-11-29 | needs_clarification | null | 0 | 追问年度 | 通过 | `test_b3_...` |
| B4 | 2026-11-29 | answered | historical | 2 | 两年度各一条 | 通过 | `test_b4_...` |
| B5①(p) | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 标点差异被判版本冲突 | **失败**（D-A4-02） | `test_b5a1_...` |
| B5①(t) | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 错别字差异被判版本冲突 | **失败**（D-A4-02） | `test_b5a2_...` |
| B5①(l) | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 排版差异被判版本冲突 | **失败**（D-A4-02） | `test_b5a3_...` |
| B5② | 2026-11-29 | — | — | — | R3/R4 批次身份相同（`PublicLabBatch(2026)`） | 通过 | `test_b5b_...` |
| B6 | 2026-11-29 | answered | historical | 1 | 仅 2025，review_only 被过滤 | 通过 | `test_b6_...` |
| B7 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | `PUBLIC_LAB_INDEX_UNAVAILABLE` vs `NO_ELIGIBLE_EVIDENCE` | 通过 | `test_b7_...` |
| B8 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 全角未归一化 | **失败**（D-A4-01） | `test_b8_...` |
| B9 | 2026-11-29 | answered | historical | 1 | 别名命中 | 通过 | `test_b9_...` |
| B10① / ② | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 类别隔离 | 通过 | `test_b10a/b_...` |
| B11 | 2026-11-29 | needs_clarification | null | 0 | 追问第几批 | 通过 | `test_b11_...` |
| B12 | 2026-11-29 | answered | historical | 1 | 只答第二批 | 通过 | `test_b12_...` |
| B13 | 2026-11-29 | answered | historical | 1 | 多包多版本归并 | 通过 | `test_b13_...` |
| B14 | 2026-11-29 | answered | historical | 1 | 无「第 N 批」序号 | 通过 | `test_b14_...` |
| B15 | 2026-11-29 | needs_clarification | null | 0 | 追问第几批 | 通过 | `test_b15_...` |
| B16 | 2026-11-29 | answered | historical | 1 | 只用第二批（乙） | 通过 | `test_b16_...` |
| B17 | 2026-11-29 | answered | historical | 2 | 合并两批 | 通过 | `test_b17_...` |
| B18-a | 2026-11-29 | needs_clarification | null | 0 | 年度未继承 | **失败**（D-A4-04） | `test_b18a_...` |
| B18-b | 2026-11-29 | answered | historical | 1 | 继承第一批（甲） | 通过 | `test_b18b_...` |
| B18-c | 2026-11-29 | needs_clarification | null | 0 | 换主题不继承 | 通过 | `test_b18c_...` |
| B19-① | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 标点差异被判冲突 | **失败**（D-A4-02） | `test_b5a_...` |
| B19-② | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | `POLICY_VERSION_CONFLICT` | 通过 | `test_b19b_...` |
| B19-③ | 2026-11-29 | answered | historical | 1 | 仅 version_no 不同→归并 | 通过 | `test_b19c_...` |
| B19-④ | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 定位不同被判冲突 | **失败**（D-A4-12） | `test_b19d_...` |
| B20-a | 2026-11-29 | answered | historical | 2 | 合并「乙、甲」 | **失败**（D-A4-05） | `test_b20a_...` |
| B20-b | 2026-11-29 | answered | historical | 1 | 同源多联系人 | 通过 | `test_b20b_...` |
| B21-a | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | `LAB_CONTACT_CONFLICT` 未追问 | **失败**（D-A4-06） | `test_b21a_...` |
| B22 | — | — | — | — | 未实现 | **BLOCKED**（D-A4-10） | `test_b22_...`(skip) |
| B23 | 2026-11-29 | answered | historical | 1 | R3/R4 并存，问名录只枚举 R4、问联系人只枚举 R3 | 通过 | `test_b23_...` |
| B24-a | 2026-11-29 | answered | historical | 1 | 输出「2027年历史名录」未换算 | **失败**（D-A4-07） | `test_b24a_...` |
| B24-b | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 未凭空产生批次年 | 通过 | `test_b24b_...` |
| B25-a | 2026-11-29 | answered | historical | 20 | 「已核验 24 条…」文案不符 | **失败**（D-A4-08） | `test_b25a_...` |
| B25-b | 2026-11-29 | answered | historical | 5 | 文案不符（应「共 5 条…本次展示 5 条」） | **失败**（D-A4-08） | `test_b25b_...` |
| S4-23b | 2026-11-29 | answered | **procedure_reference** | 1 | 应为 current_policy | **失败**（D-A4-09） | `test_s4_23b_...` |
| S4-03/C1 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 不追问年度 | 通过 | `test_s4_03_...` |
| S4-04/05/06 | 2026-11-29 | needs_clarification | null | 0 | 追问 | 通过 | `test_s4_04/05/06_...` |
| S4-08 | 2026-11-29 | answered | historical | 1 | 声明 2026-10-31 已截止（合成资料已签核） | 通过 | `test_s4_08_...` |
| S4-08 阻塞态 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 资料未开放检索（P1） | 通过（状态正确） | `test_s4_08_blocked_...` |
| S4-10 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 库中无资料 | 通过 | `test_s4_10_...` |
| S4-17 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | P3 未满足 | **BLOCKED** | `test_s4_17_...` |
| S4-19 / 20 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 无当前联系人/名额 | 通过 | `test_s4_19/20_...` |
| S4-23/C3 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 无当前通知 | 通过 | `test_s4_23_...` |
| S4-24 | 2026-11-29 | insufficient_evidence | insufficient_data | **0** | 不引用已截止历史通知 | 通过（负向达标） | `test_s4_24_...` |

---

## 7. 与 #59 同 PR 测试的关系

本报告全部结论来自 `tests/test_a4_batch_judgment.py`（独立文件、自建 fixture、只断言公开接口），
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
# 期望：36 passed, 1 skipped, 12 xfailed
```

### 8.1 全量回归与一个**与本 PR 无关的 main 既有失败**

```bash
python -m pytest tests/ -q
# 实测：1 failed, 751 passed, 4 skipped, 12 xfailed, 332 subtests
# A4 专项：36 passed, 1 skipped, 12 xfailed
```

那 1 个 `failed` **不是本 PR 引入**，已在**干净 main `081eac4`** 上单独复现：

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

1. **P1 级缺陷**（D-A4-02/04/05/06/09）修复后，移除对应 `expectedFailure` 并复测。
2. **B22** 待吴诗莹实现 `temporal_notes["资料批次"]` 读取校验与三类测试后解封；
   **B23** 测试侧已通过，仅业务层归一化单测由吴诗莹补（协作项，不阻塞）。
3. D-A4-07（届别换算）、D-A4-08（统计句文案）可随后修复。
4. P1 资料签核后补 S4-01/02/07/08/13/18/22 真实资料验收与 S4-23b 正式验收。
5. A4 矩阵 v1.5 正式入库后，将本报告结论回填 §6 执行表。
