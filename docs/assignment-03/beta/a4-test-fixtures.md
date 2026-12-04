# A4 合成测试数据设计说明

> 负责人：颜俊宇　｜　版本：v1（2026-11-29）　｜　对应：`tests/test_a4_batch_judgment.py`
> 约束：**本地合成数据，不入库、不写入 `approved/`**，仅在测试内存索引中显式加载。

---

## 1. 设计原则

1. **不冒充真实政策**：所有标题、单位、URL 均带「合成测试」「example.invalid」标记。
2. **对齐当前解析器**：按 `agent_policy_context.py` / `agent_public_lab_history.py` 实际识别的
   格式生成，避免「骨架与解析器对不上」（林彦翔第 6 条）。采用**方案 A**：按当前解析器格式生成。
3. **可复现**：不依赖磁盘既有语料，每个用例在 `TemporaryDirectory` 内独立构建。
4. **最小充分**：只构造触发判定所需字段，不引入无关噪声。

## 2. 解析器实际识别的格式（关键）

| 用途 | 解析入口 | 识别格式 |
| --- | --- | --- |
| R4 名录行 | `_ROSTER_SEQUENCE` / `_LAB_NAME_FIELD` | `## R4·实验室序号N·名称` 或 `实验室名称（Bx）：\n名称` |
| 名录判定 | `has_lab_directory` | 标题含「名录/名单/目录/一览/列表」，或有序号行 > 1 |
| 批次标注 | `_PUBLIC_BATCH` / `_BATCH_FIELD` | `资料批次：第二批`、标题/首行含 `第一批`、`第2批`、`「秋招批」` |
| 联系人 | `_CONTACT_SECTION` / `_INLINE_CONTACT` | `联系人（E3）：\n甲老师` |
| 分类 | `category_name` | R4=`研究方向与公开介绍`，R3=`实验室与科研团队` |
| 方向码 | `business_direction_codes` | 必须含 `COLLEGE_RESOURCES` |

> **重要（#68 后更新）**：
> - **原文批次**写在 `title` 或 `chunk.content`（如 `资料批次：第二批`），属原文事实，判定时**优先**；
> - `metadata.temporal_notes["资料批次"]` **现在会被 `public_lab_batch()` 读取**（#68 的
>   `_reviewed_batch_name`），但必须同时满足：文档级 `human_approved` 与字段级
>   `资料批次_human_approved` 均为 `True`、批次名不含学年、来源
>   `{original_file_key, original_locator}` 可追溯到 `ParsedChunk`；
> - 两者冲突时**以原文为准**，并写 `BATCH_METADATA_CONFLICT`；
> - 初版 fixture 曾把批次只写在 `temporal_notes`（当时实现不读取该字段），导致 B11/B12
>   误判，已修正——现在两种来源都成立，但语义不同，见 §4.2。

## 3. 三类 fixture

### 3.1 R4 名录包 `roster(code, names, year=…, batch=…, version=…, **kw)`

```
资料批次：第二批          ← 仅带批次时出现

## R4·实验室序号1·EDA实验室

实验室名称（B3）：
EDA实验室

研究方向为合成测试内容。
```

- `metadata.category_name = 研究方向与公开介绍`
- 标题：`{year}年学院实验室名录`（含「名录」触发 `has_lab_directory`）
- 用于：B1、B2、B5-①、B6、B8、B9、B10-①、B11、B12、B13、B14

### 3.2 R3 招募通知包 `r3_notice(code, lab, year=…, contact=…, batch=…, status=…, deadline=…)`

```
## 2026年第二批实验室招募通知

实验室名称（B3）：
EDA创新实验室

联系人（E3）：
乙老师

联系电话或邮箱（F3）：
contact@example.invalid

计划接收人数（G3）：
8人
```

- `metadata.category_name = 实验室与科研团队`
- 用于：B3、B4、B5-②、B10-②、B15、B16、B17、S4-19、S4-24

### 3.3 枚举桩 `_StubRetriever` / `_EmptyEnumRetriever`

| 桩 | 行为 | 对应 |
| --- | --- | --- |
| `_StubRetriever` | 只保留 retrieve / get_document_metadata / get_parsed_chunk，**无 list_*** | B7「无枚举方法」 |
| `_EmptyEnumRetriever` | 提供 `list_document_metadata` / `list_parsed_chunks` 但**返回 `[]`** | B7「有方法但空」 |

