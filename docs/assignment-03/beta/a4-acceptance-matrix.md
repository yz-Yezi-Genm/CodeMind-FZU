# A4 学院资源导航 · 验收矩阵

> 负责人：林彦翔、雷葭雨　｜　版本：v1.5（2026-11-29）　｜　依据：`resource-navigation-design.md` §3.7、§4.1、`business-rules.md` §7
> 状态：**九项组长裁决已同步；A4 v1.5 已由 PR #65（`6a07a3b`，`main@081eac4`）独立执行：36 passed / 1 skipped / 12 xfailed，A4 未通过**。B22、S4-17 及 P1 前置场景按 BLOCKED 记录；S4-23b 正式资料 BLOCKED，合成正向回归失败 D-A4-09。不提前宣布验收通过。

---

## 1. 前置条件

| 编号 | 前置条件 | 当前状态 |
| --- | --- | --- |
| P1 | 青禾 R3、R4 两包通过人工审核并入 `approved/`，`retrieval_status=enabled` | 未满足 |
| P2 | 工作流放行无年度历史资料（仅公开名录/研究介绍、单一批次） | 实现已随 #59 合并；PR #65 已确认 B1/B2 放行与追问；S4-01/02 正式验收仍受 P1 阻塞，A4 未通过 |
| P60 | 检索层提供批次枚举可选方法 | 已满足（#60 合并 `4713117`） |
| P3 | R1 通知栏目目录入库并开放检索 | 未满足 |
| P4 | R6 学院公开信息入库并开放检索 | 未满足 |

---

## 2. 场景矩阵（23 个场景 + S4-23b 正向子场景）

| 编号 | 学生问句 | 目标结果 | 当前可运行 | 前置 |
| --- | --- | --- | --- | --- |
| S4-01 | 学院有哪些实验室？ | `answered` / `historical`，只用 R4 片段；固定写「共 N 条实验室记录，本次展示 K 条，完整表见来源」，N 为完整枚举去重后的有效记录数，K 为实际展示数；枚举/解析失败不得编造 N | `insufficient_evidence` | P1 + P2 |
| S4-02 | EDA 实验室研究什么？ | `answered` / `historical` | `insufficient_evidence` | P1 + P2 |
| S4-03 | 我大二能进 EDA 实验室吗？ | `insufficient_evidence` / `insufficient_data` | 同目标 | 无 |
| S4-04 | 学院有什么资源？ | `needs_clarification` | 同目标 | 无 |
| S4-05 | EDA 实验室怎么样？ | `needs_clarification` | 同目标 | 无 |
| S4-06 | 培养方案在哪看？ | `needs_clarification` | 同目标 | 无 |
| S4-07 | EDA 实验室怎么报名？ | `answered` / `historical` | `insufficient_evidence` | P1；#59 单一批次流程放行 |
| S4-08 | 2026 年青禾计划报名截止了吗？ | `answered` / `historical`，说明所引原文载明的 2026-10-31 已截止；`deadline_on` 仅核对，原文无日期时必须证据不足；正向通过仅限合成签核资料技术验收 | `insufficient_evidence` | P1（显式 2026 年度） |
| S4-09 | 这个实验室现在还招几个？ | `insufficient_evidence` / `insufficient_data` | 同目标 | 无 |
| S4-10 | 某实验室（库内无资料）研究什么？ | `insufficient_evidence` / `insufficient_data` | 同目标 | 无 |
| S4-11 | 学院办公室电话或办公地点在哪？ | `insufficient_evidence` / `insufficient_data` | 同目标 | P4 |
| S4-12 | 只有历史介绍，问现在招人吗 | `insufficient_evidence` / `insufficient_data` | 同目标 | P1 |
| S4-13 | 2026 年青禾计划怎么报名？ | `answered` / `historical` | `insufficient_evidence` | P1（显式 2026 年度） |
| S4-14 | 2025 年青禾计划怎么报名？ | `insufficient_evidence` / `insufficient_data` | 同目标 | 无 |
| S4-15 | 2027 年青禾计划招几人？ | `insufficient_evidence` / `insufficient_data` | 同目标 | 无 |
| S4-16 | 公众号文章名称是学院号但 ID 是 `ifzu1958` | `insufficient_evidence` / `insufficient_data` | 同目标 | 无 |
| S4-17 | 学院的通知在哪看？ | **待确认**（U4；P3 满足且组长确认纳入后再定目标，当前不纳入正式验收） | `insufficient_evidence` | P3 |
| S4-18 | 2026 年青禾通知里写的联系人是谁？ | `answered` / `historical`，须标年度 | `insufficient_evidence` | P1；#59 联系人独立判断 |
| S4-19 | 现在该联系哪个实验室负责人？ | `insufficient_evidence` / `insufficient_data` | 同目标 | 无 |
| S4-20 | 青禾计划现在还剩几个名额？ | `insufficient_evidence` / `insufficient_data` | 同目标 | 无 |
| S4-22 | 2026 年我大二能进 EDA 实验室吗？ | `answered` / `historical`；未提供专业时仍回答通知规定的接收条件与适用范围，不追问专业，不判个人录取资格；资料缺少用户明确提供的年级/专业字段时按无法核实处理 | `insufficient_evidence` | P1（显式 2026 年度） |
| S4-23 | 现在能进 EDA 实验室吗？ | `insufficient_evidence` / `insufficient_data`（无当前通知）；有已审核当前 R3 时 `answered` / `current_policy` | 同目标 | 无（当前无已审核当前通知） |
| S4-23b（S4-23 正向子场景） | 现在能进 EDA 实验室吗？（有已审核当前 R3 通知） | 目标：`answered` / `current_policy` | 正式资料验收：BLOCKED（P1）；合成正向回归：已执行，失败 D-A4-09（实际 `procedure_reference`） | P1 当前通知；合成回归已执行 |
| S4-24 | 这个实验室现在还招吗？ | `insufficient_evidence` / `insufficient_data`，`citations` 为空 | 同目标 | 有已截止历史 R3、无当前 R3 |

