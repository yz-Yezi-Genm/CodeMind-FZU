# 青禾 R3/R4 技术复核标记关闭

> 本文第1—4节描述main@ea30d7c时点的技术关闭实现和测试，末节为e286951协作复核历史；其中全局0包为当时快照。**当前已同步#81：正式库7包466片段启用，R3/R4仍未放行。最新构建顺序、状态及本轮测试见[最终main同步记录](qinghe-technical-review-final-sync.md)；main@809d5c8收尾记录保留为历史轮次。**

日期：2026-12-04。原始开发基线：`main@ea30d7c337a0dd7fe83a95bb175c2e6f8a7bbad0`。本次依据组长明确确认，将两包技术复核状态从 `pending_group_lead_recheck_after_email_link_repair` 同步为 `passed`，通过独立 PR 复审。**技术复核通过不等于正式检索放行。**

## 1. 独立决定与原签核分开保存

[技术复核记录](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-technical-review.json)记录组长、2026-12-04、R3/R4 通过及不放行声明。原[人工签核台账](beta-human-review-ledger.md)第01—09节保持原文，第08、09节固定哈希保持不变；原限定范围签核日期仍为2026-11-25。仅更新台账当前汇总、清单、交接说明及本轮验证报告。

| 资料 | main@ea30d7c 原始复核包 SHA-256 | 状态变化后的稳定内容 SHA-256 |
|---|---|---|
| R3 | `a74cb3c2d4a776c9cd2edf6b2bc45566e6ff3a170e2718fb0a2b2d43e7d155c4` | `d2425fc8dfc02ed3cfd5c5e5a006a0c432b290359d0f494f5d8a9d040c2a798f` |
| R4 | `56b452722183fd844f1f5cbd702bb5e087002c30418591587b425cc77f81a870` | `ecac61942fb92a7b10845cad615f990dfac7cbbf3f767c88a98dafa5dade2bf9` |

构建器的 `scoped_approval()` 继续验证原签核章节，同时读取独立技术记录。记录缺失、无效 JSON、重复键、格式/审核决定错误、原始包 SHA 或内容摘要不匹配均失败关闭；在写入任何成果前验证现存两包。生成包也须匹配已复核内容，不会仅因重新构建恢复 pending。

## 2. 摘要复现及避免循环

稳定摘要仅移除 JSON Pointer `/metadata/temporal_notes/technical_review_status`，其余全部内容（包括正文、片段、文件元数据及哈希、时效、检索状态、人工审核标记和范围限制）参与摘要。序列化固定为 UTF-8、`ensure_ascii=False`、`sort_keys=True`、`separators=(',', ':')`、末尾无换行，再计算 SHA-256。记录本身不嵌入资料包，不产生互相引用哈希。

为绑定到组长给定的原始复核包，校验时将唯一技术字段恢复为原 pending 值，沿用原 JSON 键序、UTF-8、`ensure_ascii=False, indent=2`、末尾一个 LF，重建原始字节，要求 SHA 与上表原始值完全一致。因此不能同时修改正文和记录中的稳定摘要来替换复核对象。此重建验证不依赖联网或运行时 Git；测试另用 Git 基线核对历史台账原文。

独立记录的稳定摘要不会在构建时重算写回。只有本轮包级技术字段改变，因此包内 `policy_status`、`verification_note` 中复核前的描述也保持基线原文，作为历史处理说明；**当前技术结论以独立2026-12-04记录及 `technical_review_status=passed` 为准**。今后内容或签核范围变化须另行复核，不能扩大摘要排除范围。

## 3. 不变条件及下游交接

| 项目 | R3 | R4 |
|---|---|---|
| 片段 | 24 | 24 |
| 时效 | expired | historical |
| 截止日期 | 2026-10-31 | null |
| 限定范围人工签核 | true，原范围不变 | true，原范围不变 |
| 技术复核 | passed，2026-12-04 / 组长 | passed，2026-12-04 / 组长 |
| 正式检索 | blocked | blocked |

两包仍在原 pending-review 目录；B8 manifest 同步技术状态和记录路径，stage 仍 pending-review、human_approved_packages=2、enabled_packages=0。正文、48片段、原件/行列映射及四处邮箱修复证据均沿用，不重做原件核验。旧35片段混合包仍 false、blocked，仅作追溯基线。全部九包仍为514片段、9份限定范围签核、0份正式放行、approved包数0、正式命中0。

