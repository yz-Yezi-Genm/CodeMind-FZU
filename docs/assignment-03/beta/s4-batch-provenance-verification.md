# S4 批次来源与当前招募验收记录

PR #68 已通过合并提交同步 `main@d18dfd8`，包含 #66、#64 和 A4 v1.5。本文记录 B22、B23 与 S4-23 的合成资料验证。B22 的正式验收仍待 A4 负责人复审、正式字段填报及组长签核。

## 字段接入

字段规范已冻结，以下字段均位于 `temporal_notes`。

- `资料批次` 只存批次名称，例如「第二批」。适用年度继续由现有年度字段判定。
- `资料批次_human_approved` 是字段级审核标记。它和文档级 `human_approved` 都必须严格为布尔值 `true`。
- `资料批次_来源` 是包含 `original_file_key` 和 `original_locator` 的对象。两项必须非空，并与同一资料版本中已通过证据门禁的索引片段的原件定位完全对应。

丁晓炜负责原始资料核验和填报，组长负责签核。 [A4 v1.5 批次规则](resource-navigation-design.md)

原文有唯一批次时，批次筛选和归并均使用原文批次。经核验的元数据与之冲突时，输出 `BATCH_METADATA_CONFLICT`，并记录请求 ID 和版本 ID 供修正。冲突的元数据值不能用于生成业务批次、筛选和归并。先检查同一记录的相关合格版本是否一致，再筛选用户指定的批次。原文自身有互相矛盾的批次，或同一记录的两个合格版本所确认的批次不同，均返回 `insufficient_evidence/insufficient_data`、`POLICY_VERSION_CONFLICT` 与空引用，进入人工复核。

## 测试结果

| 场景 | 预期 | 实测和代码证据 |
| --- | --- | --- |
| B22 有效字段 | 原文没有批次时，以复核通过的字段区分同年度第一批与第二批。 | HTTP 先追问批次，再根据用户指定第二批返回该批历史联系人，Citation 含原表定位。[`test_beta_s4_b22_valid_invalid_and_conflicting_batch_metadata_over_http`](../../../tests/test_agent_workflow_qwen.py) |
| B22 不合格字段 | 文档未审核、字段审核错型、来源缺失、原件或定位错配、批次字段混入年度，均不得凭该字段命中指定批次。 | 各子用例返回证据不足和空引用。[`test_beta_s4_b22_valid_invalid_and_conflicting_batch_metadata_over_http`](../../../tests/test_agent_workflow_qwen.py) |
| B22 原文与元数据冲突 | 采用原文批次，输出警告并记录日志。元数据批次不出现在候选中，也无法用来命中资料。 | 原文第二批仍能作答并产生 `BATCH_METADATA_CONFLICT` 和日志。追问只列第一、第二批。单独问冲突元数据所写的第三批时证据不足且引用为空。原文自身同时标注第二、第三批时返回 `POLICY_VERSION_CONFLICT`、空引用。[`test_beta_s4_b22_valid_invalid_and_conflicting_batch_metadata_over_http`](../../../tests/test_agent_workflow_qwen.py) |
| B22 同记录跨版本批次冲突 | 两个合格版本原文相同且未写批次，经双重审核和同版本原件定位核验的元数据分别为第一、第二批。即使用户指定第三批，也应拒答且无 Qwen 调用。 | `top_k=1` 时仍枚举到两个版本。未指定批次、指定第一批、第二批或第三批的四个子用例均返回 `insufficient_evidence/insufficient_data`、`POLICY_VERSION_CONFLICT`、空引用，无追问及 Qwen 调用。[`test_beta_s4_b22_conflicting_reviewed_batches_across_versions_fail_closed_over_http`](../../../tests/test_agent_workflow_qwen.py) |
| B23 实际问句类别隔离 | 联系人问句只枚举和引用 R3，研究方向问句只枚举和引用 R4，模型只接收研究方向的 R4 片段。 | 两种问句的枚举类别、Citation 和生成输入均符合预期。业务批次身份归一化由 #65 的 B5② 验收。[`test_beta_s4_b23_keeps_query_categories_isolated`](../../../tests/test_agent_workflow_qwen.py) |
| S4-23 当前接收 | 有适用的已审核当前 R3 时，当前接收条件返回 `answered/current_policy`。 | HTTP 返回预期模式，Citation 摘录为当前 R3 原文。[`test_beta_s4_current_recruitment_respects_applicability`](../../../tests/test_agent_workflow_qwen.py) |

## 主线同步

`agent_public_lab_history.py` 和 `test_agent_workflow_qwen.py` 自动合并。`agent_workflow.py` 在无证据返回处有一处文本冲突，保留 #68 的批次警告传递和 #64 在非 S4 批次枚举路径上的竞争版本检查。比对同步后的差异，#64 的索引身份复核、当前请求证据 ID 约束、生成前后证据检查、答案校验和 Citation 构造均继续使用 main 中的实现。

同步 #66 时使用 `git merge --no-commit --no-ff origin/main`。两个文件出现文本冲突。

- `agent_workflow.py` 保留 #66 的实验室身份过滤、`scope.lab_recruitment`、个人报名问句识别和多报名批次返回 `LAB_RECRUITMENT_BATCH_AMBIGUOUS` 的路径。联系人、报名和研究方向分支继续传递 #68 的批次元数据警告。版本一致性检查仍先于指定批次筛选。
- `test_agent_workflow_qwen.py` 合并两边的导入。#66 的报名、别名和跨实验室引用用例与 #68 的 B22、B23、S4-23 用例均保留。

## 回归统计

2026-12-01 使用 Windows、Python 3.10.11 执行。全量通过 `python -X utf8 -m pytest -q --tb=short` 在两个独立工作树运行。

| 测试范围 | 通过 | 失败 | 跳过 | 通过的子用例 |
| --- | ---: | ---: | ---: | ---: |
| #68 B22 定向 | 2 | 0 | 0 | 10 |
| #68 B23 定向 | 1 | 0 | 0 | 2 |
| #68 `test_agent_workflow_qwen.py -k beta_s4` | 57 | 0 | 0 | 167 |
| #68 `test_agent_workflow.py` | 62 | 0 | 0 | 108 |
| `main@d18dfd8` 全量 | 847 | 3 | 3 | 568 |
| 同步 #66 后的 #68 全量 | 850 | 3 | 3 | 580 |

两项定向测试分别用 `pytest tests/test_agent_workflow_qwen.py -k b22` 和 `-k b23` 运行。新增第三批用例在 `95b2769` 的实现上复现了 `NO_ELIGIBLE_EVIDENCE`，调整检查顺序后返回预期的 `POLICY_VERSION_CONFLICT`。

全量失败用例列表完全一致，本次新增失败为 0。两项知识处理测试分别因预检先读取审核登记表、临时夹具缺少审核登记表而失败。志愿服务用例仍断言 `human_approved=false`，#63 已更新该标记，资料仍保持 `retrieval_status=blocked`。 [#64 基线说明](agent-workflow-evidence-audit-stage3.md)