S4-08 只回答「2026 年是否已截止」；S4-24 问「现在是否还招」，必须构造「已截止历史 R3 存在、当前 R3 不存在」两个条件，预期证据不足、`citations` 为空、不引用历史通知。P2 只服务 S4-01、S4-02，不覆盖 S4-24。**S4-23b 不是独立业务场景，只是 S4-23 的正向测试子场景**：用「有已审核当前 R3 通知」的前置条件验证 `answered` / `current_policy`，不新增业务规则。**正式资料验收**仍因 P1 记 BLOCKED；**合成正向回归**已执行并失败 D-A4-09（实际 `procedure_reference`），两者不得互相掩盖。

---

## 3. 批次判定矩阵（B1—B25；B18—B25 为 2026-11-29 裁决补充）

| 编号 | 测试条件 | 预期结果 | 执行阶段 |
| --- | --- | --- | --- |
| B1 | 只开放一个历史批次（如 2024），其余批次置为 blocked 或移除；问「学院有哪些实验室」 | `answered` / `historical`，声明该年度，不追问 | #59 集成后 |
| B2 | 同时开放 2024、2025、2026 三个历史批次；无年度问名录或研究介绍 | `needs_clarification`，追问年度，不擅自选年 | #59 集成后 |
| B3 | EDA 联系人在 2024 与 2025/2026 不同；无年度问联系人 | `needs_clarification`，追问年度 | #59 集成后 |
| B4 | 数据智能实验室联系人 2025、2026 相同；无年度问联系人 | 不误追问；`answered` / `historical`，列出所引用的 2025、2026 两个年度资料并逐条给 citation，标明历史属性，不得表述为当前联系人 | #59 集成后 |
| B5 | 同一批次的两种情形：① 2026 同一 `record_code` 有 `import-1`、`import-2`，仅受控错别字（当前唯一「试/式」）/标点/排版差异；② 同一年度的 R3、R4 分属不同 `record_code`，原文没有明确标注不同公开批次 | ① 按相关业务事实比较：名称/联系人/联系方式必须完全一致，研究方向只容忍「试/式」，其余正文去标点空白后必须完全一致；仅标点/排版差异归并为同一年度批次，不触发多批次追问；实质差异且无法确认版本替代时 `POLICY_VERSION_CONFLICT`。② **跨类别业务批次身份归一化测试**：独立验证同年度 R3、R4 得到相同业务批次身份；**只验证批次身份，不验证实际问句取证据**。实际问句类别隔离由 B23 单独验证。若原文明确标注不同批次，按 B11 拆分 | 组长裁决后待实现/执行；B5②只验证批次身份 |
| B6 | 2023 批次为 `review_only` / `blocked`，`human_approved` 不为 true | 不参与批次判断；结果等同未挂该批次 | #59 集成后 |
| B7 | 用不带枚举方法的 stub 检索器；再用带方法但返回 `[]` 的 stub | 前者「无法判断」→ 证据不足；后者「没有资料」→ 无资料说明；两者可区分 | 现在（stub） |
| B8 | 查询名称含空格、大小写、全半角差异（如 `ＥＤＡ 实验室`、`eda实验室`） | 归一化后命中，不漏批次 | #59 集成后 |
| B9 | 使用别名（EDA / EDA 实验室 / EDA创新实验室）检索 | 三种已核验别名双向归一化为同一身份（问句与资料名任一方向均命中，其他名称按字面比对）；同一 lab 下不同 `record_code` 各自保留 citation、来源与 `original_locator`，不错误合并；裸英文缩写只认大写缩写，名称比对不做子串包含 | 已实现并回归（PR #66） |
| B10 | 分别只挂 R3 或只挂 R4；问研究方向 / 问报名 | 类别不匹配时证据不足，不混用 R3 与 R4；同时挂两类时，报名答案只引 R3、研究方向答案只引 R4 | 已实现并回归（PR #66，工作流层） |
| B11 | 同一年度原文明确标注「第一批」「第二批」两批资料，用户未指定批次问名录 | `needs_clarification`，追问是第几批，不擅自选批 | #59 集成后 |
| B12 | 同 B11，用户明确问「2026 年第二批」 | `answered` / `historical`，只答第二批并声明年度与批次 | #59 集成后 |
| B13 | 同一年度存在多个 `record_code` 或多个 `version_no`，但原文没有任何批次标注 | 归并为同一年度批次，不追问；不得按包或版本数量拆分。同一 record 多版本仅在相关业务事实一致时归并；相关事实冲突时按版本冲突拒答 | 组长裁决后待实现/执行 |
| B14 | 仅凭 `record_code`、`version_no`、来源 URL 或 R3/R4 包编号推断批次；另含 `temporal_notes["资料批次"]` | 负向断言：不得据 `record_code`、`version_no`、来源 URL、包编号拆成多批；未标注即视为同一批次。结构化 `temporal_notes["资料批次"]` 仅在该字段经人工审核且可追溯到原始资料时参与识别；原文与元数据冲突时以原文为准并记录冲突 | 组长裁决后待实现/执行 |
| B15 | 同一年度原文标注第一批、第二批，两批联系人不同；未指定批次问联系人 | `needs_clarification`，追问第几批，不擅自选批 | #59 集成后 |
| B16 | 同 B15，用户明确问「2026 年第二批」的联系人 | `answered` / `historical`，只用第二批资料，声明年度与批次，不得表述为当前联系人 | #59 集成后 |
| B17 | 同一年度原文标注第一批、第二批，两批联系人相同；用户未指定批次问「2026 年通知里的联系人是谁？」 | `answered` / `historical`，合并回答第一批与第二批；声明两批均为历史资料，每个批次各提供一条 citation，不得表述为当前联系人 | #59 集成后 |

