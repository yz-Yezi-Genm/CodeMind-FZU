# Beta 学生端浏览器回归用例

基线：main `fd7abc2`（包含 `383e0c1`）；契约：`CodeMind-FZU_Beta_Interface_Spec_V2.1-Final.md` 和 `backend/contracts/models.py`。本文件是测试计划，未标记的项目均为待执行。

## 执行原则

Windows 本机分别记录 Chrome、Edge 的完整版本、代码 SHA、日期、窗口尺寸和服务配置；可选 Firefox。桌面建议 1366×768、1920×1080，窄屏 390×844。保存截图、控制台错误和 Network 中脱敏请求/响应；不得记录密钥。每个用例记录通过、失败、阻塞或未执行以及证据路径。状态结构须先按 V2.1 校验，再检查页面。

契约响应测试可复用 `frontend/tests/student-browser.js` 的请求拦截数据；标记为 Mock。`student-stage2-offline.js` 使用离线测试服务，亦非真实 Qwen。最终验收必须连接真实 FastAPI、真实 Qwen 和正式审核通过资料，分别记录来源与实际环境。

## 用例

| 编号 | 场景与操作 | 预期结果 |
|---|---|---|
| UI-01 | 打开首页和问答页，输入问题 | 页面、输入框和发送按钮正常 |
| UI-02 | Enter 发送、Shift+Enter 换行 | 各自行为正确，正文完整 |
| UI-03 | 延迟响应时多次点击发送 | 显示加载，仅一次请求和回答 |
| UI-04 | 新建对话、刷新、页面切换 | 新建清空当前记录；刷新回到空白新会话，不恢复旧对话；请求中刷新不残留加载状态 |
| ST-01 | answered，包含长答案、多引用 | 正文完整，无截断；依据、引用与响应一致 |
| ST-02 | needs_clarification 后补充问题 | 展示追问，第二次请求携带首次返回的 conversation_id，最终回答正确展示 |
| ST-03 | insufficient_evidence | 说明和 warnings 正确展示，不当作正常回答 |
| CI-01 | 标题、章节定位、原文及学校 URL | 数据与响应一致，链接目标正确 |
| CI-02 | 长标题、多引用；缺少 publisher、published_on、effective_on、locator 等可选元数据；缺失或空 source_url | 合法引用正常展示；source_url 缺失或为空触发 INVALID_RESPONSE；不暴露内部 evidence_id 等标识 |
| CI-03 | example.invalid 夹具引用 | 明确测试资料提示，保留标题和原文，隐藏占位链接 |
| CV-01 | 连续两轮并检查 Network | 首轮 ID 可为 null，后续请求与返回 ID 一致 |
| CV-02 | 连续追问、新建对话后提问、刷新后提问 | 追问继承 ID；新建清空记录且下次传 null；刷新为空白新会话，不继承旧 ID |
| ER-01 | 后端停止、断网、超时 | 明确提示，加载结束，问题保留且可重试 |
| ER-02 | 400 INVALID_REQUEST、429 RATE_LIMITED、500 INTERNAL_ERROR、503 MODEL_UNAVAILABLE / KNOWLEDGE_BASE_UNAVAILABLE / SERVICE_NOT_CONFIGURED、504 MODEL_TIMEOUT | 核对状态码、错误码和页面提示一致；失败保留问题且可重发 |
| ER-03 | 返回不符合契约的数据 | 提示响应异常，不显示伪造的答案 |
| ER-04 | 空字符串、纯空白、4000 字符、超过 4000 字符 | 空和纯空白不发送；4000 字符允许提交；超过 4000 返回 400 / INVALID_REQUEST 并合理提示 |
| ER-05 | 请求中刷新或切换 | 无残留加载或重复回答；记录请求实际结果 |
| CP-01 | Chrome、Edge 桌面和 390px 重复主要流程 | 布局、滚动、按钮和提示可用，无严重溢出 |
| LIVE-01 | 正式资料覆盖的四领域问答 | BLOCKED — 等待正式 approved 资料包放行；记录真实 HTTP、状态、回答、引用及 Qwen 调用证据，不计为失败 |

每次复测注明缺陷编号、修复提交 SHA、浏览器、结果和证据；后端数据错误交接口/业务负责人，展示与交互问题交洪添军。不要修改生产代码掩盖接口问题。
