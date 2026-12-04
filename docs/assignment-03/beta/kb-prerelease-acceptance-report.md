# Beta 正式知识库放行前技术验收报告（历史快照）

> **历史时点说明**：本报告与 [kb-prerelease-acceptance-2026-12-04.json](evidence/kb-prerelease-acceptance-2026-12-04.json) 为 **PR #79 合并前（`main@7ad1ecb`、`approved/` 0 包时点）的放行前历史验收快照**，保留原始验收结果不被覆盖。第一批 7 包（466 片段）正式放行后的当前状态、真实加载验收与回滚方案，请见 [第一批正式放行验收报告](kb-batch1-release-report.md) 及 [approved/manifest.json](../../../knowledge_base/processed/alpha/approved/manifest.json)。

- **验收日期**：2026-12-04
- **验收负责人**：王智洋（数据库与检索负责人）
- **验证基线**：`main@7ad1ecb`（Python 3.10.16，已包含 #53、#60、#63、#76 等全部合并提交）
- **当前正式放行状态**：**未放行**——`knowledge_base/processed/alpha/approved/` 为 **0 包**，全局 `enabled_packages=0`，全部 9 个候选包在磁盘上仍保持 `retrieval_status=blocked`（未擅自改为 `enabled` 或移动至 `approved/`，最终放行由组长决定）。
- **机器可读证据**：[kb-prerelease-acceptance-2026-12-04.json](evidence/kb-prerelease-acceptance-2026-12-04.json)
- **只读复验脚本**：[check_beta_kb_prerelease.py](../../../scripts/check_beta_kb_prerelease.py)

---

## 一、六项放行前技术检查总览

| 序号 | 检查项 | 验证结论 | 关键实测结果 |
|---|---|---|---|
| 1 | 九包 manifest、SHA-256 与原始资料定位 | **PASS** | 两个构建校验程序（`build_beta_policy_review --check`、`build_qinghe_b8 --check`）与放行前验收脚本联合验证 manifest、资料包元数据及关键状态一致性（`beta-2026-11-23/manifest.json` 7 个 `true` + `qinghe-b8-2026-11-23/manifest.json` 2 个 `true`）；9 包共 29 项 `ParsedFile` 磁盘存在且 SHA-256 100% 匹配；514/514 片段均具备非空 `locator`、`original_file_key`、`original_locator` 且 `locator_note` 字符区间与转换稿逐字一致 |
| 2 | 总片段数量是否为 514 | **PASS** | 9 包总计 **514 片段**：S1 = 310（224 + 86）、S2 = 127（59 + 33 + 35）、S3 = 29（20 + 9）、S4 = 48（24 + 24）；`record_code` 与 `version_id` 均 9/9 唯一 |
| 3 | 旧青禾 35 片段混合包未重复加载 | **PASS** | `beta-2026-11-23/qinghe.json`（35 片段，`计算机学院-2026-青禾计划`）保持 `human_approved=false`、`retrieval_status=blocked`；`qinghe-b8-2026-11-23/manifest.json` 显式声明 `supersedes_for_s4`；不在 9 包选择集内，内存放行演练枚举与检索均 0 加载 |
| 4 | R3 / R4 独立登记且历史状态保留 | **PASS（待组长确认关闭修复复核标记）** | R3（`计算机学院-2026-青禾计划-R3`，`实验室与科研团队`，`expired`，24 片段）与 R4（`计算机学院-2026-青禾计划-R4`，`研究方向与公开介绍`，`historical`，24 片段）独立登记、独立 `version_id`；R3 片段中残留错误 `http://<email>` 链接为 **0**（22 处 `mailto:` 正常）；两包 `temporal_notes.technical_review_status` 仍为 `pending_group_lead_recheck_after_email_link_repair` |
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
| 8 | S4 | `qinghe-r3` | `计算机学院-2026-青禾计划-R3` | 24 | 4/4 | 24/24 | `expired` | `true` | `blocked` | Rank #1 (13.36) / PASS | **技术检验通过，待关闭修复复核标记** | **P1**：`temporal_notes.technical_review_status` 仍为 `pending_group_lead_recheck_after_email_link_repair`（PR #76 已修完 4 处邮箱链接，待组长确认关闭）+ 待最终放行授权 |
| 9 | S4 | `qinghe-r4` | `计算机学院-2026-青禾计划-R4` | 24 | 4/4 | 24/24 | `historical` | `true` | `blocked` | Rank #1 (25.50) / PASS | **技术检验通过，待关闭修复复核标记** | **P1**：`temporal_notes.technical_review_status` 仍为 `pending_group_lead_recheck_after_email_link_repair`（待组长确认关闭）+ 保留 5 项异常说明与 `historical` 时效 + 待最终放行授权 |

- **汇总**：**7 个包（`competition`、`innovation`、`scholarship`、`college-scholarship`、`xinghuo`、`recommendation`、`retest`，共 466 片段）已完全满足包级技术放行条件**；**2 个包（`qinghe-r3`、`qinghe-r4`，共 48 片段）技术检验全部通过，仅余 PR #76 邮件链接修复后的组长复核状态标记待确认关闭**。全部 9 包合计 514 片段均具备 `human_approved=true` 且在磁盘上安全保持 `blocked`。

---

## 三、正式放行前仍存在的技术与流程阻塞项

1. **【P1 / 组长确认】青禾 R3/R4 的 `technical_review_status` 待关闭**
   - PR #76（`389de52`）已将 R3 的 4 处错误 `http://<email>` 超链接修复为 `mailto:<email>`（实测 R3 片段中错误 `http://<email>` 数为 0），并通过 `build_qinghe_b8 --check` 及 `test_qinghe_b8.py` 全部回归；
   - 但两包内 `temporal_notes.technical_review_status` 仍记录为 `pending_group_lead_recheck_after_email_link_repair`，`qinghe-b8-2026-11-23/manifest.json` 的 `notice` 亦标注「技术修复待复核」。需组长确认放行是否一并包含 R3/R4（或先放行前 7 包、确认后再放行 R3/R4）。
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

# 6. 资料处理与检索核心自动化测试
python -B -m pytest knowledge_base/processing/test_beta_policy_review.py knowledge_base/processing/test_qinghe_b8.py knowledge_base/processing/test_beta_reextraction.py tests/test_local_retrieval.py tests/test_alpha_corpus.py tests/test_beta_retrieval_scenarios.py -q
```

**实测结果汇总**：
- `build_beta_policy_review --check`：exit 0（8 包 / 501 片段 / `human_approved_packages=7` / `enabled_packages=0`）
- `build_qinghe_b8 --check`：exit 0（2 包 / 48 片段 / `human_approved_packages=2` / `enabled_packages=0`）
- `check_beta_policy_handoff`：exit 0（9 包 / 514 片段 / `human_approved_packages=9` / `approved_packages=0` / `enabled_packages=0` / 四方向命中全 0）
- `scripts.check_beta_blocked_isolation`：exit 0（9 包 / 514 片段 / 全部 `None` / 四方向命中全 0）
- `scripts.check_beta_kb_prerelease`：exit 0（29/29 文件 SHA-256 通过；514/514 片段定位与字符区间通过；旧青禾 35 片段已排除；R3/R4 独立登记且错误链接为 0；内存 dry-run 9/9 包 BM25 Rank #1 且 `Citation` DTO 校验全部通过）
- 上述 6 个测试文件合并回归：**104 passed, 139 subtests passed**（0 failures）
