# 青禾 R3/R4 技术复核通过后独立验收报告（第一批 7 包放行后）

- **验收日期**：2026-12-04
- **验收负责人**：王智洋（数据库与检索负责人）
- **同步基线**：`main@2e4d532ea372f36d168330f50fbb1ddd497b2235` + PR #84（纳入#83/#85/#86；Python 3.10.11，本轮实际测试提交与时间见[最终复验记录](qinghe-technical-review-final-sync.md)）
- **历史快照保护**：#79 历史放行前报告 [kb-prerelease-acceptance-report.md](kb-prerelease-acceptance-report.md) 及原始证据 [kb-prerelease-acceptance-2026-12-04.json](evidence/kb-prerelease-acceptance-2026-12-04.json) 保持 `main` 原貌不被覆盖；本文件为同步第一批 7 包正式放行后的独立验收报告。
- **关联文档**：[PR #84 构建收尾说明](qinghe-technical-review-main-sync.md) · [第一批正式放行验收报告](kb-batch1-release-report.md) · [独立组长技术复核记录](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-technical-review.json)
- **只读验收脚本**：[check_beta_kb_prerelease.py](../../../scripts/check_beta_kb_prerelease.py)
- **机器可读证据**：[qinghe-technical-review-prerelease-2026-12-04.json](evidence/qinghe-technical-review-prerelease-2026-12-04.json)（UTF-8/LF，与本轮脚本CLI输出逐字节一致；Windows检出CRLF时先统一LF）

---

## 一、核心状态区分

| 维度 | 当前状态 | 精确核验结果 |
|---|---|---|
| **青禾 R3/R4 技术复核** | **通过（`passed`）** | 独立复核记录 `qinghe-technical-review.json`（审核人：组长，审核日期：2026-12-04，`decision="passed"`，`formal_retrieval_release=false`）与 R3/R4 包基线 SHA-256 及规范内容摘要 fail-closed 校验全部通过；技术复核阻塞已关闭 |
| **青禾 R3/R4 正式检索放行** | **尚未授权（`blocked`）** | `qinghe-r3.json`（24 片段，`expired`）与 `qinghe-r4.json`（24 片段，`historical`）未进入 `approved/`，在 `pending-review/qinghe-b8-2026-11-23/` 保持 `retrieval_status=blocked`；`approved/` 正式检索 `COLLEGE_RESOURCES` 为 **0 命中**、枚举 0 包 |
| **#81 第一批正式库（`approved/`）** | **精确 7 包 / 466 片段** | `competition`（224）、`innovation`（86）、`scholarship`（59）、`college-scholarship`（33）、`xinghuo`（35）、`recommendation`（20）、`retest`（9）均以 `enabled` 正常加载（0 跳过、0 告警），仅覆盖 S1/S2/S3 |
| **`pending-review/` 交接候选原件** | **9 包 / 514 片段全 `blocked`** | S1=310、S2=127、S3=29、S4=48，全部 `human_approved=true` 且 `retrieval_status=blocked`，通过 `load_approved_alpha_retriever()` 均加载 **0 包** |
| **旧青禾 35 片段混合包** | **严格隔离（0 加载）** | `pending-review/beta-2026-11-23/qinghe.json` 保持 `human_approved=false`、`retrieval_status=blocked`，不在 9 包选择集、不在 `approved/`，演练与正式加载均 0 加载 |

---

## 二、九包逐包验收与阻塞状态表

| # | 领域 | 资料包（key） | `record_code` | 片段 | 时效 | `pending-review` 状态 | `approved/` 状态 | `technical_review_status` | 剩余放行阻塞 |
|---|---|---|---|---:|---|---|---|---|---|
| 1 | S1 | `competition` | `福大-2026-竞赛项目级别认定` | 224 | `current` | `blocked` | 第一批已放行（`enabled`） | — | 无 |
| 2 | S1 | `innovation` | `福大-2024-创新创业学分认定` | 86 | `current` | `blocked` | 第一批已放行（`enabled`） | — | 无 |
| 3 | S2 | `scholarship` | `福大-2026-本科奖学金` | 59 | `current` | `blocked` | 第一批已放行（`enabled`） | — | 无 |
| 4 | S2 | `college-scholarship` | `计算机学院-2026-院级奖学金` | 33 | `expired` | `blocked` | 第一批已放行（`enabled`） | — | 无 |
| 5 | S2 | `xinghuo` | `计算机学院-2026-星火奖学金` | 35 | `expired` | `blocked` | 第一批已放行（`enabled`） | — | 无 |
| 6 | S3 | `recommendation` | `计算机学院-2027-推免资格推荐` | 20 | `expired` | `blocked` | 第一批已放行（`enabled`） | — | 无 |
| 7 | S3 | `retest` | `计算机学院-2026-推免复试参考` | 9 | `expired` | `blocked` | 第一批已放行（`enabled`） | — | 无 |
| 8 | S4 | `qinghe-r3` | `计算机学院-2026-青禾计划-R3` | 24 | `expired` | `blocked` | **未放行** | `passed`（已校验） | 尚未获组长最终正式放行授权 |
| 9 | S4 | `qinghe-r4` | `计算机学院-2026-青禾计划-R4` | 24 | `historical` | `blocked` | **未放行** | `passed`（已校验） | 尚未获组长最终正式放行授权 |

---

## 三、复验命令与实测结果（当前Python 3.10.11）

```powershell
# 1. 放行前与技术复核综合验收（只读；适配第一批 7 包 466 片段 + R3/R4 技术复核 fail-closed 校验）
python -B -X utf8 -m scripts.check_beta_kb_prerelease

# 2. #81 第一批正式库真实加载验收（7 包 466 片段，S4 0 命中）
python -B -X utf8 -m scripts.verify_beta_kb_batch1_release

# 3. 九包交接与第一批正式库门禁检查
python -B -X utf8 -m knowledge_base.processing.check_beta_policy_handoff

# 4. 候选包隔离与第一批正式库独立检查
python -B -X utf8 -m scripts.check_beta_blocked_isolation

# 5. 专项回归测试（放行前脚本 + B8 构建 + 技术复核闭环）
python -B -m pytest tests/test_beta_kb_prerelease.py knowledge_base/processing/test_qinghe_b8.py knowledge_base/processing/test_qinghe_technical_review.py -q
```

**实测结果**：
- `scripts.check_beta_kb_prerelease`：**exit 0**（CLI stdout 与 [qinghe-technical-review-prerelease-2026-12-04.json](evidence/qinghe-technical-review-prerelease-2026-12-04.json) 逐字节一致（按提交LF字节）；复用 `verify_beta_kb_batch1_release` 完成 `approved/` 精确 7 包 466 片段逐包 manifest/SHA-256 校验，29/29 文件 SHA-256 与 514/514 片段定位通过；`approved_s4_hits_on_disk=0`、`approved_s4_enumerated_on_disk=0`、`pending_enabled_packages_on_disk=0`、`r3_r4_released_on_disk=false`；内存dry-run九包逐包强制rank == 1且Citation逐字段回查通过，目标包在Top-5中但非第1也立即失败）；
- `scripts.verify_beta_kb_batch1_release`：**exit 0**；
- `knowledge_base.processing.check_beta_policy_handoff`：**exit 0**；
- `scripts.check_beta_blocked_isolation`：**exit 0**；
- 专项回归测试（`test_beta_kb_prerelease.py` + `test_qinghe_b8.py` + `test_qinghe_technical_review.py`）：**48 passed、36 subtests passed，0失败**；其余资料/隐私回归67项、检索及U6工作流回归238项均通过，最后一组完整结果为238 passed、1 skipped、4 xfailed、1 warning；本轮合计 **353 passed、0 failed、1 skipped、4 xfailed、1 warning**，343个通过子测试单独统计。实现测试提交为`6ff13f3`，完整SHA及起止时间见[最终同步复验记录](qinghe-technical-review-final-sync.md)；先前6541053报告的47项为历史轮次，不与本轮相加。

本轮增加9个代表性查询的Rank #2拒检回归：仅改变九包内存演练结果，真实第一批7包检索保持原结果；九个目标包分别降到第2后必须全部失败关闭。该硬断言与报告Rank #1口径一致。完整命令、日志及最新HEAD见[最终同步记录](qinghe-technical-review-final-sync.md)。

统计修正依据为现有完整测试日志末组pytest汇总，仅更正报告及JSON计数，未修改代码、未重新执行测试。组长已确认技术验收通过；PR完成修正后转Ready for review，由组长合并，R3/R4继续blocked，不执行第二批正式放行。
