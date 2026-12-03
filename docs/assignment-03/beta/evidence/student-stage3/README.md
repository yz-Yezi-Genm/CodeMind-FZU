# Beta A9 学生端联调记录

## 2026-12-03 PC 浏览器回归（吴欣键）

基线 `ed22c78`，Windows，Chrome 158.0.8127.37、Edge 158.0.4370.45，1280×720；本次不测试手机视口。两浏览器执行更新的 `student-browser.js`，拦截契约模拟响应，均通过：[Chrome 日志](browser-final-chrome.txt)、[Edge 日志](browser-final-edge.txt)。覆盖三状态、连续追问的会话 ID、七种 HTTP 错误提示及问题保留和重试、引用摘录与定位、点击学校来源链接打开新页面、新建会话及刷新。

空字符串和纯空白不发请求；4000 字符完整提交；输入框 `maxlength=4000` 将 4001 字符限制为 4000，浏览器正常输入不能构造超过 4000 字符的请求，因此 **400 / INVALID_REQUEST 的超长真实 API 路径未在本次验证**。请求中“新建对话”按钮禁用；刷新后回到空会话、按钮恢复。长答案 DOM 全文及桌面无横向溢出断言通过，[截图](browser-final-long-answer.png)经视觉检查，文本可读、输入区可见。来源链接点击检查新页面地址；另以 Chrome 直接访问同一学校 URL 得到 HTTP 200、标题“福州大学”，[访问日志](browser-final-source-link.txt)。示例 Citation 为模拟数据，不表示该校页面支持示例政策内容。

Edge 另直连本机 FastAPI、BM25 和离线模型替身，使用合成资料，六次 HTTP 200，覆盖三种状态与连续会话：[请求及执行日志](browser-final-offline.txt)。这是实际本机 API 请求，但不是 Qwen 或正式资料验收。本机未配置 `backend/.env`，本次未执行真实 Qwen；正式审核资料四领域验收仍待执行。七类错误及刷新等场景使用浏览器拦截模拟，不能当作真实后端异常结果。

## 2026-12-02 浏览器回归补测（吴欣键）

Windows，本次基线 `fd7abc2`（包含 `383e0c1`）；Edge 158.0.4370.45 运行 `student-stage2-offline.js`，直连 FastAPI、BM25 和离线模型替身，使用合成资料。六次 HTTP 200，依次为追问、追问、回答（1 引用）、证据不足、证据不足、证据不足；续问会话 ID 一致，新建会话首轮为 null。实际查询、请求编号、会话及状态见 [离线运行日志](browser-retest-20261202-offline.txt)。该记录不是 Qwen 实测。

Chrome 158.0.8127.37 独立执行 `student-browser.js`，使用请求拦截模拟响应，脚本通过；覆盖三状态、引用、多轮、新建、刷新、错误恢复和 390px 滚动。[Chrome 实际运行日志](browser-retest-20261202-chrome.txt)。11 月 30 日离线截图保留于 [第二阶段证据目录](../browser-regression-20261130/)，不冒充本次截图。

2026-12-03 在同一 `fd7abc2` 基线上使用 Chrome 158.0.8127.37 重新执行补充后的 `student-browser.js`，模拟响应回归通过。七种错误码均已覆盖：400 INVALID_REQUEST、429 RATE_LIMITED、500 INTERNAL_ERROR、503 MODEL_UNAVAILABLE、KNOWLEDGE_BASE_UNAVAILABLE、SERVICE_NOT_CONFIGURED 和 504 MODEL_TIMEOUT；断言对应页面提示、失败后输入保留及可重试。[本次 Chrome 运行日志](browser-retest-20261203-chrome.txt)。该测试使用浏览器请求拦截，不代表真实后端触发这些错误。

以上为 12 月 2 日的待测状态；12 月 3 日补测结果及剩余真实 API 超长路径见上节。正式审核资料与真实 Qwen 的四领域验收另行执行，不将模拟结果计入正式验收。

