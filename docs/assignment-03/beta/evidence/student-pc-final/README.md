# 学生端 PC Web 双浏览器验收

2026 年 12 月 4 日在 Windows 11 上，以 `main@ea30d7c337a0dd7fe83a95bb175c2e6f8a7bbad0` 的干净源码副本复测。该版本包含 #71（`7ad1ecb94003`）。Playwright 驱动本机 Chrome 158.0.8127.89 和 Edge 158.0.4370.45。默认视口为 1280×720，长对话另测 1440×900。两款浏览器均通过下列检查。

| 检查 | 操作与观察 |
|---|---|
| 登录与首页 | 登录后进入工作台，四个场景入口填入对应问题。 |
| 输入与加载 | 空白输入不发送，4001 字输入限制为 4000 字，4000 字完整提交。Shift+Enter 换行，Enter 或按钮发送。响应等待期间显示加载状态，重复按 Enter 仅发送一次。 |
| 长回答与连续会话 | 消息区显示 36 段长回答。两个桌面尺寸下页面和消息区均无横向溢出，上翻和滚到底部时输入框位置稳定。追问和补充问题复用同一会话编号。 |
| Citation | 展开后显示原文定位和摘录。点击测试响应提供的福州大学官网链接，新标签页加载成功。合成资料的占位来源不提供跳转。 |
| 异常与重试 | 400、429、500、503、504 均显示对应中文提示，保留原问题，发送按钮恢复。503 分别覆盖模型不可用、资料服务不可用、服务尚未就绪。模拟接口恢复后，重试沿用原会话。 |
| 刷新与新建 | 新建或刷新后首问发送空会话编号，刷新保留登录状态。请求中刷新后发送按钮恢复、消息区清空。 |

## 浏览器证据

| 浏览器 | Playwright 操作日志 | 实际 HTTP 请求、交互结果与截图索引 | 截图 |
|---|---|---|---|
| Chrome | [playwright.log](chrome/playwright.log) | [results.json](chrome/results.json) | [23 张 PNG](chrome/) |
| Edge | [playwright.log](msedge/playwright.log) | [results.json](msedge/results.json) | [23 张 PNG](msedge/) |

每份 JSON 的 `cases.fastapi` 含 6 次实际 `POST /api/v1/ask`，按发送顺序记录问题、HTTP 状态、请求携带与响应返回的会话编号、响应体 `request_id`、响应头 `X-Request-ID`、业务状态和引用数。两个浏览器共 12 次 HTTP 200，12 对请求编号逐条相符。每个浏览器分别覆盖竞赛追问两轮、奖学金正常回答及证据不足两轮、推免与学院资源各一轮。每组 6 次请求形成 4 个独立会话。

## 异常页面证据

| 模拟响应 | Chrome | Edge |
|---|---|---|
| 400 `INVALID_REQUEST` | [页面](chrome/error-400-INVALID_REQUEST.png) | [页面](msedge/error-400-INVALID_REQUEST.png) |
| 429 `RATE_LIMITED` | [页面](chrome/error-429-RATE_LIMITED.png) | [页面](msedge/error-429-RATE_LIMITED.png) |
| 500 `INTERNAL_ERROR` | [页面](chrome/error-500-INTERNAL_ERROR.png) | [页面](msedge/error-500-INTERNAL_ERROR.png) |
| 503 `MODEL_UNAVAILABLE` | [页面](chrome/error-503-MODEL_UNAVAILABLE.png) | [页面](msedge/error-503-MODEL_UNAVAILABLE.png) |
| 503 `KNOWLEDGE_BASE_UNAVAILABLE` | [页面](chrome/error-503-KNOWLEDGE_BASE_UNAVAILABLE.png) | [页面](msedge/error-503-KNOWLEDGE_BASE_UNAVAILABLE.png) |
| 503 `SERVICE_NOT_CONFIGURED` | [页面](chrome/error-503-SERVICE_NOT_CONFIGURED.png) | [页面](msedge/error-503-SERVICE_NOT_CONFIGURED.png) |
| 504 `MODEL_TIMEOUT` | [页面](chrome/error-504-MODEL_TIMEOUT.png) | [页面](msedge/error-504-MODEL_TIMEOUT.png) |

## 测试边界与复核方式

本轮页面回归使用仓库的 `frontend/tests/student-browser.js`，以 Playwright 路由拦截提供确定的加载、错误和长回答样例。点击 Citation 后，浏览器实际访问样例指定的福州大学官网。五种 HTTP 错误均为模拟响应。

本地 HTTP 联调另开浏览器上下文，Vite 将请求代理至 FastAPI 测试入口 `frontend.tests.stage2_offline_app:app`，运行 `frontend/tests/student-stage2-offline.js`。资料来自 `tests/fixtures/beta_live_synthetic`，模型使用离线替身 `FirstEvidenceLLM`。本轮结论仅覆盖 PC Web 操作和本地接口集成，真实 Qwen 与正式政策资料验收另行记录。各浏览器截图及日志来自本次复测。
