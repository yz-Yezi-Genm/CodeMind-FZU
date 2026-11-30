# 学生端第二阶段浏览器回归

日期：2026-11-30；Windows；代码基线 `30d26b9`（包含 #61）。Chrome 158.0.8127.37、Edge 158.0.4370.45；Node 24.21.0。使用现有 Playwright CLI 脚本，桌面 1280×720 和窄屏 390×720。以下结果属于本次执行，非真实 Qwen 或正式政策验收。

| 测试 | 实际结果 | 数据与边界 |
|---|---|---|
| `frontend/tests/student-browser.js`：Chrome、Edge | 两个浏览器均返回脚本通过 | 请求拦截的契约样例；覆盖三状态、快捷入口、Enter / Shift+Enter、加载防重复、引用、连续会话、新建、刷新、断网、400/429/500/503/504、畸形响应和窄屏滚动 |
| `frontend/tests/student-stage2-offline.js`：Edge | 六次 HTTP 200，三状态均出现；首轮 null，追问沿用响应会话 ID，新会话首轮 null | Vite 直连本机 FastAPI、Agent 和 BM25；`FirstEvidenceLLM` 离线替身和合成资料，不是 Qwen |
| `npm run test:student` | 9 项通过，0 失败 | 前端 API 单元测试 |
| `npm run build` | TypeScript 检查和 Vite 构建通过 | 23 个模块 |

离线测试：S1 两次 `needs_clarification`；S2 `answered`（一条引用）后 `insufficient_evidence`；S3、S4 为 `insufficient_evidence`。页面对比后端正文、引用标题、摘录和定位；合成 `example.invalid` 不生成链接。截图：[S1](evidence/browser-regression-20261130/s1-offline.png)、[S2](evidence/browser-regression-20261130/s2-offline.png)、[S3](evidence/browser-regression-20261130/s3-offline.png)、[S4](evidence/browser-regression-20261130/s4-offline.png)。这些截图均使用合成资料。

本次两组浏览器脚本均通过，未记录到脚本断言失败；不能据此认定所有手工用例通过。仍待补测：空输入、超长输入、请求进行中切换或刷新、长来源名与长正文的视觉检查、来源链接实际打开、真实后端停止及客户端超时的浏览器实测。脚本检查链接地址但未验证目标网页可达。`source_url` 在当前公共契约为必填字段；null 已按畸形响应测试，不作为合法可选字段。需与负责人确认无 URL 的产品期望，不擅自修改契约。

尚无本次缺陷修复或复测记录；上述待测项不是已确认缺陷。真实 Qwen、正式审核资料及四领域正向验收留待第三阶段，本机当前没有 `backend/.env`。前端展示问题由洪添军处理，业务和接口问题交对应负责人。