未修改公共契约、业务规则、检索模块、原始 XLSX 或八包人工审核登记表；保留历史#76/#77测试记录；王智洋在同一PR中更新了放行前验收脚本、报告/JSON证据和专项回归，原#79版本从Git历史追溯。本轮不会启用真实资料、移入approved、自行合并或开展真实Qwen/A4正向验收。

## 4. 测试与复现

使用 Python 3.10.11，最终执行记录见[测试日志](qinghe-technical-review-tests.txt)及[结构化结果](qinghe-technical-review-test-results.json)。记录包含实际测试提交、基线 SHA、起止时间、通过/失败/跳过数量，历史轮次不计作本轮通过数。[两包校验报告](qinghe-b8-validation-report.json)和[九包交接报告](beta-policy-handoff-validation.json)对应本轮实际状态。

```powershell
python -m knowledge_base.processing.build_qinghe_b8
python -m knowledge_base.processing.build_qinghe_b8 --check
python -m unittest knowledge_base.processing.test_qinghe_b8 -v
python -m unittest knowledge_base.processing.test_qinghe_technical_review -v
python -m knowledge_base.processing.check_beta_policy_handoff
python -m unittest knowledge_base.processing.test_beta_policy_review knowledge_base.processing.test_qinghe_conversion knowledge_base.processing.test_beta_reextraction knowledge_base.processing.test_policy_review knowledge_base.processing.test_policy_forms_privacy -v
```

专项覆盖有效/缺失/格式错误/重复键复核记录、错误基线及内容摘要、共同篡改正文和摘要、未知技术状态、失败时既有文件SHA不变、重复构建字节一致、原签核章节及旧混合包保留。B8继续使用真实原件重提取、48行列映射及真实索引/blocked查找门禁检查。

本轮实测：B8专项17/17、技术复核专项17/17、资料处理/原件重提取/隐私回归67/67，共101项单元测试通过，失败0、跳过0。构建、只读校验和九包交接检查均通过。回归夹具在Windows恢复旧包时写入CRLF，最终报告哈希交叉检查首次报错；已恢复旧包原始LF字节、刷新报告中的哈希并复查9/9一致，该过程及原始报错保留在日志和结构化结果中，没有修改旧包内容或放宽生产校验。


## 5. 同分支协作成果复核

王智洋的提交 `e286951948358ac2552defe95256c8d95df99b2d` 已并入同一分支，仅新增/修改放行前检查脚本、验收报告、JSON证据和专项测试4个文件，未改候选包、manifest或独立复核记录。本轮在Python 3.10.11下复查该提交，UTC执行窗口 2026-12-04T08:20:49.831572+00:00 至 2026-12-04T08:21:25.033317+00:00。

- `python -m knowledge_base.processing.build_qinghe_b8 --check`：exit 0。
- `python -m knowledge_base.processing.check_beta_policy_handoff`：exit 0。
- `python -m scripts.check_beta_blocked_isolation`：exit 0。
- `python -m scripts.check_beta_kb_prerelease`：exit 0。
- `python -m pytest tests/test_beta_kb_prerelease.py knowledge_base/processing/test_qinghe_b8.py knowledge_base/processing/test_qinghe_technical_review.py -q`：**39 passed、29 subtests passed、0失败**。另有1条pytest缓存写权限告警，不涉及资料或检索校验；不计作跳过或失败。

CLI UTF-8/LF输出与提交中的 `kb-prerelease-acceptance-2026-12-04.json` 字节完全一致；Windows本地检出证据为CRLF，直接字节比较不同，统一LF后完全一致，JSON结构内容也一致。未以此改写证据。复核脚本调用 `load_technical_review()`、`content_digest()` 并自行重建原始基线SHA；报告已按实际调用修正函数名描述。

代码与门禁未发现阻塞问题。仅统一协作后更新报告的引用说明和本轮复核记录，原签核第01—09节、固定哈希以及资料状态均不变。本节39项与前轮101项存在重叠，不能简单相加作为独立测试数。PR仍保持Draft，交组长复审，不自行合并或放行。
