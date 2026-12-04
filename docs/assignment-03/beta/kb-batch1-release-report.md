# Beta 正式知识库第一批放行验收报告

- **放行批次**：`beta-batch-1`（第一批 7 个资料包、466 个片段）
- **放行日期**：2026-12-04
- **授权人**：项目组长
- **执行与验收人**：王智洋（数据库与检索负责人）
- **开发基线**：`main@ea30d7c`（Python 3.10.16，已包含 #77 九包签核状态统一、#79 放行前技术验收归档与 #80 已签核候选资料隔离断言对齐）
- **放行前历史快照**：[#79 放行前技术验收报告](kb-prerelease-acceptance-report.md)（历史时点：`main@7ad1ecb`、`approved/` 0 包，保留原始快照不覆盖）
- **正式放行入口**：[knowledge_base/processed/alpha/approved/manifest.json](../../../knowledge_base/processed/alpha/approved/manifest.json)
- **真实加载验收脚本**：[scripts/verify_beta_kb_batch1_release.py](../../../scripts/verify_beta_kb_batch1_release.py)
- **机器可读验收证据**：[kb-batch1-release-acceptance-2026-12-04.json](evidence/kb-batch1-release-acceptance-2026-12-04.json)

---

## 一、正式放行范围与隔离边界

1. **已正式放行至 `knowledge_base/processed/alpha/approved/`（7 包 / 466 片段）**：
   - 仅将组长授权的 7 个候选包从 `pending-review/beta-2026-11-23/` 复制至 `approved/`；
   - **仅在 `approved/` 副本中将 `metadata.retrieval_status` 置为 `enabled`**，其余字段（`timeliness_verification_status`、`temporal_notes`、`files`、`chunks`）与 `pending-review/` 原件逐字段完全一致；
   - 生成正式 [approved/manifest.json](../../../knowledge_base/processed/alpha/approved/manifest.json)（`stage="approved"`、`enabled_packages=7`、`human_approved_packages=7`、`total_chunks=466`）；
   - **历史审核说明口径**：部分 `approved/*.json` 的 `inclusion_reason`、`verification_note`、`scope_limitations` 中仍原样保留此前原人工签核时的“正式检索尚未放行”“`retrieval_status` 继续 `blocked`”等历史审核表述（未改写原签核文本，以确保 `approved/` 副本与 `pending-review/` 原件除 `retrieval_status` 外逐字段一致）。**当前正式放行与检索启用状态一律以 `approved/manifest.json` 及各 `approved/*.json` 包内 `metadata.retrieval_status`（`enabled`）为准**。
2. **严格保持隔离（0 放行，继续 `blocked`）**：
   - Beta 两个待审子目录（`pending-review/beta-2026-11-23/` 与 `pending-review/qinghe-b8-2026-11-23/`）共 10 个候选包全部保持 `retrieval_status=blocked`，字节未改；`pending-review/` 根目录历史 Alpha 基线包亦未改动；
   - `pending-review/qinghe-b8-2026-11-23/qinghe-r3.json`（24 片段，`expired`）与 `qinghe-r4.json`（24 片段，`historical`）本轮不放行，继续保持 `blocked`；
   - 旧青禾 35 片段混合包 `pending-review/beta-2026-11-23/qinghe.json`（`human_approved=false`）未进入 `approved/`；
   - 未修改任何历史资料的 `timeliness_verification_status`（4 份历史资料仍严格保持 `expired`）。

---

## 二、7 包逐包放行结果

| # | 领域 | 资料包（`approved/`） | `record_code` | `version_id` | 片段 | 时效 | `retrieval_status` | `human_approved` | `pending-review` 原件 |
|---|---|---|---|---|---:|---|---|---|---|
| 1 | S1 | `competition.json` | `福大-2026-竞赛项目级别认定` | `92e414c2-6b8c-5f69-b073-05921b0faa55` | 224 | `current` | `enabled` | `true` | `blocked`（未改） |
| 2 | S1 | `innovation.json` | `福大-2024-创新创业学分认定` | `e77bc47b-d65f-5056-aafd-56db7d294a10` | 86 | `current` | `enabled` | `true` | `blocked`（未改） |
| 3 | S2 | `scholarship.json` | `福大-2026-本科奖学金` | `c8f6bae5-c663-5a69-a2f8-df8642b62e05` | 59 | `current` | `enabled` | `true` | `blocked`（未改） |
| 4 | S2 | `college-scholarship.json` | `计算机学院-2026-院级奖学金` | `d04c3928-f9e5-5c43-95d5-9e82958454b0` | 33 | `expired` | `enabled` | `true` | `blocked`（未改） |
| 5 | S2 | `xinghuo.json` | `计算机学院-2026-星火奖学金` | `908442f5-eaed-59bf-a613-c79f143994c4` | 35 | `expired` | `enabled` | `true` | `blocked`（未改） |
| 6 | S3 | `recommendation.json` | `计算机学院-2027-推免资格推荐` | `cfcfa918-e8f5-50a7-a1bb-fbff63862581` | 20 | `expired` | `enabled` | `true` | `blocked`（未改） |
| 7 | S3 | `retest.json` | `计算机学院-2026-推免复试参考` | `22d8e751-93e5-5f81-88b2-8de460f9b009` | 9 | `expired` | `enabled` | `true` | `blocked`（未改） |

- **合计**：7 包、**466 片段**（S1=310、S2=127、S3=29、S4=0）；各包完整 `package_sha256` 见 [approved/manifest.json](../../../knowledge_base/processed/alpha/approved/manifest.json) 与 [验收证据 JSON](evidence/kb-batch1-release-acceptance-2026-12-04.json)。

---

## 三、四个业务方向真实检索与 Citation / 原文定位验证

以下全部结果由 `load_approved_alpha_retriever(allow_missing=False)` **真实加载 `knowledge_base/processed/alpha/approved/`** 执行实测（非内存 dry-run）：
- 加载报告：`loaded_packages=7`、`skipped_packages=0`、`total_indexed_chunks=466`，全部 7 个 `IndexResult` 均为 `status=indexed`、`warnings=[]`；
- 批量枚举：`list_document_metadata()` 返回精确 7 包、`list_parsed_chunks()` 合计 466 片段，`COLLEGE_RESOURCES` 枚举返回 0 包。

| 领域 | 业务方向代码 | 目标包 | 实测查询 | 命中排名 / BM25 分数 | 时效 | 原文定位（`original_locator`） | Citation DTO |
|---|---|---|---|---|---|---|---|
| S1 | `COMPETITION_RESEARCH` | `competition` | 大学生学科竞赛级别认定 2026年版 直接认定 | Rank #1 (`16.9807`) | `current` | `/html/body/div/div[2]/div[2]/form/div/div[1]/div/div[3]/div/div/div[1]/div/p[8]` | PASS |
| S1 | `COMPETITION_RESEARCH` | `innovation` | 创新创业实践与素质拓展学分认定 原始分 团队前八名 | Rank #1 (`30.9733`) | `current` | `/html/body/div/div[2]/div[2]/form/div/div[1]/div/div[3]/div/div/div[1]/div/p[31]` | PASS |
| S2 | `POLICY_AFFAIRS` | `scholarship` | 本科生奖学金评定管理办法 综合奖学金 综测排名 | Rank #1 (`20.8502`) | `current` | `/html/body/nav/ul/li/div/li[11]/div/div[5]/div[2]/div[2]/div[2]/form/div[1]/div/p[22]` | PASS |
| S2 | `POLICY_AFFAIRS` | `college-scholarship` | 院级奖学金 爱国者之星 UPTOP 荣耀计算机 | Rank #1 (`36.2953`) | `expired` | `/html/body/div[6]/div[2]/form/div/div[2]/div/div/p[2]` | PASS |
| S2 | `POLICY_AFFAIRS` | `xinghuo` | 星火奖教奖学金 掌中云 每人4000元 30人 | Rank #1 (`29.6040`) | `expired` | `/html/body/div[6]/div[2]/form/div/div[2]/div/p[36]` | PASS |
| S3 | `EDUCATION_CAREER` | `recommendation` | 2027年推荐优秀应届本科毕业生免试攻读研究生 志愿服务 | Rank #1 (`18.4994`) | `expired` | `PDF p.4 志愿服务条款（原文边界待释义）` | PASS |
| S3 | `EDUCATION_CAREER` | `retest` | 2027年接收推免生 直博生 复试方案 预报名 | Rank #1 (`19.2937`) | `expired` | `PDF p.5` | PASS |
| S4 | `COLLEGE_RESOURCES` | *(未放行)* | 青禾计划 实验室 报名 联系人 EDA创新实验室 | **0 命中**（隔离生效） | — | — | 0 泄露 |
| S4 | `COLLEGE_RESOURCES` | *(未放行)* | 青禾计划 研究方向 公开介绍 福州大学超算团队 | **0 命中**（隔离生效） | — | — | 0 泄露 |

- 全部 7 条命中均成功构造严格 `backend.contracts.Citation` DTO，并逐字段回查 `get_parsed_chunk()` 与 `get_document_metadata()` 确认 `title`、`source_url`、`locator`、`original_file_key`（且磁盘文件存在）、`original_locator`、`excerpt` 及 `timeliness_verification_status` 完全一致（原文 XPath / PDF 页码内容核验已由 `build_beta_policy_review --check` 及 `test_beta_policy_review.py` 覆盖）。

---

## 四、技术门禁更新与自动化回归结果

### 1. 已更新的技术门禁脚本
- [knowledge_base/processing/check_beta_policy_handoff.py](../../../knowledge_base/processing/check_beta_policy_handoff.py)：继续保持 `pending-review/` 9 包 514 片段全 `blocked` 隔离校验；将 `approved/` 校验调整为精确验证第一批 **7 包、466 片段**，并断言 `approved/` 中 `COLLEGE_RESOURCES` 检索命中为 0。
- [scripts/check_beta_blocked_isolation.py](../../../scripts/check_beta_blocked_isolation.py)：继续保持 `pending-review/` 9 包 514 片段隔离校验；将 `approved/` 加载检查调整为精确验证第一批 **7 包、466 片段**，并断言 S4 未放行包 0 泄露。

### 2. 自动化回归实测记录（Python 3.10.16）

| 命令 | 结果 | 说明 |
|---|---|---|
| `python -B -X utf8 -m scripts.verify_beta_kb_batch1_release` | **exit 0** | 真实加载 7 包 / 466 片段，S1/S2/S3 7/7 硬断言 `rank == 1` + Citation PASS，S4 0 命中 |
| `python -B -X utf8 -m knowledge_base.processing.check_beta_policy_handoff` | **exit 0** | 9 候选包 514 片段隔离 PASS + `approved/` 7 包 466 片段 PASS |
| `python -B -X utf8 -m scripts.check_beta_blocked_isolation` | **exit 0** | 9 候选包隔离 PASS + `approved/` 7 包 466 片段 PASS + S4 0 命中 |
| `python -B -m pytest knowledge_base/processing/test_beta_policy_review.py knowledge_base/processing/test_qinghe_b8.py knowledge_base/processing/test_beta_reextraction.py -q` | **63 passed, 123 subtests passed** | 0 failures，确认 `pending-review/` 8 包与 R3/R4 均未被破坏 |
| `python -B -m pytest tests -q -rs --tb=short` | **820 passed, 3 skipped, 4 xfailed, 455 subtests passed** | **0 failures**（同步 `main@8a52a1b` / PR #80 后全量回归通过） |

---

## 五、回滚方案及执行步骤

如放行后发现异常需立即将第一批正式知识库回滚至「0 包放行」状态，可按以下任一方案执行：

### 方案 A（推荐，PR 合并后标准 Git 回滚）
1. 在 `main` 分支按实际合并方式执行 revert：
   ```powershell
   # 若为 squash / rebase 单亲提交：
   git revert <BATCH1_COMMIT_SHA>
   # 若为普通 merge commit（双亲提交）：
   git revert -m 1 <BATCH1_MERGE_COMMIT_SHA>
   git push origin main
   ```
2. 重新部署并重启后端服务，使内存 `LocalBM25Retriever` 重新从 `knowledge_base/processed/alpha/approved/` 加载。

### 方案 B（紧急手工回滚步骤，精确限定第一批 7 包，避免误删后续批次）
1. 仅删除 `knowledge_base/processed/alpha/approved/` 下本轮新增的 7 个 JSON 包、`manifest.json` 及 `.gitattributes`（保留 `README.md`）：
   ```powershell
   Remove-Item `
     knowledge_base/processed/alpha/approved/competition.json, `
     knowledge_base/processed/alpha/approved/innovation.json, `
     knowledge_base/processed/alpha/approved/scholarship.json, `
     knowledge_base/processed/alpha/approved/college-scholarship.json, `
     knowledge_base/processed/alpha/approved/xinghuo.json, `
     knowledge_base/processed/alpha/approved/recommendation.json, `
     knowledge_base/processed/alpha/approved/retest.json, `
     knowledge_base/processed/alpha/approved/manifest.json, `
     knowledge_base/processed/alpha/approved/.gitattributes
   ```
2. 恢复门禁脚本与说明文件至 `ea30d7c` 的「`approved/` 为 0 包」基线：
   ```powershell
   git checkout ea30d7c -- knowledge_base/processed/alpha/approved/README.md knowledge_base/processing/check_beta_policy_handoff.py scripts/check_beta_blocked_isolation.py
   ```
3. 重新部署并重启后端服务，重载内存索引。

### 回滚后验收与线上服务预期
1. 执行离线门禁复验，确认 `approved/` 恢复 0 包且所有候选包保持 `blocked`：
   ```powershell
   python -B -X utf8 -m knowledge_base.processing.check_beta_policy_handoff
   python -B -X utf8 -m scripts.check_beta_blocked_isolation
   ```
   预期输出：`approved_packages: 0`、`enabled_packages: 0`、四方向正式检索命中全为 0。
2. **线上运行时预期**：回滚至 0 包后，生产组装层（`backend/services/alpha_runtime.py`）检测到 `approved/` 加载 0 包时会按 fail-closed 机制抛出 `KnowledgeBaseUnavailableError`（在线问答入口拒绝回答，绝不回退或泄露 `pending-review/` 未放行资料），验证线上 `/api/v1/ask` 不再返回任何第一批内容即确认回滚生效。