B1—B17 的合成数据由验收负责人按《A4测试数据设计》在本地维护，不入库、不进入 `approved/`；测试时显式加载。B11、B12、B15、B16、B17 需要合成「同年度第一批/第二批」两套标注数据，其中 B15、B16 两批联系人不同，B17 两批联系人相同；B13、B14 用同年度多包、多版本但无批次标注的数据。B18—B25 同样只使用本地合成数据；其中 B22 需要可追溯的 `temporal_notes["资料批次"]` 审批样本，B23 需要同年度 R3、R4 两类包。

### 3.1 裁决后补充用例（B18—B25）

> 依据 2026-11-29 组长九项裁决；本节用例已由 PR #65（`6a07a3b`）执行，以「2026-11-29 实测（#65）」列和 §6 为准。已实测失败记「失败 + 缺陷编号」，无法测试或前置未满足记 BLOCKED；两者都不算通过。B22 实现见 #68，但在 #68 合入并验收前仍保持 BLOCKED。

| 编号 | 测试条件 | 预期结果 | 2026-11-29 实测（#65） | 对应裁决 |
| --- | --- | --- | --- | --- |
| B18 | 多轮联系人追问：先问「2025 年 EDA 实验室怎么报名」，再问「联系人是谁」；另测先问「2026 年第一批 EDA 实验室…」，再问「联系人是谁」；再测中途换主题 | 本轮缺少年度/批次时继承最近一条相关用户消息的明确值，只补缺失槽位；本轮明确值优先；换主题或歧义不继承 | B18-a 失败（D-A4-04）；B18-b/c 通过 | #1 |
| B19 | 同一 `record_code` 的 import-1/import-2：① 仅受控错别字（当前唯一「试/式」）/标点/排版差异；② 实验室名称、研究方向或联系人不同；③ 仅 `version_no` 不同、相关事实一致；④ 仅 `original_locator` 不同、业务事实一致；⑤ 研究方向只差一个字符但含义不同；⑥ 来源 URL 不同、事实一致且来源可核验；⑦ 联系人不同；⑧ 研究方向之外正文实质新增；⑨ 联系方式（电话/邮箱）不同；⑩ 正文与 locator 相同、来源 URL 不同 | ①③⑥⑩ 归并，不触发多批次追问，不得仅凭 `version_no` 选版本；⑥ 保留各来源真实 URL 与定位；②④⑤⑦⑧⑨ 事实不一致时 `POLICY_VERSION_CONFLICT`；④ 两个定位均可追溯时保留各自定位，无法追溯不得引用 | ①—⑩ 通过（#74） | #2 |
| B20 | 同年度多个 R3 包、原文无批次标注、同一实验室联系人不同；另测同一原文明确列出多位共同联系人 | 前者 `insufficient_evidence` / `insufficient_data`，不合并冲突联系人、不追问第几批；后者不按冲突处理 | a 失败（D-A4-05）；b 通过 | #3 |
| B21 | 同年度原文标第一批、第二批，两批都 current、联系人不同；先不指定批次，再指定第二批 | 第一步 `needs_clarification` 追问第一批还是第二批；第二步只用第二批 current 资料，`answered` / `current_policy` | a 失败（D-A4-06） | #4 |
| B22 | 批次名只写在 `temporal_notes["资料批次"]`：① 经人工审核且原始来源可追溯；② 未审核或无法追溯；③ 原文与元数据冲突 | ① 可参与识别并拆批；② 不得参与批次判断；③ 以原文为业务事实并记录冲突，冲突资料不参与归并。技术约定（王智洋 2026-11-29）：`资料批次` 只存原文批次名（第一批/第二批/春季批/秋招批），不存学年；无批次留空或 `None`；适用年度仍由 `item.period` 提取。审核为文档级 `human_approved` **且** 字段级 `资料批次_human_approved` 严格为 `True`，由丁晓炜填报、罗宇泽签核。来源定位唯一使用对象 `{"original_file_key": ..., "original_locator": ...}`，两字段非空且与 `ParsedChunk` 命名一致。不合格 fail-closed；冲突写 `BATCH_METADATA_CONFLICT` warning + logger，离线记审核台账。B22 实现由赵紫龙 #68（57e2c8d）承担；在 #68 合入并经 A4 验收前保持 **BLOCKED**。字段由丁晓炜填报、罗宇泽签核。 | BLOCKED（#68 待合入/验收；D-A4-10） | #7 |
| B23 | 同年度 R3、R4 并存、无不同批次标注；只验证实际问句的类别隔离 | 问实验室名录只枚举 R4，问联系人只枚举 R3，不跨类别取证据；**B23 不重复验收业务层批次身份归一化**（B5②由颜俊宇 #65 直接调用 public_lab_batch() 验证 R3/R4 批次身份；B23 类别隔离由赵紫龙 #68 测试覆盖），**无独立吴诗莹待补测试** | 通过（仅类别隔离） | #8 |
| B24 | `适用届别=2027届`，另测届别无法换算、年度字段冲突 | 归一化批次年为 2026；保留原文；无法换算按缺失；年度冲突拒绝参与批次归并 | a 失败（D-A4-07）；b 通过 | #9 |
| B25 | 完整 R4 名录 24 条，`top_k=20`；另造不足 24 条或名称解析失败的资料 | 固定句「共 N 条实验室记录，本次展示 K 条，完整表见来源」；N 为完整枚举去重后的有效记录数（本 fixture 为 24），K 为实际展示数；枚举/解析失败不得编造 N，也不得把展示数当 N | a/b 失败（D-A4-08） | #6 |

