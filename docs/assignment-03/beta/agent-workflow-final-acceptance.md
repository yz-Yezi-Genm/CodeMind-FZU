# AgentWorkflow 最终业务验收记录

吴诗莹于 2026-12-03（北京时间）完成本轮验收。基线为 GitHub `main@ed22c7885a103cf1da5b3a57debb22447f374257`，包含 #73。

本轮用隔离的合成资料、真实 AgentWorkflow、生产业务规则、LocalBM25Retriever 和适配器测试。HTTP 用例通过 FastAPI 和本地模拟模型回包运行，未发起新的真实 Qwen 调用。S1–S3 的所测样例通过。S4 的主要路由、证据和多轮用例有通过记录，A4 仍有五个预期失败。正式资料真实问答验收为 **BLOCKED**。

## 七项验收

| 项目 | 预期 | 实测与对应证据 |
| --- | --- | --- |
| 1. S1–S4 意图与路由 | 竞赛、奖学金、推免和学院资源命中各自规则。缺要素时追问，跨类别证据不进入答案。 | S1 竞赛通过 HTTP 得到带定位的引用，竞赛或作品切换时不继承旧排名。S2 已指明奖项可回答，缺类别时先追问。S3 区分推免推荐资格、准备参考与志愿服务计分，计分概念分别引用。S4 分别选用 R3 招募或联系人、R4 名录或研究方向，B23 隔离通过。S4 个别问法仍有下列遗留问题。 [S1、S2 HTTP 用例](../../../tests/test_alpha_e2e.py:215) · [S3 规则集成](../../../tests/test_agent_workflow_qwen.py:1145) · [S3 计分引用](../../../tests/test_agent_workflow_qwen.py:3241) · [S4 B23](../../../tests/test_agent_workflow_qwen.py:1559) |
| 2. Retriever 与 Agent 证据一致性 | Agent 仅向模型提供经审核、时效及适用范围核验的当前请求证据。 | 四领域 BM25 的方向和元数据断言通过。合规和不合规证据混合时，模型输入仅含通过门禁的片段。正式规则拒绝的检索结果不会调用模型。跨版本身份和生成期间证据撤回的覆盖通过。 [四领域检索](../../../tests/test_beta_retrieval_scenarios.py:38) · [混合证据](../../../tests/test_agent_workflow.py:242) · [BM25 与生产规则](../../../tests/test_agent_workflow_qwen.py:311) |
| 3. Citation 来源 | Citation 由真实检索命中的 `RetrievedChunk` 构造，文档、版本、片段、来源、定位和摘录可核对。 | HTTP 竞赛与奖学金用例核对来源与摘录。单测核对 Citation 与检索字段及选中片段顺序。S4 B23 同时核对实际枚举、Citation 和 R4 模型输入。篡改片段身份或引用正文会被拒。 [字段和顺序](../../../tests/test_agent_workflow.py:209) · [伪造片段测试](../../../tests/test_agent_workflow_qwen.py:364) · [B23](../../../tests/test_agent_workflow_qwen.py:1559) |
| 4. 多轮继承 | 同一会话从相关用户轮次补足既有主题与槽位，当轮明确值优先，换题或歧义时不串用。 | 奖学金「还需要成绩单吗」继承前一轮并返回有效引用。S4 联系人独立继承实验室、年度和批次，本轮问「现在」时不沿用历史年份。B20/B21 合成用例验证同批冲突拒答和跨批追问。 [HTTP T10](../../../tests/test_alpha_e2e.py:431) · [S4 槽位继承](../../../tests/test_agent_workflow_qwen.py:1914) · [A4 B20/B21](../../../tests/test_a4_batch_judgment.py:712) |
| 5. 新会话隔离 | 相同的简短追问在新会话中不能继承旧主题、证据或 Citation。 | T10 在旧会话返回 `answered`，新会话用相同追问返回 `needs_clarification`，得到不同会话 ID。模拟模型仅收到原会话的两次调用。切换主题和跨轮证据 ID 重放门禁也通过。 [HTTP T10](../../../tests/test_alpha_e2e.py:431) · [换题和新会话](../../../tests/test_agent_workflow.py:575) · [跨轮 evidence ID](../../../tests/test_agent_workflow.py:362) |
| 6. 证据不足 | 无合规片段、仅有过期通知或缺少所问事实时返回 `insufficient_evidence/insufficient_data`、空引用，业务门禁前置拒答时不调用模型。 | 空索引、历史通知不能证明当前招募，以及四种报名截止问法只有面试日期时的拒答回归均通过。B22 合格版本所确认批次冲突时返回 `POLICY_VERSION_CONFLICT`，无引用和模型调用。 [空索引](../../../tests/test_agent_workflow_qwen.py:303) · [B22](../../../tests/test_agent_workflow_qwen.py:1503) · [报名截止拒答](../../../tests/test_agent_workflow_qwen.py:2508) · [S4-24](../../../tests/test_a4_batch_judgment.py:1021) |
| 7. 伪造 ID 与非法 JSON | 拦截未知、重复、跨请求或未授权 ID，以及非法 JSON、空值、字段错型和无证据扩写。 | 伪造 ID 与内层 JSON 校验失败时返回证据不足、空引用。供应商外层封套不合法或正文为空走 HTTP 503。严格 JSON、事实与原文约束、跨轮 ID 重放和 Citation 构造失败回归均通过。 [工作流负例](../../../tests/test_agent_workflow.py:283) · [HTTP 伪造 ID](../../../tests/test_alpha_e2e.py:370) · [模型输出合同](../../../tests/test_beta_qwen_output.py) · [外层封套与 Citation 错误](../../../tests/test_agent_workflow_qwen.py:98) |

