# AgentWorkflow 第三阶段证据安全审查报告

验收日期为 2026-11-29，负责人为吴诗莹。基线是 GitHub `main@965dd85`，已包含 #58、#59 和 #60。修复分支为 `fix/beta-agent-evidence-safety`，PR #64 目标为 `main`。本报告包含以 `51d97eb` 为复现基线的第一轮复审回归。

本轮使用合成证据，覆盖 AgentWorkflow、实际 Qwen 适配器、LocalBM25Retriever、正式业务规则与 `/api/v1/ask`。新跑的模型结果来自 `MockTransport` 或测试替身。批准标记只用于触发合成用例的审核门禁。

## 1. 基线缺口与修复

| 编号 | `main@965dd85` 的表现 | 修复与验证 |
| --- | --- | --- |
| D1 | 问奖学金提交材料时，同份适用政策里仅说明评选频次的片段仍可被原文引用并返回 `answered`。 | 对明确询问材料的场景增加后端事实覆盖检查。全部候选缺少材料时在模型调用前拒答。混合候选中只选择不含材料的合法 ID 时，最终答案也被拒绝。 [生成校验](../../../backend/services/agent_generation.py) · [集成回归](../../../tests/test_agent_workflow_qwen.py) |
| D2 | 本地检索结果中，伪造 `document_id`，或保留旧 `chunk_id` 同时换成另一已索引版本的 `version_id/file_id`，在文字和定位相同时仍可生成 Citation。 | 使用 #60 的本地身份计算核对 `document_id/version_id/file_id/chunk_id` 组合。错配片段在分配 evidence ID 前剔除。 [工作流](../../../backend/services/agent_workflow.py) · [集成回归](../../../tests/test_agent_workflow_qwen.py) |
| D3 | 同一记录的竞争版本落到 `top_k` 之外或在生成期间入索引时，通用路径只看排序结果或已选片段。S4-08 的历史分支也曾优先引用元数据截止日，即使同记录另一版本正文与之矛盾。 | 普通证据路径在生成前和生成后核对已审核索引中同一记录的可用版本。S4-08 回答前同样核对竞争版本。#59 的 R3 联系人和 R4 批次继续走各自的枚举与归并门禁。 [工作流](../../../backend/services/agent_workflow.py) · [批次归并](../../../backend/services/agent_public_lab_history.py) |
| D4 | S4-08 可引用未载明截止日、甚至写了另一天的片段来回答元数据日期。当前联系人回答也可能附加未见于所引片段的日期。 | S4-08 只从所引历史原文提取截止日，并与审核元数据和已截止状态核对。当前联系人保留有效期门禁，日期有引用支持时才展示，原文日期与元数据冲突时拒答。 [工作流](../../../backend/services/agent_workflow.py) · [原文日期解析](../../../backend/services/agent_policy_context.py) |
| D5 | 生成内容合法但 Citation 构造抛出类型或校验异常时，被归到 HTTP 200 `UNSUPPORTED_GENERATION`。 | Citation 构造失败走现有 `ServiceContractError`，返回 HTTP 500 `INTERNAL_ERROR`。原始异常详情不进入响应。 [引用构造](../../../backend/services/agent_generation.py) · [异常契约](../../../backend/services/errors.py) |
| D6 | 提示明确允许的空答案与空 ID 列表曾和非法模型结果走同一警告。枚举错误若返回空字典，会被判为正常无资料。 | 规范弃答落到 `NO_ELIGIBLE_EVIDENCE`。格式或证据校验失败仍用 `UNSUPPORTED_GENERATION`。批次枚举要求列表，错型沿用 `PUBLIC_LAB_INDEX_UNAVAILABLE`。 [生成校验](../../../backend/services/agent_generation.py) · [批次枚举](../../../backend/services/agent_public_lab_history.py) |

## 2. Qwen 输出约束

适配器校验供应商响应中的 `choices[0].message.content`，并将非空原文传给工作流。工作流要求 JSON 对象恰有 `answer` 和 `used_evidence_ids` 两个键。最终模式取自通过门禁的证据与后端规则。[Qwen 适配器](../../../backend/services/qwen_client.py) · [V2.1 第十一章](CodeMind-FZU_Beta_Interface_Spec_V2.1-Final.md)

