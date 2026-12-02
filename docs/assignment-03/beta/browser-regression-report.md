# Beta 学生端浏览器回归报告（准备阶段）

状态：测试计划完成，最终浏览器验收尚未执行。基线 main：`fd7abc2`（包含 `383e0c1`）；Windows 本机，Chrome 和 Edge 版本及测试日期待实测填写。范围见 [浏览器用例](browser-test-cases.md)。

现有设施：`frontend/tests/student-api.test.ts`、`student-browser.js`（浏览器拦截契约响应）和 `student-stage2-offline.js`（离线服务）。已有记录可供参考，但不作为本轮实测结果。复用现有框架，不重复创建 E2E 测试体系。

| 执行类型 | 结果 | 证据 |
|---|---|---|
| Mock 三状态、引用、交互和异常 | 待执行 | 待填写 |
| Chrome / Edge 桌面和窄屏 | 待执行 | 待填写 |
| 真实 FastAPI + Qwen + 正式审核资料 | BLOCKED — 等待正式 approved 资料包放行 | 待填写 |
| 缺陷修复与复测 | 待执行 | 待填写 |

本计划尚无实测结果；LIVE-01 为阻塞，不计为失败。正式验收时逐项记录预期、实际、浏览器版本、提交 SHA、截图、脱敏 Network、缺陷编号和复测结果。Mock 和真实请求分别列出；`insufficient_evidence` 与 HTTP 服务错误分开统计。

协作待确认：洪添军提供阶段性功能及修复版本；颜俊宇负责后端与业务链路 E2E；赵紫龙确认真实 API 启动与错误格式；薛锦荣确认 Windows 环境。此处不代表已完成联系。