## 4. 各用例数据组合

| 用例 | 数据 |
| --- | --- |
| B1 | 1 个 R4 名录（2024） |
| B2 | 3 个 R4 名录（2024 / 2025 / 2026） |
| B3 | 2 个 R3（2024 甲老师 / 2026 乙老师，同一 EDA 实验室） |
| B4 | 2 个 R3（2025 / 2026，同一实验室同一联系人丙老师） |
| B5-①(p) | 同 record，两 version，仅**标点**差异（`。`→`！`） |
| B5-①(t) | 同 record，两 version，仅**错别字**差异（`试`→`式`） |
| B5-①(l) | 同 record，两 version，仅**排版**差异（名称内部多余空格） |
| B5-② | 同年度 1×R4 + 1×R3，不同 `record_code`，均无批次标注 |
| B6 | R4(2025, enabled) + R4(2026, review_only) |
| B7 | 1 个 R4(2026) + 枚举桩（两种） |
| B8 | 1 个 R4(2026)，查询用全角「ＥＤＡ 实验室」 |
| B9 | 1 个 R4「EDA创新实验室」，查询「EDA实验室」 |
| B10-① | 仅 R4(2026)，查询「怎么报名」 |
| B10-② | 仅 R3(2026)，查询「研究什么」 |
| B11 / B12 | 同年度 2×R4，分别标注第一批 / 第二批 |
| B13 | 同年度 2×R4（不同 record_code，version i1/i2），无批次 |
| B14 | 同年度 2×R4 + 2×R3，4 个包、无批次，验证不得按包/版本拆批 |
| B15 / B16 / B17 | 同年度 2×R3，第一批/第二批；B15/B16 联系人不同，B17 联系人相同 |
| S4-08 | 1 个 R3（expired，deadline=2026-10-31），标题与正文含「青禾计划」——否则问句匹配不到资料 |
| S4-08 阻塞态 | 同上但 `retrieval_status=blocked`（模拟真实资料未签核放行） |
| S4-24 | 1 个 R3（expired，deadline=2026-10-31），无当前 R3 |

### 4.1 裁决补充用例（B18—B25、S4-23b）的数据

| 用例 | 数据 |
| --- | --- |
| B18-a | 2×R3（2025 甲 / 2026 乙）+ 历史 `["2025年 EDA 实验室怎么报名"]` |
| B18-b | 2×R3（同 2026，第一批甲 / 第二批乙）+ 历史 `["2026年第一批 EDA 实验室怎么报名"]` |
| B18-c | 1×R3 + 历史 `["2025年…报名", "奖学金怎么申请"]`（换主题） |
| B19-① | 同 record、version import-1/import-2，内容仅**标点**差异（句号→感叹号） |
| B19-② | 同上，但实验室名称不同（EDA实验室 / 数据智能实验室） |
| B19-③ | 同 record、version v1/v2，内容完全一致 |
| B19-④ | 同 record、version v1/v2，内容一致，仅 `original_locator` 不同（`Sheet1!A2:C2` / `Sheet2!A99:C99`） |
| B20-a | 2×R3（同 2026、无批次标注），联系人甲/乙不同 |
| B20-b | 1×R3，正文含 `联系人（E3）：\n甲老师、乙老师` |
| B21-a | 2×R3（同 2026，第一批/第二批），**均 current**，deadline=2027-03-31，联系人甲/乙 |
| B22-a | 单包，原文无批次；元数据双签核 + `资料批次=第二批` + 来源可追溯 → 答「第2批」 |
| B22-b | 同上但 `资料批次_human_approved=False` → 不参与，无「第2批」 |
| B22-c | 同上但来源 `{original_file_key, original_locator}` 指向不存在的片段 → 不参与 |
| B22-d | 同上但 `资料批次="2026年第二批"`（含学年）→ 不合格，不参与 |
| B22-e | 原文 `资料批次：第一批` + 元数据 `第二批` → 以原文第 1 批为准 + `BATCH_METADATA_CONFLICT` |
| B23 | 同年度 R3 + R4 **并存**，用于验证问名录只枚举 R4、问联系人只枚举 R3（批次身份归一化由 B5② 负责） |
| B24-a | 1×R4，`applicability_raw={"适用届别": "2027届"}`，year=None |
| B24-b | 同上，届别为无法换算的「某届」 |
| B25-a | 1×R4 名录 24 条，`top_k=20` |
| B25-b | 1×R4 名录 5 条（验证 N=完整枚举数 5、K=展示数 5，不得虚报 24、不得把 K 当 N） |
| S4-23b | 1×R3，**current**，deadline=2027-03-31（合成当前通知） |

