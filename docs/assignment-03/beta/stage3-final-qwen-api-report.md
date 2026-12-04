# 第三阶段最终真实 Qwen 与后端 API 联调报告

日期：2026-12-04（Asia/Shanghai）
最新 main：`ea30d7c337a0dd7fe83a95bb175c2e6f8a7bbad0`
验证分支：`test/stage3-final-qwen-api`

## 1. 验收结论

真实 FastAPI + 真实 Qwen + AgentWorkflow + BM25 技术链路已通过：

```text
uvicorn TCP HTTP
  -> POST /api/v1/ask
  -> ConversationAgentService
  -> AgentWorkflow
  -> LocalBM25Retriever
  -> S1-S4 业务规则
  -> 真实 qwen-flash
  -> answer + 动态 evidence_id 校验
  -> RetrievedChunk 构造 Citation
  -> AskResponse
```

正式 `knowledge_base/processed/alpha/approved/` 当前仍只有 README、没有正式
DocumentPackage，因此本轮没有执行，也不能宣称“真实模型 + 正式政策资料”的
四领域 E2E 已通过。

## 2. Qwen 配置与运行环境

完整环境记录见
[stage3-final-environment.txt](evidence/stage3-final-environment.txt)。

| 项 | 值 |
| --- | --- |
| Python 3.14.4 | FastAPI 0.163.1、Pydantic 2.14.3、Httpx 0.28.1、Uvicorn 0.54.0 |
| Python 3.10.11 | FastAPI 0.162.5、Pydantic 2.14.4、Httpx 0.28.1、Uvicorn 0.54.0 |
| 模型 | `qwen-flash` |
| Base URL | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| 单次超时 | 28 秒 |
| 最大重试 | 0 |
| API Key | 本地已配置；未进入报告、日志、证据或提交 |

## 3. 最终真实 HTTP 联调

命令：

```powershell
.\.venv\Scripts\python.exe -X utf8 `
  -m scripts.check_stage3_backend_live `
  --live --env-file backend\.env
```

数据：

```text
tests/fixtures/beta_live_synthetic
```

该目录是隔离的合成奖学金资料，来源为 `example.invalid`，不进入正式索引。

完整记录：
[stage3-final-live-results.txt](evidence/stage3-final-live-results.txt)。

| 场景 | HTTP | 结果 |
| --- | ---: | --- |
| Health | 200 | `status=ok` |
| 无效输入 | 400 | `INVALID_REQUEST` |
| 奖学金泛问 | 200 | `needs_clarification`，无引用 |
| 明确材料问题 | 200 | `answered/current_policy`，1 条 Citation |
| 同会话追问 | 200 | `answered/current_policy`，1 条 Citation |
| 新会话相同追问 | 200 | `needs_clarification`，无引用，未继承旧会话 |
| 缺失金额 | 200 | `insufficient_evidence/insufficient_data`，无引用 |

全部含 `request_id` 的响应均断言 `X-Request-ID` 与响应体一致。本次运行中：

```text
normal request_id: c900d92b-90db-4d1a-86f9-167ca3b118db
follow request_id: 5005dd93-820d-4f1c-a471-fe0d80446f8b
```

## 4. 模型调用与 token

本次最终运行真实调用 `qwen-flash` 两次，均为成功响应：

| 对应问答 | 输入 token | 输出 token | 合计 | 调用耗时 |
| --- | ---: | ---: | ---: | ---: |
| 正常材料回答 | 383 | 64 | 447 | 5030 ms |
| 同会话追问 | 389 | 64 | 453 | 1131 ms |

`model_call_records` 中每条模型记录都带对应 API `ask_request_id`，与响应体
`request_id` 和 `X-Request-ID` 一致。

对应审计记录见
[stage3-final-model-call-audit.txt](evidence/stage3-final-model-call-audit.txt)。

两次模型输出分别使用新的动态 evidence ID：

```text
E1-ab7490d76b64425c9a89acd5e4468c1e
E1-43e561afe3be453092ae5b14865975a2
```

证据 ID 未跨请求复用。Citation 的 excerpt 为本次检索片段：

