# Beta 正式知识库放行前技术验收报告

- **验收日期**：2026-12-04（已同步青禾 R3/R4 组长技术复核通过结论）
- **验收负责人**：王智洋（数据库与检索负责人）
- **验证基线**：`main@ea30d7c` + PR #84（Python 3.10.16，已包含 #53、#60、#63、#76、#77、#79、#80 及独立技术复核记录 [qinghe-technical-review.json](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-technical-review.json)）
- **技术复核与正式放行状态区分**：
  - **技术复核：通过**——全部 9 个候选包（含青禾 R3/R4）均已通过技术验收；R3/R4 独立组长技术复核记录 `decision="passed"`（审核人：组长，审核日期：2026-12-04，`formal_retrieval_release=false`），包内 `technical_review_status="passed"` 且基线 SHA-256 与规范内容摘要校验一致。
  - **正式检索放行：尚未授权**——`knowledge_base/processed/alpha/approved/` 为 **0 包**，全局 `enabled_packages=0`，全部 9 个候选包（含 R3/R4）在磁盘上仍保持 `retrieval_status=blocked`、正式检索命中为 0，旧青禾 35 片段混合包不得加载。最终放行由组长另行授权。
- **机器可读证据**：[kb-prerelease-acceptance-2026-12-04.json](evidence/kb-prerelease-acceptance-2026-12-04.json)
- **只读复验脚本**：[check_beta_kb_prerelease.py](../../../scripts/check_beta_kb_prerelease.py)

---

## 一、六项放行前技术检查总览

| 序号 | 检查项 | 验证结论 | 关键实测结果 |
|---|---|---|---|
| 1 | 九包 manifest、SHA-256 与原始资料定位 | **PASS** | 两个构建校验程序（`build_beta_policy_review --check`、`build_qinghe_b8 --check`）与放行前验收脚本联合验证 manifest、资料包元数据及关键状态一致性（`beta-2026-11-23/manifest.json` 7 个 `true` + `qinghe-b8-2026-11-23/manifest.json` 2 个 `true`）；9 包共 29 项 `ParsedFile` 磁盘存在且 SHA-256 100% 匹配；514/514 片段均具备非空 `locator`、`original_file_key`、`original_locator` 且 `locator_note` 字符区间与转换稿逐字一致 |
| 2 | 总片段数量是否为 514 | **PASS** | 9 包总计 **514 片段**：S1 = 310（224 + 86）、S2 = 127（59 + 33 + 35）、S3 = 29（20 + 9）、S4 = 48（24 + 24）；`record_code` 与 `version_id` 均 9/9 唯一 |
| 3 | 旧青禾 35 片段混合包未重复加载 | **PASS** | `beta-2026-11-23/qinghe.json`（35 片段，`计算机学院-2026-青禾计划`）保持 `human_approved=false`、`retrieval_status=blocked`；`qinghe-b8-2026-11-23/manifest.json` 显式声明 `supersedes_for_s4`；不在 9 包选择集内，内存放行演练枚举与检索均 0 加载 |
| 4 | R3 / R4 独立登记、历史状态与技术复核 | **PASS（技术复核已通过；正式放行尚未授权）** | R3（`计算机学院-2026-青禾计划-R3`，`实验室与科研团队`，`expired`，24 片段）与 R4（`计算机学院-2026-青禾计划-R4`，`研究方向与公开介绍`，`historical`，24 片段）独立登记、独立 `version_id`；R3 片段中残留错误 `http://<email>` 链接为 **0**（22 处 `mailto:` 正常）；两包 `temporal_notes.technical_review_status` 已由独立复核记录 `qinghe-technical-review.json` 严格验证为 `passed`（审核人：组长，2026-12-04），技术复核阻塞已关闭，但仍保持 `retrieval_status=blocked`、未获正式放行授权 |
| 5 | BM25 加载、索引与 Citation 定位 | **PASS** | **磁盘现态（blocked）**：9 包 514 片段离线索引 0 告警，元数据和片段点查全 `None`，`list_document_metadata()` 为空，四方向正式检索命中全 0；**内存演练（dry-run `enabled`，零磁盘写入）**：9/9 包通过 `DocumentMetadata.validate_retrieval_gate()` 与 `LocalBM25Retriever` 索引（514/514，0 告警），9/9 包在代表性四领域查询中全部命中 **Rank #1** 且成功构造严格 `backend.contracts.Citation` DTO（含非空 `locator`、`original_locator`、来源与时效状态） |
| 6 | 放行前技术验收 PR 与检查报告 | **READY（独立验收成果，不执行正式放行）** | 本报告及只读验收脚本作为独立放行前技术验收 PR 提交；不在此 PR 中执行正式放行，待组长明确发出正式放行指令后再另开独立 PR 按获准范围落地 `approved/` |