2026-12-01，洪添军。前后端均使用 `main@8561ba1` 的提交副本，已包含 #61、#67、#64。环境为 Windows NT 10.0.26200.0、Edge 158.0.4370.45、Node.js 24.15.0、npm 11.12.1、Python 3.13.3、TypeScript 5.9.3、Vite 5.4.21。Edge 桌面视口为 1280×720，另外在 390×720 检查长对话滚动。

学生端统一通过 `GET /api/v1/health` 检查连接，通过 `POST /api/v1/ask` 提问。问答请求仅发送 `query` 和 `conversation_id`。首轮传 `null`，续问携带后端返回的会话编号。响应和 `X-Request-ID` 逐次核对。

## 检查结果

| 检查 | 结果 |
| --- | --- |
| `npm.cmd run test:student --prefix frontend` | 9/9 通过。 |
| `npm.cmd run typecheck --prefix frontend` | `tsc --noEmit` 通过。 |
| `npm.cmd run build --prefix frontend` | 通过。Vite 5.4.21 转换 23 个模块并生成生产产物。 |
| Edge 执行 `student-browser.js` | Playwright 拦截 API 并返回契约样例。历史标签、同文提示去重、引用展开与原始链接地址、追问、证据不足、错误恢复、刷新、新建会话及滚动均通过。 |
| Edge 执行 `student-stage2-offline.js` | 直连 FastAPI、AgentWorkflow、BM25 和会话存储。加载 `beta_live_synthetic` 合成奖学金资料，模型使用 `FirstEvidenceLLM`。六次问答请求全部 HTTP 200。 |
| Edge 直连生产入口 `backend.app.alpha:app` | 正式资料目录加载 0 包。健康检查 HTTP 200，问答 HTTP 503、`KNOWLEDGE_BASE_UNAVAILABLE`。页面保留原问题，发送按钮可用，未产生回答卡片。 |

[浏览器和离线后端日志](offline-results.txt) · [正式目录日志](formal-results.txt) · [503 请求记录](approved-503-request.json) · [503 页面截图](approved-503.png)

## 四领域入口验证

| 场景 | 问答结果 | 截图 |
| --- | --- | --- |
| S1 竞赛认定 | 首轮追问作品名称。续问沿用原会话编号，仍返回追问。 | [竞赛追问](s1-offline.png) |
| S2 奖学金 | 材料问题返回 `answered/current_policy` 和 1 条引用。可展开查看标题、定位和摘录，合成来源地址未显示为可点击链接。沿用原会话追问金额，返回 `insufficient_evidence/insufficient_data`，引用为空。 | [奖学金与引用](s2-offline.png) |
| S3 推免 | 从快捷入口提交，合成资料缺少推免政策，返回证据不足。 | [推免入口](s3-offline.png) |
| S4 学院资源 | 从快捷入口提交，合成资料缺少实验室名录，返回证据不足。 | [资源入口](s4-offline.png) |

[六次请求、会话编号和结果](workflow-requests.json)

另用同一 FastAPI 测试实例、合成资料及离线模型连续发送五次请求。结果依次为追问、带引用的材料回答、带引用的续问回答、证据不足、新会话追问，全部 HTTP 200。前四次属于同一会话；新建对话清空旧消息，请求发送 `null`，后端返回不同的会话编号。 [续问截图](scholarship-follow-up-offline.png) · [五次会话与响应](scholarship-conversation-offline.json)

## Edge 直连 FastAPI 与真实 Qwen

复审补证时仍使用 `main@8561ba1` 提交副本。生产入口 `backend.app.alpha:app` 加载隔离的 `beta_live_synthetic` 资料，通过阿里云百炼调用 `qwen-flash`。单次模型调用超时 28 秒，最大重试次数为 0。Edge 1280×720 通过 Vite 代理发出真实 HTTP 请求，浏览器未拦截接口，后端未注入离线模型。本轮在临时测试进程中观察模型 HTTP 调用。计时从发出模型请求到读完响应，只保存服务商、模型、状态、编号和 token 用量。

