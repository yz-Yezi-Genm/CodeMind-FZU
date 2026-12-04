# PR #84 同步第一批放行后的构建收尾（历史轮次）

> 本文为main@809d5c8、实现0b0569e的历史执行记录，保留当时真实失败。王智洋后续6541053已完成7包适配和独立报告；当前两侧工作均已完成，最新main@2e4d532复验见[最终同步记录](qinghe-technical-review-final-sync.md)。本文旧待办不作为当前结论。

日期：2026-12-04。同步基线：`main@809d5c8a31f0edb645a6b0aeb4755d9f04f62dbf`。本文件记录丁晓炜负责的构建写入顺序、共同状态文档和签核保护，不替代王智洋负责的独立技术复核验收报告。

## 1. 当前正式库与候选资料

| 范围 | 包 / 片段 | 状态 |
|---|---|---|
| #81第一批正式库 | 精确7包 / 466片段 | approved副本enabled，仅S1/S2/S3；名单和内容与main一致 |
| pending-review交接候选原件 | 9包 / 514片段 | 全部blocked，human_approved=true |
| 青禾R3/R4 | 各24片段，共48片段 | 技术复核passed；正式放行未授权，仍blocked |
| 旧青禾混合包 | 1包 / 35片段，不纳入9包交接 | human_approved=false、blocked，仅追溯基线 |

正式7包是 competition、innovation、scholarship、college-scholarship、xinghuo、recommendation、retest。S1=310、S2=127、S3=29片段。R3仍expired，deadline_on=2026-10-31；R4仍historical；S4正式检索和枚举均0。不得把“候选原件仍blocked”解释为全局零放行，也不得因技术passed加载S4或旧混合包。

原始技术复核对象仍固定main@ea30d7c及组长给定的两包SHA，不因本轮main同步而替换。两包、独立技术记录、manifest、原件、映射及原有scope限制不改；正式approved目录完全沿用#81，不重新生成或移动资料。

## 2. build() 生成阶段失败保护

构建按以下顺序执行：

1. 完成原件重提取和签核/技术记录预检。
2. 在系统临时目录按相同相对storage_key生成Markdown，使用既有解析器生成R3和R4。
3. 两包分别完成DocumentPackage、24片段、行列定位和已复核内容摘要校验，确认两包及48条映射齐全。
4. 生成manifest、审计、映射，并在内存完成所有输出的JSON序列化。
5. 全部成功后才向原目录写入成果，临时目录自动清理。

新增回归覆盖第二包解析失败、第二包摘要失败、manifest生成失败、最后JSON序列化失败、缺少第二包等情况，要求仓库成果写调用为0、所有已有资料SHA及文件清单不变。成功路径检查临时根目录、相对storage_key不漂移、清理临时目录及所有成果字节一致。**此保证针对生成阶段失败；操作系统在最终发布阶段发生磁盘写入错误时，不宣称多文件事务回滚。**

## 3. 同步和记录保护

- main合并提交：`8c12281`。合并时保留#81第11节正式放行原文，同时保留PR #84技术passed结论。
- 原台账第01—09节签核内容、第08/09节固定哈希不变；第11节与main@809d5c8完整原文一致。测试逐项验证。
- 当前汇总、审核清单、交接说明统一为7包466片段已正式放行；R3/R4尚未放行，旧混合包继续隔离。旧日志和快照标注历史时点，不冒充当前状态。
- #79历史放行前报告及原始JSON已恢复为#81合并后的版本，当前分支与main该两文件一致。本轮独立技术验收由王智洋另建报告/JSON，不覆盖旧快照。

## 4. 验证入口及协作边界

执行环境Python 3.10.11；实际测试提交、起止时间、逐条命令和结果见[本轮测试记录](qinghe-main-sync-test-results.json)及[完整日志](qinghe-main-sync-tests.txt)。[交接报告](beta-policy-handoff-validation.json)展示当前正式7包及候选隔离；其中`formal_hits`是blocked候选测试索引的命中数，不能作为正式库整体命中数。正式加载证据使用#81验收脚本和本轮独立证据。

```powershell
python -m knowledge_base.processing.build_qinghe_b8
python -m knowledge_base.processing.build_qinghe_b8 --check
python -m scripts.verify_beta_kb_batch1_release
python -m knowledge_base.processing.check_beta_policy_handoff
python -m scripts.check_beta_blocked_isolation
python -m pytest -p no:cacheprovider knowledge_base/processing/test_qinghe_b8.py knowledge_base/processing/test_qinghe_technical_review.py -q
python -m unittest knowledge_base.processing.test_beta_policy_review knowledge_base.processing.test_qinghe_conversion knowledge_base.processing.test_beta_reextraction knowledge_base.processing.test_policy_review knowledge_base.processing.test_policy_forms_privacy -v
```

王智洋负责的旧放行前脚本及其专项测试，需要精确核对第一批7包466片段，而不能继续断言全局approved/enabled为0；新独立技术复核验收报告/JSON也由他接续。本轮保留其生产代码和测试，不通过删除断言或放宽校验掩盖尚未同步的事项。该部分合并并重跑前，不将PR #84整体标为可最终验收。

本轮实测（实现提交`0b0569e`）：B8/技术复核/暂存构建专项 **41 passed、14 subtests passed**；资料处理/原件重提取/隐私回归 **67/67**，本职责范围共108项单元测试通过。构建、B8只读校验、#81正式放行验收、九包交接与隔离检查均exit 0，63个受保护的原件/候选/正式资料文件与执行前字节一致。

整体PR仍有明确待办：旧`check_beta_kb_prerelease`实测exit 1，报`approved/ directory is unexpectedly non-empty`；其专项测试实测 **3 failed、3 passed、14 subtests passed**（包含一个approved目录子测试失败），原因均是第一批已放行后仍要求approved为空。这些结果完整保留，不计入108项通过数；待王智洋适配精确7包466片段、补独立报告/JSON并重跑后，再统一提交组长最终复审。

继续使用同一分支 `codex/qinghe-technical-review-passed` 和同一PR #84。完成本轮后由组长最终复审，不自行合并、不启用R3/R4。