---

## 二、九个候选包逐包放行条件评估表

> 说明：**技术层就绪**指 manifest、SHA-256、原文定位、片段数、`DocumentMetadata` 放行门禁校验、内存 BM25 索引、批量枚举与 `Citation` 构造全部通过；**是否可直接正式放行**还取决于组长最终授权及下表所列剩余阻塞项。

| # | 领域 | 资料包（key） | `record_code` | 片段 | 文件 SHA-256 | 原文定位 | 时效 | `human_approved` | 磁盘状态 | Dry-run BM25 / Citation | 技术验收结论 | 仍存在的阻塞项 / 放行前须知 |
|---|---|---|---|---:|---:|---:|---|---|---|---|---|---|
| 1 | S1 | `competition` | `福大-2026-竞赛项目级别认定` | 224 | 5/5 | 224/224 | `current` | `true` | `blocked` | Rank #1 (16.98) / PASS | **满足技术放行条件** | 仅缺组长最终放行授权；无包级技术阻塞 |
| 2 | S1 | `innovation` | `福大-2024-创新创业学分认定` | 86 | 2/2 | 86/86 | `current` | `true` | `blocked` | Rank #1 (30.97) / PASS | **满足技术放行条件** | 仅缺组长最终放行授权；无包级技术阻塞 |
| 3 | S2 | `scholarship` | `福大-2026-本科奖学金` | 59 | 2/2 | 59/59 | `current` | `true` | `blocked` | Rank #1 (20.85) / PASS | **满足技术放行条件** | 仅缺组长最终放行授权；无包级技术阻塞 |
| 4 | S2 | `college-scholarship` | `计算机学院-2026-院级奖学金` | 33 | 3/3 | 33/33 | `expired` | `true` | `blocked` | Rank #1 (36.30) / PASS | **满足技术放行条件** | 仅缺组长最终放行授权；无包级技术阻塞（保留历史口径） |
| 5 | S2 | `xinghuo` | `计算机学院-2026-星火奖学金` | 35 | 3/3 | 35/35 | `expired` | `true` | `blocked` | Rank #1 (29.60) / PASS | **满足技术放行条件** | 仅缺组长最终放行授权；无包级技术阻塞（教师/学生条款隔离） |
| 6 | S3 | `recommendation` | `计算机学院-2027-推免资格推荐` | 20 | 3/3 | 20/20 | `expired` | `true` | `blocked` | Rank #1 (18.50) / PASS | **满足技术放行条件** | 仅缺组长最终放行授权；无包级技术阻塞（志愿服务须标明项目解释） |
| 7 | S3 | `retest` | `计算机学院-2026-推免复试参考` | 9 | 3/3 | 9/9 | `expired` | `true` | `blocked` | Rank #1 (19.29) / PASS | **满足技术放行条件** | 仅缺组长最终放行授权；无包级技术阻塞（排除 ZIP 填表指导） |
| 8 | S4 | `qinghe-r3` | `计算机学院-2026-青禾计划-R3` | 24 | 4/4 | 24/24 | `expired` | `true` | `blocked` | Rank #1 (13.36) / PASS | **满足技术放行条件（技术复核通过）** | 技术复核已通过（`passed`，2026-12-04）；仅缺组长最终正式放行授权 |
| 9 | S4 | `qinghe-r4` | `计算机学院-2026-青禾计划-R4` | 24 | 4/4 | 24/24 | `historical` | `true` | `blocked` | Rank #1 (25.50) / PASS | **满足技术放行条件（技术复核通过）** | 技术复核已通过（`passed`，2026-12-04）；保留 5 项异常说明与 `historical` 时效；仅缺组长最终正式放行授权 |

- **汇总**：**全部 9 个包（共 514 片段）均已满足包级技术放行条件**（其中青禾 R3/R4 48 片段的技术复核已由组长于 2026-12-04 通过独立复核记录关闭，技术复核阻塞清零）；**但正式检索放行仍尚未授权**，全部 9 包在磁盘上继续安全保持 `retrieval_status=blocked`、`approved_packages=0`、`enabled_packages=0`。

---

## 三、正式放行前仍存在的技术与流程阻塞项

1. **【已关闭】青禾 R3/R4 技术复核状态已通过**
   - 组长已于 2026-12-04 通过独立复核记录 `knowledge_base/processing/policy-review/2026-11-23/qinghe-technical-review.json` 确认 R3/R4 技术复核通过（`decision="passed"`、`formal_retrieval_release=false`）；
   - `scripts/check_beta_kb_prerelease.py` 已接入 `build_qinghe_b8.load_technical_review()`、`content_digest()` 以及脚本内的原始基线 SHA 重建校验，对审核人、审核日期、包路径、基线 SHA-256 及规范内容摘要执行 fail-closed 校验；有效 `passed` 已关闭技术复核阻塞，而复核记录缺失、篡改、伪造状态或包内容摘要不一致均会拒绝通过。
   - **明确区分**：技术复核通过 ≠ 正式检索放行；R3/R4 仍保持 `retrieval_status=blocked`，未获正式放行授权。
