# 人工审核通过并获准正式放行的知识库资料

本目录存放经组长正式授权放行的 `DocumentPackage`（`retrieval_status=enabled` 且 `temporal_notes.human_approved=true`），统一入口为 [manifest.json](manifest.json)。

## 当前放行范围：Beta 第二批（2026-12-05，项目组长授权）

正式库共 **9包514片段**：第一批7包466片段保持不变，新增青禾R3、R4各24片段。

- R3保持 `expired`、截止日期2026-10-31，仅用于2026—2027学年历史招募、报名流程、当时接收条件、计划人数及联系人。
- R4保持 `historical`，仅用于2026年10月历史实验室名录、研究方向及公开介绍。
- 保留2026-11-25原签核范围、特殊限制及2026-12-04技术复核结论。
- 禁止以历史资料确认当前招募、实时名额、当前个人接收资格或现行研究方向。
- 候选原件不变；旧青禾35片段混合包继续 `blocked`、`human_approved=false`，不进入正式库。

## 边界与历史审核说明口径

- 本目录中仅将 `approved/` 副本的 `metadata.retrieval_status` 设为 `enabled`；`pending-review/` 原件及其 `blocked` 状态保持不变。
- 为保证 `approved/` 副本与 `pending-review/` 原件除 `retrieval_status` 外逐字段一致、可追溯核验，各 `approved/*.json` 的 `inclusion_reason`、`verification_note`、`scope_limitations` 中仍原样保留原人工签核时的历史审核表述（如「正式检索尚未放行」「`retrieval_status` 继续 `blocked`」等）。上述表述属于**原签核时点的历史记录**；**当前正式放行与检索启用状态，一律以 [manifest.json](manifest.json) 及各 `approved/*.json` 包内 `metadata.retrieval_status`（`enabled`）为准**。
- 所有历史资料保留原始 `timeliness_verification_status`（`expired` / `historical`），不得改写为 `current`。
- 未经组长另行授权，不得擅自向本目录追加新包或扩大放行范围。
