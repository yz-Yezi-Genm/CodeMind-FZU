# PR #84 最终main同步与验收

日期：2026-12-04。同步main基线为`2e4d532`，已纳入#83学生端浏览器验收、#85后端真实模型/API验收及#86 U6来源年份修正。合并提交`d0fb099`保留原有实现；本轮只补齐九包BM25内存演练的Rank #1硬断言、对应回归及当前文档/测试证据。

## 1. 已完成范围

- 丁晓炜：独立技术复核记录、固定复核包SHA与稳定摘要、两包暂存生成并全部校验/序列化后发布、生成失败不修改已有成果测试、原签核及历史资料保护。
- 王智洋：第一批正式7包466片段精确适配、R3/R4有效passed与pending区分、复核记录异常失败关闭、正式加载验证、旧青禾隔离和独立技术验收报告/JSON，已由6541053完成。
- 最新收尾：九包每个代表性查询均要求`rank == 1`；目标仍在Top-5但排第2也拒绝通过。测试对9个目标分别模拟Rank #2，保留实际7包正式检索结果，验证硬断言生效。报告增加`packages_retrieved_at_rank1`，与9/9 Rank #1统计一致。

旧main@809d5c8轮次的脚本失败和待办仅保留在带历史标签的日志中，不属于当前未完成事项。#79原始历史报告与JSON仍保持main版本，不覆盖；#84独立技术验收见[当前报告](qinghe-technical-review-prerelease-report.md)。

## 2. 当前状态及保护

正式approved库精确7包466片段、enabled=7，仅S1/S2/S3；pending-review九个候选原件仍blocked。青禾R3/R4各24片段、技术passed、human_approved=true，尚未获正式放行授权；R3 expired、2026-10-31截止，R4 historical，scope限制不变。S4正式检索和枚举均0。旧35片段混合包false/blocked、不加载。

原始签核第01—09节、第08/09节固定哈希、第11节正式放行记录、两包及manifest、独立技术复核记录、原件、映射和正式7包均保持不变。本轮同步不代表重新核验政策内容或授权S4。

## 3. 本轮验证及复现

使用Python 3.10.11。实际测试提交、完整main SHA、起止时间、命令退出码及通过/失败/跳过计数见[结构化测试结果](qinghe-final-sync-test-results.json)，完整输出见[测试日志](qinghe-final-sync-tests.txt)。只读放行前验收的UTF-8/LF输出写入独立[JSON证据](evidence/qinghe-technical-review-prerelease-2026-12-04.json)，不覆盖#79快照。

```powershell
python -m knowledge_base.processing.build_qinghe_b8
python -m knowledge_base.processing.build_qinghe_b8 --check
python -m scripts.verify_beta_kb_batch1_release
python -m scripts.check_beta_kb_prerelease
python -m knowledge_base.processing.check_beta_policy_handoff
python -m scripts.check_beta_blocked_isolation
python -m pytest -p no:cacheprovider tests/test_beta_kb_prerelease.py knowledge_base/processing/test_qinghe_b8.py knowledge_base/processing/test_qinghe_technical_review.py -q
python -m unittest knowledge_base.processing.test_beta_policy_review knowledge_base.processing.test_qinghe_conversion knowledge_base.processing.test_beta_reextraction knowledge_base.processing.test_policy_review knowledge_base.processing.test_policy_forms_privacy -v
python -m pytest -p no:cacheprovider tests/test_local_retrieval.py tests/test_alpha_corpus.py tests/test_beta_retrieval_scenarios.py tests/test_a4_batch_judgment.py tests/test_agent_workflow_qwen.py -q
```

最后一组回归覆盖检索与#86修改的来源年份/U6工作流，不进行新的真实Qwen调用。#83浏览器与#85真实模型/API已有证据随main保留，本轮不将历史验收当作新执行。

本轮实现测试提交`6ff13f30b44928b7a7da34dd0bea2ea3a0ee75b4`，Python 3.10.11。以上命令全部exit 0：联合资料专项 **48 passed、36 subtests passed**，资料处理/原件重提取/隐私回归 **67/67**，检索与U6工作流回归 **238 passed、1 skipped、4 xfailed、1 warning，307 subtests passed**；本轮共 **353 passed、0 failed、1 skipped、4 xfailed、1 warning**，子测试另计343项通过。9包代表性查询全部Rank #1，63个受保护资料文件执行前后字节一致；当前两侧实现待办为0，组长最终技术复审已通过；本轮仅依据原日志修正统计，未修改代码或重新执行测试。历史轮次计数不与本轮相加。

## 4. 提交边界

继续使用同一分支和PR #84；组长已同意合并，本轮完成统计修正后转为Ready for review，由组长执行合并。没有自行合并、追加正式放行、启用R3/R4或修改公共契约。
