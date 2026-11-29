# S4 批次来源与当前招募验收记录

本分支基于 `main@081eac4`，实现 B22、B23 业务层及 S4-23 当前接收条件的模式。使用合成资料完成本地验证，B22 等待 A4 负责人复审、正式字段填报及组长签核。

## 字段接入

`temporal_notes["资料批次"]` 只存批次名，例如「第二批」。年度继续由已有适用年度字段判定。文档级 `human_approved` 和字段级 `资料批次_human_approved` 都必须严格为布尔值 `true`。

本实现将来源对象放在 `temporal_notes["资料批次_来源"]`，键名采用 `original_file_key` 和 `original_locator`。两个值都必须非空，并与当前版本已通过证据门禁的索引片段的原件定位完全对应。批次元数据的来源对象与字段名交由丁晓炜、王智洋对接确认。原始资料由丁晓炜核验、填报，组长签核。

原文的唯一批次优先。经核验的元数据与之不一致时，输出 `BATCH_METADATA_CONFLICT` 并按版本 ID、请求 ID 记录日志，以供修正。元数据不会产生额外业务批次。原文内部矛盾时返回 `insufficient_evidence/insufficient_data`、`POLICY_VERSION_CONFLICT` 与空引用，需人工复核。

## 测试结果

| 场景 | 预期 | 实测和代码证据 |
| --- | --- | --- |
| B22 有效字段 | 原文没有批次时，以复核通过的字段区分同年度第一批与第二批。 | HTTP 先追问批次，再根据用户指定第二批返回该批历史联系人，Citation 含原表定位。[`test_beta_s4_b22_valid_invalid_and_conflicting_batch_metadata_over_http`](../../../tests/test_agent_workflow_qwen.py) |
| B22 不合格字段 | 文档未审核、字段审核错型、来源缺失、原件或定位错配、批次字段混入年度，均不得凭该字段命中指定批次。 | 各子用例返回证据不足和空引用。[`test_beta_s4_b22_valid_invalid_and_conflicting_batch_metadata_over_http`](../../../tests/test_agent_workflow_qwen.py) |
| B22 批次冲突 | 原文与元数据冲突时保留原文并记录警告。原文自身冲突时拒答。 | 第一种仍回答原文第二批并产生 `BATCH_METADATA_CONFLICT` 和日志。第二种返回 `POLICY_VERSION_CONFLICT`、空引用。[`test_beta_s4_b22_valid_invalid_and_conflicting_batch_metadata_over_http`](../../../tests/test_agent_workflow_qwen.py) |
| B23 批次身份与类别隔离 | 同年度 R3、R4 得到同一业务批次身份。联系人问句只枚举 R3，研究问句只枚举 R4。 | 两类独立枚举都得到 `PublicLabBatch(2026, None)`。实际问句的枚举类别、Citation 身份和生成输入均符合预期。[`test_beta_s4_b23_shares_batch_identity_and_keeps_query_categories_isolated`](../../../tests/test_agent_workflow_qwen.py) |
| S4-23 当前接收 | 有适用的已审核当前 R3 时，当前接收条件返回 `answered/current_policy`。 | HTTP 返回预期模式，Citation 摘录为当前 R3 原文。[`test_beta_s4_current_recruitment_respects_applicability`](../../../tests/test_agent_workflow_qwen.py) |

Python 3.10.11 定向回归 6 项通过，10 个子用例通过。扩展回归 440 项通过，303 个子用例通过，1 项跳过，1 项失败。失败项 `test_beta_volunteer_scoring_respects_evidence_and_non_scoring_questions` 已在 `main@081eac4` 复现，旧断言与 #63 的限定范围人工审核标记不同。
