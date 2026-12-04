# Beta 第三阶段后端真实运行与 API 联调报告

日期：2026-11-29（Asia/Shanghai）
验证分支：`test/stage3-backend-live-integration`
最新 main：`081eac44e64a1acd64f803efa3d4723557067116`

## 1. 结论摘要

真实 FastAPI、真实 Qwen 和隔离合成资料的端到端链路已跑通：

```text
uvicorn TCP HTTP
  -> POST /api/v1/ask
  -> ConversationAgentService
  -> AgentWorkflow
  -> LocalBM25Retriever
  -> S1-S4 业务规则
  -> 真实 qwen-flash
  -> answer + used_evidence_ids 校验
  -> RetrievedChunk 构造 Citation
  -> AskResponse
```

本轮验证覆盖：

- `/api/v1/health`：HTTP 200；
- 正常回答：HTTP 200、`answered`、`current_policy`、非空 Citation；
- 需要追问：HTTP 200、`needs_clarification`；
- 证据不足：HTTP 200、`insufficient_evidence`、空 Citation；
- 无效输入：HTTP 400、`INVALID_REQUEST`；
- 同一会话连续追问：第二次模型调用成功；
- 不同 `conversation_id`：未继承前一会话的主题和证据；
- 正式 approved 未放行：HTTP 503、`KNOWLEDGE_BASE_UNAVAILABLE`；
- 模型超时、连接失败、限流、非法 JSON、空答案、伪 evidence ID：
  在 MockTransport/离线测试中全部失败关闭。

本轮没有使用正式政策资料做真实模型正向验收，也没有放宽任何审核门禁。

本次基线已包含：

- #58 设计说明：`588c4b2`
- #59 S4 历史实验室公开信息修正：`965dd85`
- #60 Retriever 批次元数据与片段枚举：`4713117`

## 2. 运行环境

完整记录见 [stage3-environment.txt](evidence/stage3-environment.txt)。

| 项 | 值 |
| --- | --- |
| OS | Windows NT 10.0.26300.0 |
| 主测试 Python | 3.14.4 |
| 兼容测试 Python | 3.10.11 |
| Qwen 模型 | `qwen-flash` |
| Qwen Base URL | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| Qwen 单次超时 | 28 秒 |
| Qwen 最大重试 | 0 |
| API Key | 本地已配置；未写入仓库、日志或本报告 |

主要依赖：

```text
Python 3.14.4:
fastapi==0.163.1, starlette==1.10.0, pydantic==2.14.3,
httpx==0.28.1, uvicorn==0.54.0, pytest==9.2.0

Python 3.10.11:
fastapi==0.162.5, starlette==1.7.0, pydantic==2.14.4,
httpx==0.28.1, uvicorn==0.54.0, pytest==9.2.0
```

## 3. 后端启动

基于 README 的实际启动命令：

```powershell
$env:ALPHA_PACKAGE_DIR='tests/fixtures/beta_live_synthetic'
.\.venv\Scripts\python.exe -m uvicorn backend.app.alpha:app `
  --host 127.0.0.1 --port 8765 --env-file backend\.env