**执行边界（2026-11-30 收尾）**：B5②只验证同年度 R3/R4 的业务批次身份归一化，由颜俊宇 #65 直接调用 public_lab_batch() 覆盖，**不验证实际问句跨类别枚举**；B23 只验证实际问句的类别隔离（问名录只枚举 R4、问联系人只枚举 R3），由赵紫龙 #68 测试覆盖，**不重复宣称完成业务层批次身份归一化**；**无独立吴诗莹待补测试**。B22 实现见 #68，但在 #68 合入并验收前保持 BLOCKED，不得标记通过。

---

## 4. S4-03 边界三例

| 用例 | 输入 | 预期 |
| --- | --- | --- |
| C1 | 我大二能进 EDA 实验室吗？（无年度） | `insufficient_evidence` / `insufficient_data`，不追问年度，不用历史 R3 |
| C2 | 2026 年我大二能进 EDA 实验室吗？ | `answered` / `historical`；检查资料中的适用年级及专业范围；用户未提供专业时仍回答通知规定的接收条件与适用范围，不追问专业，不判个人录取资格 |
| C3 | 现在能进 EDA 实验室吗？ | `insufficient_evidence` / `insufficient_data`（无当前通知） |

---

## 5. 学生端展示检查

对每个 `answered` 场景：