2. **【流程门禁 / 组长最终授权】`approved/` 目录尚未建立正式入库包与 `approved/manifest.json`**
   - 当前 `knowledge_base/processed/alpha/approved/` 仅有 `README.md`（0 包），`load_approved_alpha_retriever()` 默认加载 0 包、0 片段。
   - 按 `alpha_corpus.py` 安全校验要求，正式放行时需将获准放行的包复制到 `knowledge_base/processed/alpha/approved/`（**严禁包含旧 `beta-2026-11-23/qinghe.json`**），仅在 `approved/` 副本内将 `retrieval_status` 设为 `enabled`，并生成对应的 `approved/manifest.json`（每条路径位于 `approved/` 内且 `human_approved: true`）。
3. **【技术联动】正式放行 PR 落地 `approved/` 时需同步更新两处「零放行」断言脚本**
   - `knowledge_base/processing/check_beta_policy_handoff.py`（L76–85）与 `scripts/check_beta_blocked_isolation.py`（L47, L90–97）目前显式断言 `knowledge_base/processed/alpha/approved/` 必须为 0 包；
   - 在组长授权执行正式放行 PR 时，需同步保留对 `pending-review/` 的 `blocked` 隔离检查，并将 `approved/` 断言切换为对应获准放行包数（如 9 包 / 514 片段）。（经核查，`tests/` 下的单测均使用 `TemporaryDirectory`，不会被真实 `approved/` 入库破坏。）
4. **【放行后回归项】正式放行后须补跑真实语料端到端检索与 Agent 验收**
   - 放行进入 `approved/` 后，需使用 `load_approved_alpha_retriever(allow_missing=False)` 实测真实四领域查询召回、Agent 历史/现行模式边界及 Qwen 真实引用输出（详见既有 [retrieval-report.md](retrieval-report.md) 与 [beta-human-review-ledger.md](beta-human-review-ledger.md)）。

---

## 四、可复现验收命令与实测结果

在仓库根目录使用 Python 3.10.16（`.venv`）执行（建议加 `-B` 避免生成 `__pycache__`；其中前两条 CLI 命令在 `--check` 模式下仍会刷新各自的验证报告文件，若需严格零写盘复验可直接调用只读 `check()` 函数）：

```powershell
# 1. 原 8 包（501 片段）构建校验与原件重提取核验（CLI 会刷新 beta-policy-validation-report.json）
python -B -X utf8 -m knowledge_base.processing.build_beta_policy_review --check

# 2. 青禾 R3/R4（48 片段）构建与链接修复校验（CLI 会刷新 qinghe-b8-validation-report.json）
python -B -X utf8 -m knowledge_base.processing.build_qinghe_b8 --check

# 3. 9 包 514 片段官方交接与隔离检查（只读）
python -B -X utf8 -m knowledge_base.processing.check_beta_policy_handoff

# 4. 9 包 514 片段独立只读隔离检查（只读）
python -B -X utf8 -m scripts.check_beta_blocked_isolation

# 5. 本轮 6 项放行前完整技术验收（只读，含内存 dry-run BM25 与 Citation 校验；package_sha256 按仓库提交字节计算）
python -B -X utf8 -m scripts.check_beta_kb_prerelease

# 6. 放行前技术复核门禁与 B8 专项回归测试
python -B -m pytest tests/test_beta_kb_prerelease.py knowledge_base/processing/test_qinghe_b8.py -v
```

**实测结果汇总**：
- `check_beta_policy_handoff`：exit 0（9 包 / 514 片段 / `human_approved_packages=9` / `approved_packages=0` / `enabled_packages=0` / 四方向命中全 0）
- `scripts.check_beta_blocked_isolation`：exit 0（9 包 / 514 片段 / 全部 `None` / 四方向命中全 0）
- `scripts.check_beta_kb_prerelease`：exit 0（29/29 文件 SHA-256 通过；514/514 片段定位与字符区间通过；旧青禾 35 片段已排除；R3/R4 独立登记、错误链接为 0、独立组长技术复核记录 `passed` 校验通过且技术复核阻塞已关闭；磁盘 `approved=0 / enabled=0 / blocked` 门禁保持；内存 dry-run 9/9 包 BM25 Rank #1 且 `Citation` DTO 校验全部通过）
- 上述专项回归（`tests/test_beta_kb_prerelease.py` + `knowledge_base/processing/test_qinghe_b8.py`）：**22 passed, 21 subtests passed**（0 failures）