```text
2026年优秀学生综合奖学金申请需提交申请表和成绩单。
```

#72 已有的五轮浏览器联调还记录了提供方请求编号和单次耗时：

| 问答 | 提供方请求编号 | 耗时 |
| --- | --- | ---: |
| 正常回答 | `b08018eb-874a-91f4-9817-f5eec373750a` | 1170 ms |
| 同会话追问 | `89e8303d-bedc-9e3c-8a8b-985969108aed` | 1102 ms |

该历史记录和截图仍保存在
[student-stage3](evidence/student-stage3/README.md)。

## 5. 超时、异常与证据约束

以下失败场景使用 MockTransport/离线测试，不是故意制造的真实服务故障：

- 模型超时映射为 HTTP 504 `MODEL_TIMEOUT`；
- 连接失败或上游 5xx 映射为 HTTP 503 `MODEL_UNAVAILABLE`；
- 限流映射为 HTTP 429 `RATE_LIMITED`；
- 非法 JSON、空答案和异常 envelope 失败关闭；
- 未知、重复、跨轮 evidence ID 失败关闭；
- 合法 ID 搭配编造答案失败关闭；
- 工作流总超时取消底层模型调用。

定向结果：`7 passed, 37 subtests passed`。记录见
[stage3-final-error-tests.txt](evidence/stage3-final-error-tests.txt)。

## 6. 正式资料门禁

`knowledge_base/processed/alpha/approved/` 当前没有正式资料包。9 份候选资料
共 514 个片段仍全部为 `blocked`；其中 9 份虽已登记限定范围
`human_approved=true`，但 retrieval 仍关闭。四领域正式检索命中数均为 0。

验证结果：

- 正式目录缺失/为空时 `/api/v1/ask` 返回 HTTP 503
  `KNOWLEDGE_BASE_UNAVAILABLE`；
- 不读取候选政策作为正式回答证据；
- 未执行真实模型 + 正式政策四领域正向 E2E。

证据：

- [stage3-final-formal-guard.txt](evidence/stage3-final-formal-guard.txt)
- [stage3-final-blocked-isolation.txt](evidence/stage3-final-blocked-isolation.txt)

## 7. 回归结果

| 测试 | 结果 |
| --- | --- |
| Python 3.14.4 全量 | 820 passed, 3 skipped, 4 xfailed, 455 subtests passed |
| Python 3.10.11 全量 | 820 passed, 3 skipped, 4 xfailed, 455 subtests passed |
| Agent/业务规则/Retriever 专项 | 98 tests OK |
| `test_beta_live_script_guards.py` | 5 passed（4 安全门禁 + 1 合成资料） |
| Qwen 异常与 evidence 边界 | 7 passed, 37 subtests |
| 正式知识库 503 门禁 | 2 passed |
| 候选资料隔离 | 9 包、514 片段、0 个可检索 |

完整输出：

- [stage3-final-pytest-py314.txt](evidence/stage3-final-pytest-py314.txt)
- [stage3-final-pytest-py310.txt](evidence/stage3-final-pytest-py310.txt)
- [stage3-final-upstream-integration.txt](evidence/stage3-final-upstream-integration.txt)
- [stage3-final-upstream-integration.json](evidence/stage3-final-upstream-integration.json)
- [stage3-final-guard-tests.txt](evidence/stage3-final-guard-tests.txt)

跳过的 3 项：

1. 需正式审核资料与显式开关的真实 Qwen 验收；
2. `RUN_LIVE_QWEN_TESTS=1` 的正式政策 E2E；
3. 当前 Windows 账户不允许创建符号链接。

4 个 `xfail` 是测试套件既有预期失败，不计入通过，也不影响本次真实 API 结果。

## 8. 已知限制与后续步骤

1. 等待正式资料人工签核并放入 `approved/`，且 `retrieval_status=enabled`；
2. 由吴诗莹配合完成 S1-S4 四领域真实 Qwen 正式资料 E2E；
3. 正式 E2E 必须重新记录请求、模型响应、token、Citation 和来源核验；
4. 在此之前，所有合成资料结果不得表述为正式政策问答验收。
