# 人工审核通过并获准正式放行的知识库资料

本目录存放经组长正式授权放行的 `DocumentPackage`（`retrieval_status=enabled` 且 `temporal_notes.human_approved=true`），统一入口为 [manifest.json](manifest.json)。

## 当前放行范围：Beta 第一批（2026-12-04，组长授权）

- **已正式放行**：**7 个资料包、466 个片段**（`enabled_packages=7`、`human_approved_packages=7`）
  - S1（310 片段）：`competition.json`（224，`current`）、`innovation.json`（86，`current`）
  - S2（127 片段）：`scholarship.json`（59，`current`）、`college-scholarship.json`（33，`expired`）、`xinghuo.json`（35，`expired`）
  - S3（29 片段）：`recommendation.json`（20，`expired`）、`retest.json`（9，`expired`）
- **本轮未放行（继续隔离在 `pending-review/` 且保持 `blocked`）**：
  - `qinghe-b8-2026-11-23/qinghe-r3.json`（24 片段，`expired`）
  - `qinghe-b8-2026-11-23/qinghe-r4.json`（24 片段，`historical`）
  - `beta-2026-11-23/qinghe.json`（旧青禾 35 片段混合包，`human_approved=false`，永不进入 `approved/`）

## 边界与历史审核说明口径

- 本目录中仅将 `approved/` 副本的 `metadata.retrieval_status` 设为 `enabled`；`pending-review/` 原件及其 `blocked` 状态保持不变。
- 为保证 `approved/` 副本与 `pending-review/` 原件除 `retrieval_status` 外逐字段一致、可追溯核验，各 `approved/*.json` 的 `inclusion_reason`、`verification_note`、`scope_limitations` 中仍原样保留原人工签核时的历史审核表述（如「正式检索尚未放行」「`retrieval_status` 继续 `blocked`」等）。上述表述属于**原签核时点的历史记录**；**当前正式放行与检索启用状态，一律以 [manifest.json](manifest.json) 及各 `approved/*.json` 包内 `metadata.retrieval_status`（`enabled`）为准**。
- 所有历史资料保留原始 `timeliness_verification_status`（`expired`），不得改写为 `current`。
- 未经组长另行授权，不得擅自向本目录追加新包或扩大放行范围。