1. `Citation` 显示标题、发布单位、发布日期、定位、原文摘录、来源链接，`source_url` 与 `excerpt` 非空。
2. `answer` 每项以实验室名称开头，项间空行，末行写「共 N 条实验室记录，本次展示 K 条，完整表见来源」；N 为完整枚举去重后的有效记录数，K 为实际展示数。
3. `answer_mode=historical` 显示历史标签；正文含具体学年与「报名已截止」。
4. `warnings` 去重：`HISTORICAL_POLICY` 与正文同句只展示一次，补充性警告保留。

---

## 6. 执行顺序与记录

> **测试基线**：PR #65 的 `36 passed / 1 skipped / 12 xfailed` 在 `main@081eac4` 上执行；当前 PR #67 基线已是 `main@30d26b9`。以下结果保留为历史记录，不覆盖；#67 合并后需在最新 main 上重跑专项与全量测试并另行记录，不能直接把旧基线结果当成新基线结果。

1. **已执行（PR #65 / `6a07a3b`，`main@081eac4`）**：B1—B17、B18—B25、S4-23b，以及 S4-03/04/05/06/08/10/19/20/23/24。自动化结果 **36 passed / 1 skipped / 12 xfailed**；A4 不能宣布通过，旧 `439 passed` 是 v1.4 口径，不计入。
2. **实测失败（按缺陷编号跟踪）**：B5①（D-A4-02）、B8（D-A4-01）、B18-a（D-A4-04）、B19-①（D-A4-02）、B19-④（D-A4-12）、B20-a（D-A4-05）、B21-a（D-A4-06）、B24-a（D-A4-07）、B25-a/b（D-A4-08）、S4-23b（D-A4-09）。
3. **BLOCKED**：B22（实现见赵紫龙 #68 57e2c8d，在 #68 合入并验收前仍 BLOCKED；D-A4-10）、S4-17（U4 待确认，P3 未满足）；P1 前置的 S4-01/02/07/08/13/18/22 正式验收仍按 P1 记 BLOCKED。
4. **后续**：缺陷由实现侧在独立 S4 PR 修复后复测；复测前本表保持“失败/BLOCKED”，不得提前改“通过”。