```

启动日志：

```text
Loading environment from 'backend/.env'
Started server process
Waiting for application startup.
Application startup complete.
Uvicorn running on http://127.0.0.1:8765
```

运行截图：[stage3-backend-swagger.png](evidence/stage3-backend-swagger.png)

截图来自真实运行中的 uvicorn 的 `/docs` 页面。截图请求本身不触发模型调用。
文件非空且抽样颜色校验有效：
[stage3-screenshot-validation.txt](evidence/stage3-screenshot-validation.txt)。

## 4. Health 与 API 记录

### 4.1 Health

```http
GET /api/v1/health
HTTP/1.1 200 OK
```

```json
{
  "status": "ok",
  "service": "codemind-fzu-api",
  "version": "0.1.0",
  "timestamp": "2026-11-29T12:03:49.366180Z"
}
```

### 4.2 正常回答

请求：

```json
{"query":"2026年优秀学生综合奖学金申请需要提交什么材料？"}
```

结果：HTTP 200、`answered`、`current_policy`、一条 Citation。

模型原始内容：

```json
{"answer":"根据已核验资料，2026年优秀学生综合奖学金申请需提交申请表和成绩单。","used_evidence_ids":["E1-<动态随机ID>"]}
```

Citation 的 excerpt 与合成索引片段完全一致：

```text
2026年优秀学生综合奖学金申请需提交申请表和成绩单。
```

### 4.3 同会话追问

同一 `conversation_id` 接着询问“那还需要成绩单吗？”后再次返回
HTTP 200、`answered`、`current_policy` 和非空 Citation。第二次真实模型
调用使用新的随机 evidence ID，不复用第一次请求的 ID。
最终脚本明确断言两次真实模型调用、追问 Citation 非空，并校验正常回答与
追问的 `status=answered`、`answer_mode=current_policy`。

### 4.4 不同会话隔离

在新的 `conversation_id` 只发送“那还需要成绩单吗？”时返回
`needs_clarification` 和空 Citation，没有继承前一会话的奖学金主题或证据。

### 4.5 需要追问

```json
{"query":"我想了解奖学金"}
```

返回 HTTP 200、`needs_clarification`，询问校级 / 国家 / 院级奖学金类别，
调用模型前即结束。

### 4.6 证据不足

```json
{"query":"2026年优秀学生综合奖学金金额是多少？"}
```

返回 HTTP 200、`insufficient_evidence`、`answer_mode=insufficient_data`、
空 Citation，warning 为 `REQUESTED_FACT_NOT_FOUND`。

### 4.7 无效请求

```json
{"query":""}
```

返回 HTTP 400，错误 code 为 `INVALID_REQUEST`，响应 envelope 含
`request_id`、`error.code`、`error.message`、`error.retryable`。
所有响应和 `X-Request-ID` 一致。

完整响应记录见 [stage3-backend-live.txt](evidence/stage3-backend-live.txt)。
联调脚本未传 `--live` 时以退出码 2 安全结束，见
[stage3-script-guard.txt](evidence/stage3-script-guard.txt)。
即使用户提供 `--env-file`、但没有提供 `--live`，也会在读取环境文件前退出；
自动化记录见 [stage3-live-guard-tests.txt](evidence/stage3-live-guard-tests.txt)。

## 5. 模型与 Citation 安全边界

真实 Qwen 的 `used_evidence_ids` 使用每次请求独立生成的随机命名空间。
本报告中的两次模型调用分别返回：

```text
E1-01a6e5d2c9fd4c2fa0dcaff2a642be62
E1-4e1cadf2bd3b4364b482fda55787d5fc
```

两次 ID 集合不同，未发生跨请求 evidence ID 复用。Citation 只由 Agent
根据本次通过门禁的 `RetrievedChunk` 构造。

以下失败场景来自 MockTransport/离线测试，不是真实 Qwen 返回：

- 超时：HTTP 504 `MODEL_TIMEOUT`；
- 连接失败或上游 5xx：HTTP 503 `MODEL_UNAVAILABLE`；
- 限流：HTTP 429 `RATE_LIMITED`；
- 非法 JSON、空答案、错误 envelope：失败关闭；
- 未知、重复、跨轮 evidence ID：失败关闭；
- 合法 ID 搭配编造文本：失败关闭；
- 工作流总超时取消底层模型请求。

定向结果：`10 passed, 1 warning, 30 subtests passed`。记录见
[stage3-qwen-errors-mock.txt](evidence/stage3-qwen-errors-mock.txt)。

## 6. 正式资料隔离

- `knowledge_base/processed/alpha/approved/` 当前加载 `0` 个资料包；
- 9 份候选资料的 514 个片段仍全部为 `blocked`；
- 7 份候选包即使登记 scoped `human_approved=true`，仍不可检索；
- 四个业务方向正式检索命中数均为 0；
- 正式运行时目录为空时 `/api/v1/ask` 返回 HTTP 503
  `KNOWLEDGE_BASE_UNAVAILABLE`。

证据：

- [stage3-formal-blocked.txt](evidence/stage3-formal-blocked.txt)
- [stage3-blocked-isolation.txt](evidence/stage3-blocked-isolation.txt)

真实模型 + 正式资料的正向验收仍等待最终人工签核和 retrieval 放行。

## 7. 回归结果与已知问题

| 项目 | 结果 |
| --- | --- |
| Python 3.14.4 全量 | 716 passed, 1 failed, 3 skipped, 332 subtests |
| Python 3.10.11 全量 | 716 passed, 1 failed, 3 skipped, 332 subtests |
| 排除单一上游陈旧断言后，Python 3.14.4 | 716 passed, 3 skipped, 1 deselected |
| 排除单一上游陈旧断言后，Python 3.10.11 | 716 passed, 3 skipped, 1 deselected |
| `test_beta_live_script_guards.py` | 新增 env-file 场景后 `5 passed`（4 项安全门禁 + 1 项合成资料检索） |
| Mock 异常与 evidence 边界 | 10 passed, 30 subtests |
| 正式知识库风控 | 2 passed |
| 候选资料隔离 | 9 包 / 514 片段，0 个可检索 |
| Agent/业务规则/Retriever 专项 | 66 执行，65 通过，1 个同类上游断言失败 |

当前唯一全量失败：

```text
tests/test_agent_workflow_qwen.py:2381
test_beta_volunteer_scoring_respects_evidence_and_non_scoring_questions
```

该测试仍断言
`pending-review/beta-2026-11-23/recommendation.json` 的
`human_approved == False`，但 #62 已将该资料的限定范围登记为
`human_approved=True`，同时保持 `retrieval_status=blocked`。
实际运行门禁正确拒绝该资料进入检索，因此这是上游测试断言未随审核登记同步，
不是后端运行接口回归。按模块边界未修改吴诗莹负责的测试。

两份原始失败输出：

- [stage3-pytest-py314.txt](evidence/stage3-pytest-py314.txt)
- [stage3-pytest-py310.txt](evidence/stage3-pytest-py310.txt)
- [stage3-upstream-integration.txt](evidence/stage3-upstream-integration.txt)

排除该项后的完整通过输出：

- [stage3-pytest-passing-py314.txt](evidence/stage3-pytest-passing-py314.txt)
- [stage3-pytest-passing-py310.txt](evidence/stage3-pytest-passing-py310.txt)

### 7.1 上游专项工作区说明

原始专项记录中的 `agent_worktree_changes_included=true` 来自执行器固定字段。
比较其中源码哈希与干净 `081eac4` 后，唯一差异是当时尚未提交的新文件
`scripts/check_stage3_backend_live.py`。AgentWorkflow、业务规则、Retriever、
Runtime、QwenClient 和公共契约文件均与 `081eac4` 一致，因此不影响测试结论。

已在独立的 detached worktree 中从 `081eac4` 重新运行 66 项专项：

- 开始前 `git status --porcelain` 为空；
- 仍然只有同一个旧审核断言失败，其余 65 项通过；
- 运行后只产生执行器自身的 `upstream-integration.json/.txt` 变更，
  没有修改源码或测试。

证据：

- [stage3-upstream-delta.txt](evidence/stage3-upstream-delta.txt)
- [stage3-upstream-clean-state.txt](evidence/stage3-upstream-clean-state.txt)
- [stage3-upstream-clean.txt](evidence/stage3-upstream-clean.txt)
- [stage3-upstream-clean.json](evidence/stage3-upstream-clean.json)

## 8. 日志与后续建议

运行日志：

- [stage3-uvicorn.stdout.log](evidence/stage3-uvicorn.stdout.log)
- [stage3-uvicorn.stderr.log](evidence/stage3-uvicorn.stderr.log)
- [stage3-startup-and-health.txt](evidence/stage3-startup-and-health.txt)

后续建议：

1. 由 #32/#46 负责人将上述候选资料测试断言更新为
   “限定范围 `human_approved=true` 但 `retrieval_status=blocked`”，同时保留
   不进入正式检索的断言；
2. 正式资料完成签核并放行后，使用同一第三阶段联调脚本补做
   “真实 Qwen + 正式资料”的正向验收；
3. 将 `/docs` 截图和本报告纳入最终演示材料。