| 步骤 | 查询 | HTTP 与实际结果 | 截图 |
| --- | --- | --- | --- |
| 首轮 | 我想了解奖学金 | 200，`needs_clarification`，提示明确奖学金类别。 | [追问](live-01-clarification.png) |
| 补充问题 | 2026年优秀学生综合奖学金申请需要提交什么材料？ | 200，`answered/current_policy`，1 条引用，展开后可见摘录和定位。 | [回答与引用](live-02-answer-citation.png) |
| 同会话续问 | 那还需要成绩单吗？ | 200，`answered/current_policy`，回答需要成绩单并展示 1 条引用。 | [连续会话](live-03-follow-up.png) |
| 查询缺失事实 | 2026年优秀学生综合奖学金金额是多少？ | 200，`insufficient_evidence/insufficient_data`，页面说明缺少足够依据，引用为空。 | [证据不足](live-04-insufficient.png) |
| 新建对话 | 那还需要成绩单吗？ | 200，`needs_clarification`，新首轮传 `null`，未沿用前一会话。 | [新会话](live-05-new-conversation.png) |

前四轮响应使用同一会话编号，第二至四轮请求携带该编号。浏览器逐轮保存实际响应头 `X-Request-ID`，并断言它与响应体 `request_id` 一致，结果为 5/5。原响应头和响应体在同一 JSON 条目中。两条引用来自合成资料，页面保留标题、摘录和定位，链接按合成来源规则隐藏。 [五轮请求及响应](live-requests.json) · [Edge 与 FastAPI 实际输出](live-results.txt)

阿里云百炼（DashScope）的 `qwen-flash` 共调用 2 次，均返回 HTTP 200。以下用问答请求编号关联浏览器记录；服务商请求编号、响应编号和用量来自模型响应。

| 对应问答 | 模型调用 | 耗时 | 服务商请求编号 | 输入 / 输出 / 合计 token |
| --- | --- | ---: | --- | ---: |
| 补充问题 | HTTP 200，成功 | 1170 ms | `b08018eb-874a-91f4-9817-f5eec373750a` | 384 / 65 / 449 |
| 同会话续问 | HTTP 200，成功 | 1102 ms | `89e8303d-bedc-9e3c-8a8b-985969108aed` | 389 / 64 / 453 |

其余三轮由后端规则返回追问或证据不足，未产生模型调用。五轮截图、问答 JSON 和日志均来自同一次复审补测。 [脱敏模型调用记录](live-model-calls.jsonl)

## 正式资料验收进度

正式资料目录目前只有 README。待资料审核并开放检索后，用真实 Qwen 从学生端完成 S1—S4 验收，补对应截图与请求记录。S4 正向场景需核对实际返回的历史年度、历史资料标签、引用摘录与定位、正式来源链接。涉及当前招募状态时，按 A4 验收矩阵核对证据不足场景与引用为空。 [A4 验收矩阵](../../a4-acceptance-matrix.md)

## 复现

使用 `main@8561ba1` 的同一提交副本安装前端与后端依赖。离线浏览器回归沿用第二阶段的运行命令和两个脚本，后端快照换为 `8561ba1`。验证正式目录时启动 `backend.app.alpha:app`，将 Vite 的 `/api` 代理指向该实例，保留默认正式目录；在页面发送「2026年优秀学生综合奖学金申请需要提交什么材料？」。 [运行命令及离线入口](../student-stage2/README.md#本地复现)

真实 Qwen 验证时，选用后端报告中的生产入口与隔离合成目录，密钥通过本机运行环境注入。学生端依次发送「我想了解奖学金」、上述材料问题、「那还需要成绩单吗？」「2026年优秀学生综合奖学金金额是多少？」。记录三种状态、续问会话编号、引文和请求编号。点击新建对话后单独发送「那还需要成绩单吗？」，确认新会话发出 `conversation_id: null` 并返回追问。