| 用例 | 预期 | 实际 | 代码或测试证据 |
| --- | --- | --- | --- |
| Q1 合法 JSON | HTTP 200 `answered`，Answer 与 Citation 对应当轮片段。 | 通过。真实响应离线回放和 MockTransport 正向均命中原文。 | [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_existing_qwen_adapter_can_supply_verified_extractive_answer`、`test_stage2_real_qwen_response_replays_only_in_its_original_evidence_namespace` |
| Q2 必需字段和类型 | 缺 `answer` 或 ID 字段、数字答案、字符串 ID 容器、非字符串 ID 元素均拒绝。 | 通过。均为 `insufficient_evidence` / `insufficient_data`，警告 `UNSUPPORTED_GENERATION`，空引用。 | [工作流单测](../../../tests/test_agent_workflow.py)，`test_bad_or_fabricated_model_outputs_are_rejected` |
| Q3 非法 JSON 与额外内容 | 自由文本、数组、未闭合 JSON、重复键、代码围栏、尾随文字、自填来源字段均不能进入回答。 | 通过。保持安全回退与空引用。已匹配正文后加新事实也被拒绝。 | [工作流单测](../../../tests/test_agent_workflow.py)，`test_bad_or_fabricated_model_outputs_are_rejected` · [校验黑盒](../../../tests/test_beta_qwen_output.py)，`VerifyAnswerFormatTests`、`test_answer_with_unsupported_extra_text_rejected` |
| Q4 空答案 | 供应商空正文走服务错误。包含空白答案和非空 ID 的非法内层结果被拒。规范弃答走证据不足。 | 通过。分别得到 HTTP 503 `MODEL_UNAVAILABLE`、HTTP 200 `UNSUPPORTED_GENERATION`、HTTP 200 `NO_ELIGIBLE_EVIDENCE`，均无事实性回答。 | [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_invalid_provider_envelope_is_503_with_cors_and_request_id`、`test_qwen_canonical_abstention_is_distinguished_from_invalid_output` · [工作流单测](../../../tests/test_agent_workflow.py)，`test_bad_or_fabricated_model_outputs_are_rejected` |
| Q5 模型覆盖状态 | 未知 `answer_mode`、合法模式字符串、`status=answered` 作为额外键都失败关闭。 | 通过。三种输出均为 `UNSUPPORTED_GENERATION`，状态及引用由后端确定。 | [工作流单测](../../../tests/test_agent_workflow.py)，`test_bad_or_fabricated_model_outputs_are_rejected` |
| Q6 后端门禁 | 追问、缺少所问事实、历史资料不适用于当前等场景不能由 Qwen 放行。 | 通过。真实规则的追问在检索前返回，缺材料或金额走事实门禁，S4-24 在 Qwen 调用前返回证据不足。 | [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_real_rules_clarify_before_retrieval_and_model`、`test_scholarship_materials_reject_an_unrelated_passage_from_the_same_policy`、`test_beta_s4_08_and_24_distinguish_past_closure_from_current_status_over_http` · [工作流单测](../../../tests/test_agent_workflow.py)，`test_requested_amount_without_support_stops_before_generation` |

## 3. Evidence ID 安全

| 用例 | 预期 | 实际 | 代码或测试证据 |
| --- | --- | --- | --- |
| E1 当前合法 ID | 只解析本次通过门禁且发给模型的 ID。 | 通过。合法 ID 和完整引用原文可回答。 | [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_existing_qwen_adapter_can_supply_verified_extractive_answer` |
| E2 伪造或重复 ID | 伪造 `E99`、合法与未知混合、重复 ID 均拒绝。 | 通过。均未返回 Citation。 | [工作流单测](../../../tests/test_agent_workflow.py)，`test_bad_or_fabricated_model_outputs_are_rejected`、`test_duplicate_ids_and_unused_citations_are_rejected` |
| E3 本轮未授权 | 审核或规则过滤掉的片段不分配 ID，以其真实 `chunk_id` 代替证据 ID 也拒绝。 | 通过。提示中只有已授权片段，响应回退并清空引用。 | [工作流单测](../../../tests/test_agent_workflow.py)，`test_model_cannot_select_filtered_or_previous_round_evidence`、`test_mixed_evidence_sends_only_eligible_chunks` |
| E4 上轮复用 | 即使资料、问题或请求对象相同，新调用也拒绝旧 evidence ID。 | 通过。请求对象复用、同会话复用历史真实响应均被拒绝。 | [工作流单测](../../../tests/test_agent_workflow.py)，`test_model_cannot_select_filtered_or_previous_round_evidence` · [离线回放](../../../tests/test_agent_workflow_qwen.py)，`test_stage2_real_qwen_response_replays_only_in_its_original_evidence_namespace` |
| E5 多证据映射 | 答案顺序、ID 和原片段分别对应，顶替或未使用的引用被拒绝。 | 通过。多条 Citation 按选中片段排序，原文、自身 UUID 和来源包含正确映射。 | [工作流单测](../../../tests/test_agent_workflow.py)，`test_citations_follow_selected_subset_and_order`、`test_duplicate_ids_and_unused_citations_are_rejected` · [校验黑盒](../../../tests/test_beta_qwen_output.py)，`test_multiple_evidence_joined_by_newline_passes` |
| E6 同资料版本冲突 | 不采信错配身份。相关竞争版本在排序界限之外或生成中新增也应阻断。 | 通过。故意拼接 UUID 的片段未进入模型。`top_k=1` 下已存在的冲突返回 `POLICY_VERSION_CONFLICT`，生成后发现竞争版本返回 `EVIDENCE_APPROVAL_CHANGED`，全部为空引用。 | [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_local_identity_blocks_cross_version_chunk_and_document_id_mixups`、`test_version_index_checks_beyond_top_k_and_after_generation`、`test_beta_s4_same_record_versions_are_checked_as_one_business_batch` |

## 4. Citation 与答案一致性

| 用例 | 预期 | 实际 | 代码或测试证据 |
| --- | --- | --- | --- |
| C1 可追溯原片段 | Citation 的文档、版本、片段、来源、定位和摘录与实际检索一致。 | 通过。完整原文链路及阶段二回放均与当前索引对照。名录投影引用保留原始片段身份并引用名称子串。 | [工作流单测](../../../tests/test_agent_workflow.py)，`test_answer_uses_exact_retrieval_metadata_and_excerpt` · [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_stage2_real_qwen_response_replays_only_in_its_original_evidence_namespace`、`test_beta_s4_directory_projects_and_deduplicates_original_rows_over_http` |
| C2 片段与问题直接相关 | 合法 ID 引用同一政策中无关的陈述，仍无法回答所问材料。 | 通过。无材料片段时返回 `REQUESTED_FACT_NOT_FOUND` 且跳过模型。有材料片段但模型只选无关片段时返回 `UNSUPPORTED_GENERATION`。 | [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_scholarship_materials_reject_an_unrelated_passage_from_the_same_policy`、`test_materials_question_rejects_a_valid_id_from_the_wrong_passage` |
| C3 编造、超出证据、缺引用 | 合法 ID 搭配扩写、替换金额或日期、删去关键限定不得输出。无 ID 的事实性陈述被拒。部分事实只允许明示部分覆盖。 | 通过。非法事实不输出，引用为空。部分覆盖带 `PARTIAL_EVIDENCE` 且只引用覆盖片段。 | [工作流单测](../../../tests/test_agent_workflow.py)，`test_valid_id_cannot_attach_fabricated_policy_claims`、`test_partial_answer_warns_and_cites_only_the_used_source`、`test_known_amount_without_a_deadline_only_supports_partial_answer` · [校验黑盒](../../../tests/test_beta_qwen_output.py)，`test_date_in_answer_differs_from_evidence_is_rejected` |
| C4 S4-08 历史截止 | 2026 年青禾计划截止日来自已审核历史 R3 原文。日期缺失、冲突或同记录版本冲突时不得答出截止事实。 | 通过。正确原文返回 `answered/historical` 并注明 2026-10-31。缺日期、元数据与正文不一致以及竞争版本三种输入均为空引用，均无 Qwen 调用。 | [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_beta_s4_qinghe_status_uses_r3_notice_and_preserves_personal_scope`、`test_beta_s4_historical_closure_cites_only_a_verified_source_date`、`test_beta_s4_historical_closure_refuses_conflicting_source_versions` |
| C5 S4-24 当前状态 | 同会话存在已截止 R3、没有当前 R3 时，问题「这个实验室现在还招吗」不得引用历史通知。 | 通过。返回 `insufficient_evidence/insufficient_data`，空引用，无 Qwen 调用。 | [A4 验收矩阵](a4-acceptance-matrix.md) · [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_beta_s4_08_and_24_distinguish_past_closure_from_current_status_over_http` |
| C6 历史联系人归并 | B3、B15 不同联系方式时追问年度或批次。B4、B17 相同才合并，每批给对应 Citation，标记历史。B16 指定批次时只引用该批。 | 通过。跨年和同年场景都核对了引用数量、顺序与原文。当前联系人没有引用支持的截止日不展示。 | [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_beta_s4_b3_b4_and_b15_b17_historical_contacts_over_http`、`test_beta_s4_lab_contacts_require_matching_reviewed_r3_and_current_window`、`test_beta_s4_current_contact_does_not_state_an_uncited_deadline` |

## 5. 异常和失败关闭

| 用例 | 预期 | 实际 | 代码或测试证据 |
| --- | --- | --- | --- |
| F1 Qwen 超时 | HTTP 504 `MODEL_TIMEOUT`，统一错误封套。 | 通过。适配器超时与工作流总超时均验证，总超时会取消下游生成。 | [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_adapter_timeout_and_connection_error_keep_backend_mapping`、`test_workflow_total_timeout_cancels_real_adapter_request` |
| F2 非法 JSON | 供应商响应无法解析时返回适配器错误，内层生成 JSON 非法时沿用 V2.1 的安全回退。 | 通过。外层 HTTP 503 `MODEL_UNAVAILABLE`，内层 HTTP 200 `UNSUPPORTED_GENERATION`、空引用。 | [适配器单测](../../../tests/test_qwen_client.py) · [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_invalid_provider_envelope_is_503_with_cors_and_request_id`、`test_qwen_free_text_cannot_bypass_workflow_evidence_verification` |
| F3 模型空内容 | 供应商正文为空或仅空白时应报模型响应错误。 | 通过。HTTP 503 `MODEL_UNAVAILABLE`，`retryable=false`。 | [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_invalid_provider_envelope_is_503_with_cors_and_request_id` |
| F4 evidence ID 失败 | 采用 `UNSUPPORTED_GENERATION`，无 Citation，不泄露模型原始内容。 | 通过。伪造、被过滤、跨轮以及重复 ID 全部拒绝。 | [工作流单测](../../../tests/test_agent_workflow.py)，E2–E4 所列测试 |
| F5 Citation 构造失败 | HTTP 500 `INTERNAL_ERROR`，无 Citation 或原始异常正文。 | 通过。注入构造异常后走错误封套。基线错误归类为 HTTP 200。 | [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_citation_construction_failure_is_an_internal_error` |
| F6 检索为空 | HTTP 200 `insufficient_evidence/insufficient_data`、`NO_ELIGIBLE_EVIDENCE`，不调用 Qwen。 | 通过。空索引和无命中均为空引用。检索抛异常另有 `RETRIEVAL_UNAVAILABLE`。 | [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_empty_index_and_no_match_never_call_qwen` · [工作流单测](../../../tests/test_agent_workflow.py)，`test_retrieval_and_generation_errors_do_not_leak_details` |
| F7 批次枚举不可用 | 沿用 A4 B7，HTTP 200 安全回退但以 `PUBLIC_LAB_INDEX_UNAVAILABLE` 区分真实空索引。 | 通过。方法缺失、方法抛错和错误返回类型均可与合法空列表区分。 | [工作流单测](../../../tests/test_agent_workflow.py)，`test_public_lab_history_reports_insufficient_evidence_without_enumeration` · [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_beta_s4_unavailable_or_empty_enumeration_over_http` |
| F8 多轮污染 | 助手历史不能提供规则槽位或当轮证据。换题后旧事项不得继承，旧响应在本轮需重新验证。 | 通过。助手轮污染、换题、跨轮 ID 和历史 R3 污染均被挡住。 | [工作流单测](../../../tests/test_agent_workflow.py)，`test_assistant_history_cannot_fill_slots_or_supply_policy`、`test_topic_change_and_new_conversation_do_not_inherit_old_details` · [集成测试](../../../tests/test_agent_workflow_qwen.py)，`test_stage2_real_qwen_response_replays_only_in_its_original_evidence_namespace`、`test_beta_s4_08_and_24_distinguish_past_closure_from_current_status_over_http` |

用户可见的证据不足仍按 V2.1 返回业务响应。超时、供应商封套错误和 Citation 构造故障走原有 HTTP 错误封套。内层校验失败与枚举能力异常各有明确的现有警告代码。

## 6. 与赵紫龙的真实 Qwen 交叉核验

| 记录 | 预期与核验结果 | 可核对证据 |
| --- | --- | --- |
| 第二阶段真实正向，2026-11-25 23:03（北京时间） | `qwen-flash` 原始 JSON 及 FastAPI 的 HTTP 200、`answered/current_policy`、引用和请求 ID 均已有记录。使用原始模型正文和原 evidence 命名空间离线回放，状态、答案、来源、文档、版本与定位一致。 | [真实传输记录](evidence/runtime-http-smoke.txt) · [回放测试](../../../tests/test_agent_workflow_qwen.py) |
| 片段身份交叉核对 | 历史记录的 `chunk_id` 为 `9ef3e2cd-8429-5aa4-9e02-3f737e7498ac`。`bad3a94` 将合成文件路径从 `beta_live_approved` 改为 `beta_live_synthetic`。分别用旧路径和现路径重算，得到旧 ID 和 `042316af-6daa-5fde-9aed-c3438d67212b`。回放以当前检索得到的 ID 构造 Citation。 | [第二阶段修订说明](qwen-integration-pr.md) · [本地索引身份](../../../backend/retrieval/local.py) |
| 同会话负向回放 | 同一原始响应在下一轮携带旧 evidence ID 时应失败关闭。实际 HTTP 200 `UNSUPPORTED_GENERATION`，引用为空。 | [回放测试](../../../tests/test_agent_workflow_qwen.py)，`test_stage2_real_qwen_response_replays_only_in_its_original_evidence_namespace` |
| 已归档的安全拒答与异常样本 | 阶段二真实服务路径在未载明金额时返回 HTTP 200 `REQUESTED_FACT_NOT_FOUND`，正式库未放行时返回 HTTP 503 `KNOWLEDGE_BASE_UNAVAILABLE`。超时、非法 JSON 和异常内容档案使用 MockTransport。第三阶段离线回归验证了对应处理。 | [真实传输记录](evidence/runtime-http-smoke.txt) · [阶段二异常样本](evidence/qwen-negative-mock.txt) |
| 第三阶段在线联调 | **待赵紫龙提供本轮真实记录。** 当前环境没有配置 `QWEN_API_KEY`，本轮未发起新的付费模型调用。 | [合成数据在线验收入口](../../../scripts/check_beta_qwen_e2e.py) |

联调交接请使用 `POST /api/v1/ask` 和合成测试库。请赵紫龙提供本 PR 提交号、模型与时间、脱敏的模型输入证据列表及 ID、原始 `choices[0].message.content` 或异常类型、HTTP 状态和请求 ID。正向用合成奖学金材料，负向覆盖超时、空正文与非法内层 JSON。若上游没有自然产生后两类异常，请单独标注 MockTransport 注入。S4-08、S4-24 和历史联系人门禁重点核对 Qwen 调用次数为零。

## 7. 复现命令与范围

在第三阶段工作树使用 Python 3.10.11 执行。下面的相对解释器路径对应当前工作区已有环境。

```powershell
..\python-3.10.11\tools\python.exe -X utf8 -m pytest -q --tb=short tests/test_agent_workflow.py tests/test_agent_workflow_qwen.py tests/test_beta_qwen_output.py tests/test_qwen_client.py tests/test_alpha_e2e.py tests/test_beta_response_contract_validation.py tests/test_agent_workflow_api.py tests/test_beta_live_script_guards.py
..\python-3.10.11\tools\python.exe -X utf8 -m pytest -q --tb=short
```

- 第一轮复审后的专项结果为 **291 通过，2 跳过，332 个子用例通过**。两个跳过项均要求显式启用真实模型和已审核资料。运行保留一项既有 Starlette 弃用提示。
- 首轮交付记录中，全仓 `main@965dd85` 为 **814 通过，2 失败，3 跳过，456 个子用例通过**，首轮提交 `51d97eb` 为 **824 通过，2 失败，3 跳过，467 个子用例通过**。两次全仓运行的失败项一致，分别涉及知识处理预检先读取审核登记表，以及临时测试目录缺少审核登记表。另一个跳过项是 Windows 符号链接权限。本次复审重新执行上述专项命令。 [基线失败测试](../../../knowledge_base/processing/test_beta_reextraction.py)
- 事实覆盖检查基于明确识别的金额、截止时间、提交材料问法以及各业务分支的门禁。对开放式提问，已证明模型输出与引用的选中原文一致，语义相关性还依赖现有检索与业务规则。LocalBM25 的跨版本身份可由 #60 的索引身份计算核对，通用 Retriever Protocol 只提供按 ID 点查。
- 本轮修复与回归收在独立 PR 分支，沿用 V2.1 公共 DTO、字段和状态枚举。第三阶段在线联调保留为待补证据。

## 8. PR #64 第一轮复审回归

| 复审项 | 预期 | 实际与可复现证据 |
| --- | --- | --- |
| R1 材料问法及具体材料 | 「申请材料有哪些」「申请需要准备的材料有哪些」「申请需要提交什么材料」均进入后端事实覆盖。明确要求提交获奖证书、身份证原件，或列出成绩单的材料清单可作为引用。 | HTTP 200 `answered/current_policy`。核对正文和 Citation 摘录为合成原文，模型调用一次。 [HTTP 回归](../../../tests/test_agent_workflow_qwen.py)，`test_material_requirements_and_link_only_notices_over_http` |
| R2 材料负向 | 仅更新申请表下载链接、仅写「详见通知」、带材料标题但只给下载链接、仅说「无需提交」时均不能证明需要提交的材料。候选含真实材料但模型只引用下载说明时也要拒绝。 | 仅有不支持证据时 HTTP 200 `insufficient_evidence/insufficient_data`、`REQUESTED_FACT_NOT_FOUND`、空引用，模型未调用。混合候选返回 `UNSUPPORTED_GENERATION`、空引用。首轮代码对这些输入曾返回 `answered`。 [HTTP 和工作流回归](../../../tests/test_agent_workflow_qwen.py)，`test_material_requirements_and_link_only_notices_over_http`、`test_materials_question_rejects_a_valid_id_from_the_wrong_passage` |
| R3 同一通知有多种用途的日期 | 只采用报名截止日。面试材料提交、面试报名和报名表下载链接的截止日期均不能作为证据。 | 合成通知同时载明 2026-10-31 报名截止与 11-05 面试材料截止时，HTTP 200 `answered/historical` 并引用原片段。仅有其他事项日期时，即使日期同为 10-31，也返回 `REQUESTED_FACT_NOT_FOUND` 和空引用。历史流程与截止时间合问，以及当前联系人答复复用了这项约束。 [HTTP 和工作流回归](../../../tests/test_agent_workflow_qwen.py)，`test_beta_s4_historical_closure_checks_deadline_purpose_over_http`、`test_s4_generation_does_not_use_an_interview_deadline_as_a_registration_deadline`、`test_beta_s4_current_contact_does_not_state_an_uncited_deadline` |
| R4 同一报名事项确有冲突 | 报名截止分别写 10-31 与 10-30 时，不能根据元数据择一。 | HTTP 200 `insufficient_evidence/insufficient_data`、`POLICY_VERSION_CONFLICT`、空引用。 [HTTP 回归](../../../tests/test_agent_workflow_qwen.py)，`test_beta_s4_historical_closure_checks_deadline_purpose_over_http` |
| R5 青禾计划原句式 | 「于10月31日前将报名表电子版（附件2）发送至各实验室联系邮箱」可证明报名截止。 | 将该句式放入合成通知，HTTP 200 `answered/historical`，答 2026-10-31，引用含完整句式。S4-08 和 S4-24 合并回归中，历史问答引用历史原文，当前无有效通知时证据不足且模型未调用。 [HTTP 回归](../../../tests/test_agent_workflow_qwen.py)，`test_beta_s4_historical_closure_checks_deadline_purpose_over_http`、`test_beta_s4_08_and_24_distinguish_past_closure_from_current_status_over_http` |
| R6 竞争版本排除 | 业务规则不适用、`blocked`、尚未生效、尚未发布的竞争版本，在生成前已存在或生成中加入时均不应误拦。R3 应使用竞争版本自己的正文匹配实验室。 | 不适用、阻断和未来版本均保留 `answered` 与原版本 Citation。跨实验室的合成 R3 版本也不阻断。把其正文修正为同一实验室后即返回 `POLICY_VERSION_CONFLICT`。 [工作流回归](../../../tests/test_agent_workflow_qwen.py)，`test_version_check_ignores_ineligible_competitors_before_and_after_generation`、`test_s4_version_check_uses_the_competing_excerpt_for_lab_identity` |
| R7 竞争版本的失败关闭 | 可用的同记录竞争版本仍需阻断，覆盖 `top_k=1` 和生成期间入索引。 | 同一资料的两份可用版本仍返回 `POLICY_VERSION_CONFLICT`，生成期间加入时返回 `EVIDENCE_APPROVAL_CHANGED`，均为空引用。 [工作流回归](../../../tests/test_agent_workflow_qwen.py)，`test_version_index_checks_beyond_top_k_and_after_generation`、`test_beta_s4_historical_closure_refuses_conflicting_source_versions` |

材料匹配要求具体材料项出现在提交、准备等要求或材料清单中。报名截止识别要求原文将日期与报名、招募截止或提交报名表直接关联。未能解析的表达仍按证据不足处理。S4-08 还会将原文解析结果与审核元数据、查询日期核对。 [材料检查](../../../backend/services/agent_generation.py) · [报名日期解析](../../../backend/services/agent_policy_context.py)

首轮把竞争版本的元数据和已选版本正文混用会产生误拒。本轮用竞争版本自己的元数据、片段和定位构建本地索引快照，复用同一套身份、审核、时效和业务规则门禁。同一记录有多个版本都通过门禁时仍保守拒答，因为现有索引的版本号不能证明替代顺序。 [工作流版本检查](../../../backend/services/agent_workflow.py) · [索引快照](../../../backend/services/agent_public_lab_history.py)

S4-07、S4-22/C2、B9 由后续业务 PR 跟进。第三阶段真实 Qwen 在线联调仍由赵紫龙提供记录。

## 9. PR #64 第二轮复审

| 复审项 | 预期 | 实际与代码证据 |
| --- | --- | --- |
| P1 报名截止事实检查 | 识别为报名截止问题后必定加入报名截止检查。「报名截止时间是什么」「报名截止了吗」「报名截止日是什么时候」遇到只有面试材料截止日的当前通知时，均返回证据不足和空引用，且 Qwen 调用为零。 | 三个 HTTP 用例均返回 `insufficient_evidence/insufficient_data`、`REQUESTED_FACT_NOT_FOUND`，模型调用为零。复审前后两种问法会返回 `answered` 并调用模型。 [事实检查](../../../backend/services/agent_generation.py) · [HTTP 回归](../../../tests/test_agent_workflow_qwen.py)，`test_current_registration_deadline_questions_require_a_registration_date_over_http` |
| P2 材料要求 | 接受「申请材料包括：成绩单」「报名材料包括：身份证复印件」「请提交获奖证书」「请提供身份证原件」「请准备个人陈述」。仅有「无需提交」、下载链接更新或「材料详见通知」时证据不足。 | 五种正向表述均返回 `answered/current_policy`，引用与原文一致，各调用模型一次。负向均返回 `REQUESTED_FACT_NOT_FOUND`、空引用，模型未调用。 [材料检查](../../../backend/services/agent_generation.py) · [HTTP 回归](../../../tests/test_agent_workflow_qwen.py)，`test_material_requirements_and_link_only_notices_over_http` |

- Python 3.10.11 专项 **292 通过，2 跳过，341 个子用例通过**。全量 **830 通过，2 失败，3 跳过，495 个子用例通过**。两项失败均已在 PR 基线 `main@965dd85` 复现，对应 §7 已列出的知识处理预检和临时审核登记表用例。本次未引入新的失败。
- 另在最新 `main@081eac4` 独立执行全量，结果为 **813 通过，3 失败，3 跳过，457 个子用例通过**。除上述两项外，旧志愿服务用例仍断言候选资料的 `human_approved` 为 false，#63 已将其改为 true 并继续保持 `retrieval_status=blocked`。这是最新 main 的现有基线差异。
- 批次元数据读取、B22、B23 和 S4-23 的 `current_policy` 验收归独立 S4 业务 PR。#64 等待复审。

## 10. #67 合并后最终回归

2026-11-30，同步已合入 #67 和 A4 v1.5 的 `main@b187d3e`，保留补测提交 `ef608c8`。本次复审补充只修改 HTTP 回归测试。以同一份仅含面试材料截止日期的合成当前通知验证「报名最晚日期是什么？」与原有三个问法。四个子用例均通过，实际返回 HTTP 200、`insufficient_evidence/insufficient_data`、`REQUESTED_FACT_NOT_FOUND`，引用为空，Qwen 调用次数为零。 [回归用例](../../../tests/test_agent_workflow_qwen.py) · [A4 v1.5 矩阵](a4-acceptance-matrix.md)

Windows、Python 3.10.11，运行 §7 的专项和全量命令。最新 main 在独立工作树执行同一全量命令。

| 检出版本 | 范围 | 通过 | 失败 | 跳过 | 通过的子用例 |
| --- | --- | ---: | ---: | ---: | ---: |
| 原 PR 基线 `main@965dd85` | 全量，首轮记录 | 814 | 2 | 3 | 456 |
| 最新基线 `main@b187d3e` | 全量，本轮运行 | 815 | 3 | 3 | 457 |
| 同步后 #64 `b829793` | 专项 | 293 | 1 | 2 | 342 |
| 同步后 #64 `b829793` | 全量 | 831 | 3 | 3 | 497 |

- **原 PR 基线已有两项失败。** `test_failed_preflight_does_not_create_output_directory` 的预检先读审核登记表，`test_regenerated_forged_outputs_cannot_mask_unchanged_xlsx_original` 的临时夹具缺少审核登记表。两个用例在最新 main 和同步后的 #64 均失败。 [知识处理测试](../../../knowledge_base/processing/test_beta_reextraction.py)
- **最新 main 的第三项基线失败。** `test_beta_volunteer_scoring_respects_evidence_and_non_scoring_questions` 仍断言候选包的 `human_approved` 为 `false`。#63 已将该标记更新为 `true`，包仍为 `retrieval_status=blocked`。同步后 #64 的专项与全量均复现了该断言失败。 [工作流测试](../../../tests/test_agent_workflow_qwen.py)
- **本次新增失败为 0。** 最新 main 与同步后 #64 的全量失败用例列表一致。专项跳过两项需显式启用真实模型与已审核资料的测试。全量另跳过一项需要 Windows 符号链接权限的测试。

#69 已归档基于 `main@081eac4` 的第三阶段真实 FastAPI、真实 Qwen 和合成资料验证。该记录可供交叉核验。本次 #64 的最终回归使用离线测试，未对该分支执行新的在线调用。 [第三阶段后端联调报告](stage3-backend-integration-report.md)