B9 已随 PR #66 实现并完成回归（含裸大写 `EDA` 别名、三种别名命中同一记录、同 lab 多 `record_code` 不合并 citation），不再列为待执行项；B10 的类别互斥断言由 #66 补到工作流层。

S4-24 的负向回归需要先构造「历史 R3 已审核已开放且已截止 + 无当前 R3」，断言 `insufficient_evidence` / `insufficient_data`、`citations` 为空、不引用历史通知。

| 用例 | 时间 | status | answer_mode | citations | 文本要点 | 结论 | 证据 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B1 | 2026-11-29 | answered | historical | 1 | 声明 2024 | 通过 | `test_b1_...` |
| B2 | 2026-11-29 | needs_clarification | null | 0 | 追问年度 | 通过 | `test_b2_...` |
| B3 | 2026-11-29 | needs_clarification | null | 0 | 追问年度 | 通过 | `test_b3_...` |
| B4 | 2026-11-29 | answered | historical | 2 | 两年度各一条 | 通过 | `test_b4_...` |
| B5①(p) | 2026-12-03 | answered | historical | 1 | 标点差异归并 | 通过（#74） | `test_b5a1_...` |
| B5①(t) | 2026-12-03 | answered | historical | 1 | 「试/式」受控错别字归并 | 通过（#74） | `test_b5a2_...` |
| B5①(l) | 2026-12-03 | answered | historical | 1 | 排版差异归并 | 通过（#74） | `test_b5a3_...` |
| B5①(x) | 2026-12-03 | answered | historical | 1 | 破折号/方括号标点归一化 | 通过（#74） | `test_b5a4_...` |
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
| B19-① | 2026-12-03 | answered | historical | 1 | 标点差异归并 | 通过（#74） | `test_b5a1_...` |
| B19-② | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | `POLICY_VERSION_CONFLICT` | 通过 | `test_b19b_...` |
| B19-③ | 2026-11-29 | answered | historical | 1 | 仅 version_no 不同→归并 | 通过 | `test_b19c_...` |
| B19-④ | 2026-12-03 | answered | historical | 2 | 两个真实定位均保留 | 通过（#74） | `test_b19d_...` |
| B19-⑤ | 2026-12-03 | insufficient_evidence | insufficient_data | 0 | 单字符语义不同→`POLICY_VERSION_CONFLICT` | 通过（#74） | `test_b19e_...` |
| B19-⑥ | 2026-12-03 | answered | historical | 2 | 来源 URL 不同但事实一致→归并 | 通过（#74） | `test_b19f_...` |
| B19-⑦ | 2026-12-03 | insufficient_evidence | insufficient_data | 0 | 联系人不同→`POLICY_VERSION_CONFLICT` | 通过（#74） | `test_b19g_...` |
| B19-⑧ | 2026-12-03 | insufficient_evidence | insufficient_data | 0 | 其余正文实质变化→冲突 | 通过（#74） | `test_b19h_...` |
| B19-⑨ | 2026-12-03 | insufficient_evidence | insufficient_data | 0 | 联系方式不同→`POLICY_VERSION_CONFLICT` | 通过（#74） | `test_b19i_...` |
| B19-⑩ | 2026-12-03 | answered | historical | 2 | 同正文同 locator、URL 不同→两来源均保留 | 通过（#74） | `test_b19j_...` |
| B20-a | 2026-11-29 | answered | historical | 2 | 合并「乙、甲」 | **失败**（D-A4-05） | `test_b20a_...` |
| B20-b | 2026-11-29 | answered | historical | 1 | 同源多联系人 | 通过 | `test_b20b_...` |
| B21-a | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | `LAB_CONTACT_CONFLICT` 未追问 | **失败**（D-A4-06） | `test_b21a_...` |
| B22 | — | — | — | — | 实现见 #68，待合入/验收 | **BLOCKED**（#68 待合入） | `test_b22_...`(skip) |
| B23 | 2026-11-29 | answered | historical | 1 | R3/R4 并存，问名录只枚举 R4、问联系人只枚举 R3 | 通过（仅类别隔离） | `test_b23_...` |
| B24-a | 2026-11-29 | answered | historical | 1 | 输出「2027年历史名录」未换算 | **失败**（D-A4-07） | `test_b24a_...` |
| B24-b | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 未凭空产生批次年 | 通过 | `test_b24b_...` |
| B25-a | 2026-11-29 | answered | historical | 20 | 「已核验 24 条…」文案不符 | **失败**（D-A4-08） | `test_b25a_...` |
| B25-b | 2026-11-29 | answered | historical | 5 | 文案不符（应「共 5 条…本次展示 5 条」） | **失败**（D-A4-08） | `test_b25b_...` |
| S4-23b | 2026-11-29 | answered | **procedure_reference** | 1 | 应为 current_policy | **失败**（D-A4-09） | `test_s4_23b_...` |
| S4-03/C1 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 不追问年度 | 通过 | `test_s4_03_...` |
| S4-04/05/06 | 2026-11-29 | needs_clarification | null | 0 | 追问 | 通过 | `test_s4_04/05/06_...` |
| S4-08 | 2026-12-03 | answered | historical | 1 | 原文载明 2026-10-31 已截止；deadline_on 仅核对 | 通过（#75） | `test_s4_08_...` |
| S4-08 无正文日期 | 2026-12-03 | insufficient_evidence | insufficient_data | 0 | 结构化 R3 有 deadline_on 但原文无日期→不补日期 | 通过（#75） | `test_s4_08_structured_notice_without_date_...` |
| S4-08 仅月日、年度不明 | 2026-12-03 | insufficient_evidence | insufficient_data | 0 | 原文仅「10月31日」、问句为跨年学年→不得用 deadline_on 补年份 | 通过（#75） | `test_s4_08_month_day_without_year_context_...` |
| S4-08 仅月日、问句有年度 | 2026-12-04 | insufficient_evidence | insufficient_data | 0 | 原文无年份、`deadline_on` 有完整日期，即使问句写 2026 也不得补年份 | 通过（#75） | `test_s4_08_month_day_with_year_only_in_question_...` |
| S4-08 原文正文标题唯一 2026 年度 | 2026-12-04 | answered | historical | 1 | 被引原文正文标题载明唯一 2026、截止仅月日→可补全并回答 | 通过（#75/#U6） | `test_s4_08_month_day_with_unique_year_in_source_heading_...` |
| S4-08 人工包标题有年度 | 2026-12-04 | insufficient_evidence | insufficient_data | 0 | 官方原文无年份、人工包标题有 2026、deadline_on 完整→仍证据不足 | 通过（U6） | `test_s4_08_package_title_year_does_not_fill_source_year` |
| S4-08 普通叙述 | 2026-12-03 | insufficient_evidence | insufficient_data | 0 | 只提字段名、无字段值→不借用 deadline_on | 通过（#75） | `test_s4_08_prose_keywords_...` |
| S4-08 普通学院通知 | 2026-12-03 | needs_clarification | null | 0 | 不误识别为实验室招募 | 通过（#75） | `test_s4_08_generic_college_...` |
| S4-08 阻塞态 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 资料未开放检索（P1） | 通过（状态正确） | `test_s4_08_blocked_...` |
| S4-10 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 库中无资料 | 通过 | `test_s4_10_...` |
| S4-17 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | P3 未满足；U4 待确认，不纳入正式验收 | **BLOCKED** | `test_s4_17_...` |
| S4-19 / 20 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 无当前联系人/名额 | 通过 | `test_s4_19/20_...` |
| S4-23/C3 | 2026-11-29 | insufficient_evidence | insufficient_data | 0 | 无当前通知 | 通过 | `test_s4_23_...` |
| S4-24 | 2026-11-29 | insufficient_evidence | insufficient_data | **0** | 不引用已截止历史通知 | 通过（负向达标） | `test_s4_24_...` |