## 测试统计

Windows、Python 3.10.11。两项真实模型测试通过环境开关保持跳过。仓库全量另有一项因当前 Windows 账户没有创建符号链接的权限而跳过。专项和全量覆盖范围有交集。

| 范围 | 通过 | 失败 | 预期失败 | 跳过 | 通过的子用例 |
| --- | ---: | ---: | ---: | ---: | ---: |
| AgentWorkflow、业务规则、检索、HTTP、模型和 A4 专项 | 652 | 2 | 5 | 2 | 438 |
| 仓库全量 | 916 | 2 | 5 | 3 | 577 |
| A4 独立重跑 | 60 | 0 | 5 | 0 | — |

## 遗留问题

| 范围 | 最新 main 实测 | 后续复核 |
| --- | --- | --- |
| 两项全量失败 | `test_beta_s4_verified_team_needs_matching_reviewed_recruitment_evidence` 和 `test_beta_volunteer_scoring_respects_evidence_and_non_scoring_questions` 均断言候选包 `human_approved is False`，当前候选包为 `true`、`retrieval_status=blocked`。用例在旧断言处终止，后续分支没有跑完。 | 测试维护时把限定范围签核和检索放行分别断言，保留候选包隔离覆盖。 [S4 失败断言](../../../tests/test_agent_workflow_qwen.py:3115) · [S3 失败断言](../../../tests/test_agent_workflow_qwen.py:3446) |
| S4-08 · D-A4-13 | 合成正向验收中，「2026 年青禾计划报名截止了吗」返回证据不足。目标是 `answered/historical`，答 2026-10-31 并给引用。另一组截止相关的工作流用例通过，A4 这个合成场景仍未达标。 | 保留预期失败记录，单独排查该测试资料和路由。 [S4-08 用例](../../../tests/test_a4_batch_judgment.py:1046) |
| B8 · D-A4-01 | 全角「ＥＤＡ 实验室」的研究方向查询返回证据不足。 | 验证全角输入归一化后可正确选择实验室及批次。 [B8 用例](../../../tests/test_a4_batch_judgment.py:435) |
| B24-a · D-A4-07 | 仅提供适用届别「2027 届」时，历史名录显示 2027 年，目标批次年为 2026。 | 核对批次年换算和原文届别保留。 [B24-a 用例](../../../tests/test_a4_batch_judgment.py:901) |
| B25-a/b · D-A4-08 | 枚举与展示数量的合成结果分别为 24/20 和 5/5，统计句与验收要求不一致。 | 按 A4 固定句式复验，并保留 N 为完整枚举数、K 为展示数的核对。 [B25 用例](../../../tests/test_a4_batch_judgment.py:933) |
| 正式资料真实问答 | 默认正式目录仅有 README。以实际 loader 核对得到 **0 个已加载包、0 个已索引片段**。Beta 主候选和青禾拆分清单均为 `enabled_packages=0`。S4-17 的 R1 通知目录前置也未满足。 | 正式资源获批放行后，用真实模型和正式语料重跑。仓库已有的真实 Qwen 联调使用的是合成语料。 [S4-17 用例](../../../tests/test_a4_batch_judgment.py:994) · [历史真实模型联调](stage3-backend-integration-report.md) |

## 复现

在仓库根目录用 Python 3.10.11 执行。先关闭两个在线验收开关。

```powershell
$env:ALPHA_LIVE_QWEN_TEST = '0'
$env:RUN_LIVE_QWEN_TESTS = '0'
python -X utf8 -m pytest -q -rs --tb=short
python -X utf8 -m pytest -q -rs --tb=short tests/test_agent_workflow.py tests/test_agent_workflow_api.py tests/test_agent_workflow_qwen.py tests/test_alpha_business_rules.py tests/test_alpha_e2e.py tests/test_beta_retrieval_scenarios.py tests/test_local_retrieval.py tests/test_beta_qwen_output.py tests/test_qwen_client.py tests/test_beta_response_contract_validation.py tests/test_beta_live_script_guards.py tests/test_a4_batch_judgment.py
python -X utf8 -m pytest -q -rxX --tb=short tests/test_a4_batch_judgment.py
```