> **批次构造注意（踩坑记录）**：
> 1. 批次有两种写法：**原文批次**（写进 `title` 或 `chunk.content`，如 `资料批次：第二批`）
>    属原文事实、判定时**优先**；**元数据批次**（写进 `temporal_notes["资料批次"]`）经 #68 的
>    `_reviewed_batch_name` **已可读取**，但仅当同时满足双重审核（文档级 `human_approved`
>    与字段级 `资料批次_human_approved` 均为 `True`）、批次名不含学年、来源
>    `{original_file_key, original_locator}` 可追溯到 `ParsedChunk` 时才参与判断。
>    两者冲突时以**原文批次**为准，详见 §4.2。
> 2. 首尾空白差异会被 `ContractModel(str_strip_whitespace=True)` 归一化，无法用来构造
>    首尾空白差异；**排版差异**用「名称内部多余空格」构造（`_lab_key` 归一化后名称相同）。
> 3. 问句实体（如「青禾计划」）必须真实出现在资料标题或正文里，否则检索不命中——
>    S4-08 早期误判为 BLOCKED 就是这个原因。

### 4.2 B22 批次字段技术约定（**#68 已实现**）

#68 的 `_reviewed_batch_name` 已实现矩阵 v1.5 §3.1 与王智洋 2026-11-29 的约定。
下面 6 条是**契约维度**；测试侧把它拆成 **5 条用例**覆盖（见 §4 的 B22-a—e）。

| 契约 | 要求 |
| --- | --- |
| 字段内容 | `资料批次` **只存原文批次名**（第一批/第二批/春季批/秋招批），**不存学年**；无批次留空或 `None` |
| 适用年度 | 仍由 `item.period` 提取，不从批次名推断 |
| 审核 | 文档级 `human_approved` **且** 字段级 `资料批次_human_approved` 严格为 `True`（丁晓炜填报 / 罗宇泽签核） |
| 来源定位 | 唯一使用 `{"original_file_key": ..., "original_locator": ...}`，两字段非空且与 `ParsedChunk` 命名一致 |
| 不合格 | fail-closed（不参与批次判断） |
| 原文冲突 | 以**原文批次**为业务依据；冲突的**元数据批次值**不参与批次识别与归并，同时写 `BATCH_METADATA_CONFLICT` warning + logger，离线记审核台账。原文批次仍然有效，不被冲突元数据覆盖 |

**5 条用例与契约的对应关系**：

| 用例 | 覆盖契约 | 断言要点 |
| --- | --- | --- |
| B22-a 有效 | 字段内容 + 审核 + 来源定位 | 答「2026年第2批」 |
| B22-b 未签核 | 审核（字段级） | 无「第2批」 |
| B22-c 不可追溯 | 来源定位 | 无「第2批」 |
| B22-d 含学年 | 字段内容 | 无「第2批」 |
| B22-e 原文冲突 | 原文冲突 | 用原文批次 + `BATCH_METADATA_CONFLICT` |

> **实现现状**：双签核 + 名称合规 + 来源可追溯到 `ParsedChunk` 才参与识别；不合格
> fail-closed；原文与元数据冲突时以原文为准并写 `BATCH_METADATA_CONFLICT`。
> 本批 5 条用例在 `main@718039d` 上**全部通过**，B22 的 BLOCKED 已解除。
>
> 构造要点：`chunk.original_file_key` / `chunk.original_locator` 必须与
> `temporal_notes["资料批次_来源"]` 里的两个字段**逐字一致**，否则视为不可追溯。

## 5. 与真实资料的关系

| 项 | 说明 |
| --- | --- |
| 真实候选资料 | `knowledge_base/processed/alpha/pending-review/` 下 8 包 501 片段，**全部 blocked** |
| 是否使用 | 本批测试**不使用**真实候选资料；真实资料验收（S4-01/02/07/08/13/18/22）待 P1 签核 |
| 是否落入 `approved/` | **否**，仅在 `TemporaryDirectory` 内构建并索引 |

## 6. 复现方式

```bash
python -m pytest tests/test_a4_batch_judgment.py -v
```

合成数据随用例在内存中构造，无需额外下载或放置语料。