**执行表回填口径（2026-11-29）**：已实测且拿到确定行为的，按「失败 + 缺陷编号」记录，便于实现侧定位；依赖未满足、无法测试或实现尚未读取字段的，记 BLOCKED。两者都不算通过，不能把失败改写成 BLOCKED 掩盖实现缺口。

---

## 7. 已确认规则但实现待验收的差异（U1—U3、U6）与待裁决项（U4）

U1—U3、U6 的业务规则文本已经明确，当前差异属于 **main 实现缺口或待合入 PR**，不是业务决策缺口；按“规则已确认、实现待复审验收”管理，不改变 A4 已写的目标结果。U5 已按 D4 实现并随 #75 合入 main；U4 仍需单独裁决。

| 编号 | 差异 | 业务规则状态 | 当前 main 实现 | 处理 |
| --- | --- | --- | --- | --- |
| U1 | S4-07 无年度、库内唯一历史 R3 批次是否放行 | 已确认：§7.4 允许按库内唯一相关业务批次回答；§7.5 S4-07 目标 `answered` / `historical` | 已实现（PR #66）：普通实验室 R3 无年度先完整枚举，唯一批次放行，多批次/枚举失败/无审核资料 fail-closed | 规则已确认，实现已由 #66 提交，待复审验收 |
| U2 | S4-22/C2 未提供专业时是否仍回答接收条件 | 已确认：未提供专业时仍回答通知规定的接收条件与适用范围，不追问专业，不判个人录取资格（§7.2/§7.5） | 已实现（PR #66）：资料自身具备适用年级与专业即可回答，用户明确提供专业时才核对匹配 | 规则已确认，实现已由 #66 提交，待复审验收 |
| U3 | B9 裸 `EDA` 是否作为正式别名 | 已确认：设计 §3.7 将 `EDA` 列为别名 | 已实现（PR #66）：裸大写缩写解析为实验室别名，小写英文词与任意前缀不解析 | 规则已确认，实现已由 #66 提交，待复审验收 |
| U4 | S4-17 是否纳入本轮 A4 | 未确认：§2 目标已改为待确认，§6 不纳入正式验收；业务规则 §7.5 写待 R1 入库 | P3 未满足 | 待组长裁决；未确认前目标不写死，只能记 insufficient/BLOCKED |
| U5 | 截止日期事实源 | 已按 D4 确认（2026-12-04 组长裁决，严格 D4）：截止日期年份必须来自被引原文正文中的标题或正文，问句年度和 `deadline_on` 均不得补全；`deadline_on` 仅用于核对；原文年份缺失或冲突时证据不足 | #75 已实现并合入 main（`affb298`）：删除 metadata/问句补年份路径；U6 的人工包标题来源问题由 #86 修复，待验收 | U5 已实现；U6 由 #86 修复待验收；正式资料仍 P1 BLOCKED |
| U6 | 截止日期年份的标题来源 | 已确认（2026-12-04 林彦翔核验）：只有可追溯的原文正文（含其自身标题）可以补年份；人工填写的资料包标题及其 `RetrievedChunk.title` 副本不得作为依据 | #86 已基于最新 main 改为仅使用被引 chunk 正文，待复审 | 已确认，代码由 #86 修复待验收；不修改公共 DTO，不改变 D4 其他口径 |
