# Beta 阶段 Windows 本机运行与干净环境验证记录

> 适用对象：未参与开发的验收人员、新加入的开发成员
> 适用阶段：Beta（本机运行、单进程、InMemoryConversationStore，不依赖数据库与云服务器）
> 维护人：薛锦荣（Windows 本机运行与工程交付）
> 代码基线：`origin/main` @ `4508cde`（#82/#87 仅文档；测试基线 394587d）；验证基于 PR #42 分支最新提交（提交号以 PR 页面为准；本文件随该提交交付）
> 验证时间：2026-12-04
> 验证方式：全新目录（如 `%PUBLIC%\cm-beta-clean`）`git clone` 本分支后，从零创建 `.venv`、安装依赖、按脚本启动三入口与前端
> 验证结论：**后端三个入口、前端、前后端联调在本机全部跑通**；真实 Qwen 正向问答需有效 API Key（知识库已放行 7 包/466 片段）；当前未配置 Key，**尚未验证**，见第六节。

---

## 一、本阶段运行方式说明

| 项目 | Beta 约定 |
|---|---|
| 运行形态 | 本机单进程运行，前后端各一个进程 |
| 会话存储 | `InMemoryConversationStore`（仅内存，重启即清空） |
| 数据库 | **不需要**（本轮不要求 PostgreSQL 持久化） |
| 部署 | **不需要**云服务器与域名 |
| 知识库 | 只加载 `knowledge_base/processed/alpha/approved/` 下**人工审核通过**且 `retrieval_status=enabled` 的资料包 |
| 真实模型 | 仅 `backend.app.alpha:app` 入口使用 Qwen；`backend.app.dev:app` 为 Mock，不需要密钥 |
| 学生端登录 | PR #47 起为**前端演示登录门禁**：任意非空用户名 + 纯数字密码（示例 `demo` / `123456`）即可进入工作台，不做真实鉴权 |

> 验收演示可以先走 Mock 入口（无需任何密钥/资料）；真实问答另需满足第六节的两个条件。

---

## 二、环境要求与本机实测版本

| 项目 | 要求 | 本次实测 |
|---|---|---|
| 操作系统 | Windows 10/11（macOS、Linux 同理） | Windows 11 家庭中文版 10.0.26200 64 位 |
| Python | **3.10 及以上**（推荐 3.10/3.11） | Python 3.10.11（`py -3.10`） |
| 后端依赖 | `backend/requirements.txt` | fastapi 0.162.5、pydantic 2.14.4、uvicorn 0.54.0、httpx 0.29.0 |
| 验证依赖（跑测试） | `scripts/requirements-alpha-verification.txt` | pytest 9.2.0、pytest-subtests 0.15.0 |
| Node.js | **≥ 18.18**（推荐 20/22 LTS） | Node v24.18.0 |
| npm | 随 Node 安装 | npm 11.16.0 |
| 浏览器 | Chrome / Edge | Microsoft Edge |
| 网络 | 首次安装依赖需要（可用国内镜像） | 清华 PyPI / npmmirror |

版本明细见 [`evidence/versions.txt`](evidence/versions.txt)。

---

## 三、干净环境验证步骤（可直接照做）

以下命令均在仓库根目录执行。**请先完成 3.1 的代码获取**：PR #42 未合并时使用 `pr42` 分支（或 `docs/beta-windows-runtime`），它包含 `scripts/windows/`；PR 合并后再使用 `main`。不要在没有这些脚本的 main 上直接执行 3.0。

### 3.0 使用 PowerShell 脚本（推荐；先按 3.1 获取代码）

仓库提供 `scripts/windows/` 四个脚本，已处理“工作目录、虚拟环境、npm.cmd、端口占用、中文 JSON 编码”等 Windows 常见问题：

```powershell
# 1) 首次：创建 .venv + 安装后端依赖（跑测试加 -WithTestDependencies）
powershell -ExecutionPolicy Bypass -File scripts\windows\setup-backend.ps1

# 2) 启动后端（Mock 无需密钥；真实入口改用 -Entry alpha）
powershell -ExecutionPolicy Bypass -File scripts\windows\start-backend.ps1 -Entry mock

# 3) 启动前端（新终端；自动 npm ci + Vite）
powershell -ExecutionPolicy Bypass -File scripts\windows\start-frontend.ps1

# 4) 健康检查 / 可选问答（新终端）
powershell -ExecutionPolicy Bypass -File scripts\windows\check-health.ps1
powershell -ExecutionPolicy Bypass -File scripts\windows\check-health.ps1 -Ask "国家奖学金申请需要哪些条件？"
```

脚本参数、访问地址与故障排查见 [`scripts/windows/README.md`](../../../scripts/windows/README.md)。
下面 3.1–3.8 是**不依赖脚本的手动步骤**，用于理解每一步实际做了什么。

### 3.1 获取代码（先区分 PR 验证与合并后的 main）

本 PR 新增的 `scripts/windows/` 四个脚本**尚未进入 main**。按 PR 验证时不要直接 `git switch main`，否则后续会找不到脚本。

**PR #42 尚未合并时**（当前情况）：

```powershell
git clone https://github.com/yz-Yezi-Genm/CodeMind-FZU.git
cd CodeMind-FZU

# 拉取 PR #42 的最新提交并切换（只读，不需要写权限）
git fetch origin pull/42/head:pr42
git switch pr42
git log --oneline -1        # 记录验证用的提交号
```

也可以只拉取分支：

```powershell
git clone --branch docs/beta-windows-runtime --single-branch https://github.com/yz-Yezi-Genm/CodeMind-FZU.git
cd CodeMind-FZU
```

**PR #42 合并后**：

```powershell
git switch main
git pull --ff-only
git log --oneline -1
```

> 下文命令均以“已拿到包含 `scripts/windows/` 的代码”为前提；如果 `scripts\windows\setup-backend.ps1` 不存在，说明还在没有该脚本的 main 上，请先按上面的 PR 方式切换。

### 3.2 后端：创建虚拟环境并安装依赖

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 仅运行：只需运行依赖
python -m pip install -r backend/requirements.txt

# 需要跑测试/验证脚本时，再装验证依赖
python -m pip install -r scripts/requirements-alpha-verification.txt
```

国内网络可加镜像：`-i https://pypi.tuna.tsinghua.edu.cn/simple`。
如果 PowerShell 禁止运行脚本：`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`。

### 3.3 后端：配置环境变量

```powershell
copy backend\.env.example backend\.env
# 用编辑器打开 backend\.env，填写真实的 QWEN_API_KEY（仅本地，禁止提交）
```

- `backend/.env` 已被 `.gitignore` 忽略，**不会提交**；
- 本次自动化验证未创建真实 `.env`（避免本机安全策略拦截），而是用等价的 `backend/test-config.txt`（同样由 `--env-file` 加载，无真实密钥）验证了变量加载与 CORS 覆盖；人工按上面 `copy` 后填写 Key 即可；
- `.env.example` 只放占位，不放真实 Key；
- 变量名称与代码一致（`QWEN_API_KEY`、`QWEN_BASE_URL`、`QWEN_MODEL`、`QWEN_TIMEOUT_SECONDS`、`QWEN_MAX_RETRIES`、`ALPHA_PACKAGE_DIR`、`CONVERSATION_*`、`CORS_ALLOW_ORIGINS`），已逐项与
  `backend/app/config.py`、`backend/services/qwen_client.py` 核对。

### 3.4 后端：启动（三个入口按需选一个）

| 入口 | 命令 | 说明 |
|---|---|---|
| Mock（联调/演示） | `python -m uvicorn backend.app.dev:app --reload --port 8000` | 固定模拟回答，无需密钥/资料 |
| 真实 Alpha | `python -m uvicorn backend.app.alpha:app --reload --port 8000 --env-file backend/.env` | 需要 Key + 审核资料 |
| 默认骨架 | `python -m uvicorn backend.app.main:app --reload --port 8000` | 问答固定 503，仅用于契约自检 |

> `--env-file` 是 uvicorn 的参数，**没有它不会自动读取 `backend/.env`**。

### 3.5 后端：健康检查

```powershell
curl.exe http://127.0.0.1:8000/api/v1/health
```

期望：`{"status":"ok","service":"codemind-fzu-api","version":"0.1.0",...}`，HTTP 200。
Swagger 文档：<http://127.0.0.1:8000/docs>

### 3.6 前端：安装与启动

```powershell
cd frontend
npm ci
npm run dev
```

| 页面 | 地址 |
|---|---|
| 学生端（演示登录页） | <http://127.0.0.1:5173/> |
| 学生端工作台 | 登录后自动进入 |
| 后台管理端 | <http://127.0.0.1:5173/admin/index.html> |

进入工作台后右上角显示「**后端已连接**」即联调成功（见
[`evidence/screenshots/student-workspace.png`](evidence/screenshots/student-workspace.png)）。

### 3.7 前端：构建

```powershell
npm run build      # tsc --noEmit && vite build
npm run preview    # 本地预览 dist，http://127.0.0.1:4173/
```

### 3.8 关闭服务

前后端终端均按 `Ctrl + C`；`--reload` 模式会提示 `Shutting down`。
端口被占用时：

```powershell
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

---

## 四、验证结果

### 4.1 三个后端入口（干净 clone）

| 入口 | `GET /api/v1/health` | `POST /api/v1/ask` |
|---|---|---|
| `backend.app.dev:app`（Mock） | 200 | 200 `answered`（带 `MOCK_AGENT` 警告） |
| `backend.app.alpha:app`（真实入口，已启用 7 包/466 片段，无 `QWEN_API_KEY`） | 200 | 503 `SERVICE_NOT_CONFIGURED`（缺少 API Key） |
| `backend.app.main:app`（默认骨架） | 200 | 503 `SERVICE_NOT_CONFIGURED` |

真实入口启动日志（知识库已放行、但未配置 Key）：

```text
Alpha runtime startup unavailable code=SERVICE_NOT_CONFIGURED
```

服务仍可启动；问答因缺少 QWEN_API_KEY 返回 503，不伪造回答。

CORS 验收使用**临时配置** `backend/test-config.txt`（不提交、不含真实密钥），显式只允许 5199，用于验证“未列出来源被拒绝”：

```powershell
@"
CORS_ALLOW_ORIGINS=http://127.0.0.1:5199
QWEN_API_KEY=
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL=qwen-flash
QWEN_TIMEOUT_SECONDS=28
QWEN_MAX_RETRIES=0
ALPHA_PACKAGE_DIR=knowledge_base/processed/alpha/approved
CONVERSATION_MAX_MESSAGES=12
CONVERSATION_HISTORY_CHAR_LIMIT=6000
CONVERSATION_MAX_COUNT=1000
CONVERSATION_IDLE_SECONDS=3600
CONVERSATION_CLEANUP_INTERVAL_SECONDS=300
"@ | Set-Content -Encoding UTF8 backend/test-config.txt

powershell -ExecutionPolicy Bypass -File scripts\windows\start-backend.ps1 -Entry alpha -Port 8001 -EnvFile backend/test-config.txt
```

> `.env.example` 默认包含 `http://localhost:5173` 与 `http://127.0.0.1:5173`，是为了日常前端联调；本轮用 `test-config.txt` 覆盖为“仅 5199”，所以 5173 被拒绝。这验证的是“未列出来源被拒”，不代表 `.env.example` 拒绝 5173。

| 请求（Origin） | 5199（配置允许） | 5173（未配置） |
|---|---|---|
| `GET /api/v1/health` | 200，`Access-Control-Allow-Origin: http://127.0.0.1:5199` | 200，**无** `Access-Control-Allow-Origin` |
| `OPTIONS /api/v1/ask`（预检：`Access-Control-Request-Method: POST`、`...-Headers: content-type`） | 200，返回 allow-origin / methods / headers | **400**，无 allow-origin |

完整记录见 [`evidence/cors-check.json`](evidence/cors-check.json)（含 `simple_requests` 与 `options_preflight`）。

### 4.2 四大业务场景（Mock 入口，仅验证接口链路）

| 场景编号 | 问句 | 结果 |
|---|---|---|
| S1 奖助学金 | 国家奖学金申请需要哪些条件？ | 200 `answered` |
| S2 奖学金（学院级） | 计算机学院院级奖学金怎么评定？ | 200 `answered` |
| S3 竞赛认定 | 学科竞赛项目级别怎么认定？ | 200 `answered` |
| S4 学院资源导航 | 学院有哪些实验室？ | 200 `answered` |

> 四句均返回 Mock 固定文案，**只能证明接口链路与四类入口可用，不能代表真实政策结论**；真实结论必须由审核语料 + Qwen 生成并附引用。

### 4.3 状态分支与错误码（Mock 入口）

| 请求 | 预期 | 实测 |
|---|---|---|
| `{"query":"__mock_clarify__"}` | `needs_clarification` | 200，`clarifying_question` 非空 |
| `{"query":"__mock_insufficient__"}` | `insufficient_evidence` | 200，`answer_mode=insufficient_data` |
| `{"query":""}` | 422 | 422 `INVALID_REQUEST` |
| `{"conversation_id":"not-a-uuid"}` | 422 | 422 `INVALID_REQUEST` |
| `GET /api/v1/not-exist` | 404 | 404 `RESOURCE_NOT_FOUND` |

完整请求/响应见 [`evidence/runtime-http-check.txt`](evidence/runtime-http-check.txt)。

### 4.4 上游集成验证（PR #35/#36）

仓库提供的独立验证脚本：

```powershell
git fetch origin main
python -m scripts.verify_alpha_upstream_integration
```

> 单分支 clone（`--single-branch`）默认没有 `origin/main`，脚本读取基线时会失败；先 `git fetch origin main` 即可。

本次结果：**98 项全部通过（OK，退出码 0）**。
此前两项断言漂移（`test_beta_volunteer_scoring_respects_evidence_and_non_scoring_questions`、`test_beta_s4_verified_team_needs_matching_reviewed_recruitment_evidence`，共同原因是候选包 `human_approved` 已签为 `true` 而旧测试仍断言 `false`）已由 #80 对齐，本轮 0 失败。
日志见 [`evidence/upstream-integration.txt`](evidence/upstream-integration.txt)。

### 4.5 前端与联调

| 检查项 | 结果 |
|---|---|
| 干净 clone `npm ci` | 成功（12 个包） |
| `npm run build`（含 `tsc --noEmit`） | 成功，dist 产物完整（学生端 + 管理端） |
| `npm run dev` 学生端 / 管理端 | 均 HTTP 200 |
| 演示登录门禁 → 工作台 | 任一非空用户名 + 纯数字密码（示例 `demo` / `123456`）可进入 |
| 工作台后端状态 | 显示「后端已连接」 |
| Vite 代理 `/api/v1/health` | 200 |
| Vite 代理 `/api/v1/ask`（S4 问句） | 200 `answered` |
| `npm run test:student`（#61 学生端） | **9 项全部通过**：回答模式、无效会话/引用、HTTP 400/429/500/503/504、断网/超时 |

> #61 修改后的学生端已由“构建 + 学生端单元测试 + 浏览器加载学生端页面”三层覆盖；真实交互截图见 `screenshots/student-login.png`。

构建与前端测试日志见 [`evidence/frontend-ci-build.txt`](evidence/frontend-ci-build.txt)。

### 4.6 测试套件（干净 clone）

```powershell
python -m unittest discover -s tests -v
```

**结果：532 项执行，525 通过、3 跳过、4 预期失败、0 失败。**
（测试在 `394587d` 上执行；最新 main `e9355e5` 的 #87 仅修改 A4 文档，未重跑测试。）

3 项跳过的构成：2 项真实 Qwen 验收需显式开关与环境、1 项 Windows 账户不允许创建符号链接。

4 项预期失败（xfail）逐项预期行为：

| 编号 | 具体预期行为 |
|---|---|
| **B8** | 全角「ＥＤＡ 实验室」应先做全角/半角归一化再命中，不能因字符形式漏掉对应批次。 |
| **B24-a** | `适用届别=2027届` 应归一化为批次年 2026，同时引用原文保留「2027 届」，不得改写原文。 |
| **B25-a** | 24 条记录且 `top_k=20` 时，固定句为「共 24 条实验室记录，本次展示 20 条，完整表见来源」。 |
| **B25-b** | 不足 24 条时，N=完整枚举去重后的有效记录数，K=实际展示数；固定句按 N/K 填充。 |

**S4-08 已通过**（原「2026 年青禾计划报名截止了吗」用例已按预期返回 historical 口径），不再列为待实现/xfail。

此前两项上游断言漂移已由 **#80** 对齐，本轮 **0 失败**：

- `test_beta_volunteer_scoring_respects_evidence_and_non_scoring_questions`
- `test_beta_s4_verified_team_needs_matching_reviewed_recruitment_evidence`

共同原因：main 已将对应 `pending-review` 候选包的 `human_approved` 签核为 `true`（`retrieval_status` 仍为 `blocked`），旧测试仍断言 `false`；#80 已把两处断言更新为与签核结果一致，未修改业务数据。

完整日志见 [`evidence/tests-clean-env.txt`](evidence/tests-clean-env.txt)。

### 4.7 关闭与重启

`Ctrl + C` 停止 uvicorn 与 Vite，均正常退出、端口释放；重启后 `/api/v1/health` 仍为 200，内存会话按约定清空。

### 4.8 PowerShell 脚本验证（本轮新增）

在全新 clone 中实际执行了四个脚本：

| 脚本 | 实际执行 | 结果 |
|---|---|---|
| `setup-backend.ps1` | 全新目录、无历史 `.venv`；pip 复用本机下载缓存（日志含 `Using cached`），`-WithTestDependencies` + 清华镜像 | 成功创建 `.venv`，Python 3.10.11，运行/测试依赖安装完成，导入校验通过 |
| `setup-backend.ps1`（复用已有 `.venv`） | 校验 venv Python 3.10.11；pip 升级与依赖安装均带 `-PipIndexUrl` | 通过；`Looking in indexes` 同时出现在 pip 升级与依赖安装阶段 |
| `setup-backend.ps1`（失败路径） | 已有 `.venv` + 无效 `-PipIndexUrl` | pip 安装失败即抛错、退出码 1，不打印“完成” |
| `start-backend.ps1 -Entry mock -Port 8000` | 8000 端口 | health 200、ask 200 `answered` |
| `start-backend.ps1 -Entry alpha -Port 8001 -EnvFile backend/test-config.txt` | 8001 端口 | health 200；ask 503 `SERVICE_NOT_CONFIGURED`（无 Key）；CORS 仅允许配置的 5199 |
| `start-backend.ps1 -Entry main -Port 8002` | 8002 端口 | health 200；ask 503 `SERVICE_NOT_CONFIGURED` |
| `start-frontend.ps1` | 5173 端口 | 自动 `npm ci`（12 包）、Vite 启动；学生端/管理端 200，代理 health/ask 均 200 |
| `start-frontend.ps1 -Build` | 构建 | `tsc --noEmit && vite build` 成功，`dist` 产物完整 |
| `check-health.ps1 -Ask ...` | 8000 | 健康检查 200，问答 200，中文无乱码 |

脚本兼容性处理（均为实际遇到的问题）：

- Windows PowerShell 5.1 读取无 BOM 的 UTF-8 脚本会按 ANSI 解码，中文注释导致解析失败 → 脚本统一保存为 **UTF-8 with BOM**；
- `Invoke-RestMethod` 在响应缺少 charset 时按 Latin-1 解码，中文乱码 → `check-health.ps1` 改用 `HttpWebRequest` 显式按 UTF-8 读取；
- PowerShell 执行策略拦截 `npm.ps1` → 前端脚本优先调用 `npm.cmd`；
- 端口占用、工作目录、虚拟环境路径 → 脚本用 `$PSScriptRoot` 定位仓库根目录并预检端口；
- 复用已有 `.venv` 时也校验其 Python 版本，低于 3.10 直接报错，避免旧环境混入；
- `-PipIndexUrl` 同时作用于 pip 自身升级、运行依赖与测试依赖安装；
- pip 升级和依赖安装均检查 `$LASTEXITCODE`，失败立即终止；已用无效索引实测退出码 1，且不会打印“完成”。

- `start-frontend.ps1` 启动前校验 Node.js ≥ 18.18，低于要求直接报错；

日志：[`evidence/setup-backend.txt`](evidence/setup-backend.txt)、[`evidence/setup-backend-retest.txt`](evidence/setup-backend-retest.txt)、[`evidence/setup-backend-fail.txt`](evidence/setup-backend-fail.txt)、[`evidence/runtime-http-check.txt`](evidence/runtime-http-check.txt)、[`evidence/frontend-ci-build.txt`](evidence/frontend-ci-build.txt)。

---

## 五、常见错误及解决方法

| # | 现象 | 原因 | 解决 |
|---|---|---|---|
| 1 | `ModuleNotFoundError: No module named 'backend'` | 不在仓库根目录 | `cd` 到仓库根目录再执行 `python -m uvicorn ...` |
| 2 | `No module named 'uvicorn'` / `'fastapi'` | 未激活虚拟环境或用错 Python | 激活 `.venv`，统一用 `python -m uvicorn` |
| 3 | 真实入口一直 503 `SERVICE_NOT_CONFIGURED` | 未配置有效 `QWEN_API_KEY`（知识库已放行 7 包/466 片段） | 在 `backend/.env` 填 Key 后重启；见第六节 |
| 4 | 真实入口返回鉴权/配置错误 | `QWEN_API_KEY` 未填或无效 | 在 `backend/.env` 填真实 Key，启动带 `--env-file backend/.env` |
| 5 | 改了 `.env` 不生效 | uvicorn 不自动读 `.env` | 启动命令必须加 `--env-file backend/.env` |
| 6 | PowerShell 禁止 `Activate.ps1` / `npm.ps1` | 执行策略限制 | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`，或用 `npm.cmd` |
| 7 | `curl.exe -d '{"query":"中文"}'` 返回 422 | PowerShell 5.1 改写引号并按 GBK 传参 | 把 JSON 存成 UTF-8 文件后 `--data-binary "@body.json"` |
| 8 | Vite 报端口占用 | `strictPort: true` | 结束占用 5173 的进程，或改端口并同步后端 CORS |
| 9 | 工作台显示「后端未连接」 | 后端未启动 | 先访问 8000 `/api/v1/health`，再在 `frontend/` 下 `npm run dev` |
| 10 | `npm ci` 提示 `esbuild postinstall` 未执行 | npm 11 的 allow-scripts 策略 | 警告不影响构建；异常时 `npm approve-scripts esbuild` 后重装 |
| 11 | 管理端提示后台接口不可用 | Beta 阶段管理端 API 尚未实现 | 属当前边界，见第七节 |
| 12 | 工作台问答只有 Mock 文案 | 用的 Mock 入口 | 换 `backend.app.alpha:app` 并配置审核语料 + Key |
| 13 | 杀毒软件报 `Trojan/Python.ShellLoader`（新环境首个 venv） | 命中 pip 自带 `pkg_resources` 的 `.pyc` 编译缓存，属误报 | 核对文件哈希与 Python 安装目录内 pip 源码一致即可；加白该目录或设 `PYTHONDONTWRITEBYTECODE=1` |
| 14 | `check-health.ps1` 输出中文乱码 | Windows PowerShell 5.1 按 Latin-1 解码无 charset 的响应 | 使用本仓库最新脚本（已显式 UTF-8 解码）；或改用 PowerShell 7 / 浏览器查看 |
| 15 | 运行 `.ps1` 报“意外的标记”或中文乱码 | 脚本被保存为无 BOM 的 UTF-8，PowerShell 5.1 按 ANSI 解析 | 使用本仓库脚本（UTF-8 with BOM）；自行修改后用“UTF-8 带 BOM”保存 |

---

## 六、真实 Qwen 与四场景正向验收（当前阻塞）

当前正式知识库已放行：`knowledge_base/processed/alpha/approved/` 的 manifest 登记 **7 个包、466 个片段**，`enabled_packages=7`、`human_approved_packages=7`，全部 `retrieval_status=enabled`。正式入口可以加载知识库。

青禾状态：`qinghe-technical-review.json` 记录 R3、R4 技术复核 **passed**，但 `formal_retrieval_release=false`，正式检索仍 **blocked**；旧青禾 35 片段继续隔离（`retrieval_status=blocked`、`human_approved=false`），未进入 `approved/`。

真实问答未验证的原因只剩 **本机未配置有效 `QWEN_API_KEY`**（不再把“正式资料缺失”列为原因）。

因此以下项目**未验证**：

- 真实 `POST /api/v1/ask` 返回 `answered` 且引用正确；
- S1–S4 四个场景的**真实政策问答**；
- 多轮追问在 `InMemoryConversationStore` 中的上下文效果（真实入口）。

解除条件：在 `backend/.env` 填入有效 Key，重启真实入口后重跑本文 4.1–4.3 并补录证据；知识库已放行，无需再补 `approved/` 包。

---

## 七、未解决的环境问题清单

| # | 问题 | 影响 | 责任方 / 下一步 |
|---|---|---|---|
| 1 | 未配置有效 `QWEN_API_KEY` | 真实问答 503 `SERVICE_NOT_CONFIGURED`；真实政策问答未验证 | 赵紫龙：确认 Key；本地配置后补测（知识库已放行 7 包/466 片段） |
| 2 | 青禾 R3/R4 技术复核 passed 但 `formal_retrieval_release=false`；旧青禾 35 片段继续隔离 | 青禾资料暂不可正式检索 | 按 #84 保持 blocked，等待正式放行 |
| 3 | 前端 API 地址写死相对路径 `/api/v1` | 仅能通过 Vite 代理访问后端，分离部署需改代码 | 吴欣键：评估 `VITE_API_BASE_URL`（需同步 CORS） |
| 4 | 学生端登录为前端演示门禁，无真实鉴权 | 可演示，但不能作为安全边界 | 按 Beta 约定保留，正式鉴权在后续里程碑 |
| 5 | 管理端业务 API 未实现 | 管理页降级提示 | 后端后续迭代 |
| 6 | 会话仅内存（重启丢失） | Beta 约定内，无法演示长会话恢复 | 保持约定，持久化在后续里程碑 |
| 7 | npm 11 `allow-scripts` 警告 | 不影响构建，新环境易困惑 | 已写入常见错误 #10 |
| 8 | 杀毒软件对新建 venv 中 pip 的 `.pyc` 误报 | 可能影响首次安装体验 | 已写入常见错误 #13 |
| 9 | 此前两项上游断言 `test_beta_volunteer_scoring_respects_evidence_and_non_scoring_questions`、`test_beta_s4_verified_team_needs_matching_reviewed_recruitment_evidence` 失败 | 共同原因：候选包 `human_approved` 已签为 `true`，旧测试仍断言 `false` | 已由 #80 对齐断言；本轮 532 项测试 **0 失败**，业务数据未改 |

---

## 八、材料索引

| 材料 | 路径 |
|---|---|
| 版本记录 | [`evidence/versions.txt`](evidence/versions.txt) |
| 干净环境依赖安装日志 | [`evidence/setup-backend.txt`](evidence/setup-backend.txt) |
| 知识库放行/青禾隔离状态 | [`evidence/kb-status.json`](evidence/kb-status.json) |
| 复用 `.venv` 定点复测 / 失败路径 | [`evidence/setup-backend-retest.txt`](evidence/setup-backend-retest.txt)、[`evidence/setup-backend-fail.txt`](evidence/setup-backend-fail.txt) |
| 三入口 / 四场景 / 错误码记录 | [`evidence/runtime-http-check.txt`](evidence/runtime-http-check.txt) |
| CORS 允许/拒绝实际请求 | [`evidence/cors-check.json`](evidence/cors-check.json) |
| 上游集成验证（98 项全部通过） | [`evidence/upstream-integration.txt`](evidence/upstream-integration.txt) |
| 测试日志（532 项，含跳过/预期失败原因） | [`evidence/tests-clean-env.txt`](evidence/tests-clean-env.txt) |
| 前端构建日志 | [`evidence/frontend-ci-build.txt`](evidence/frontend-ci-build.txt) |
| 界面截图 | [`student-login.png`](evidence/screenshots/student-login.png)、[`student-workspace.png`](evidence/screenshots/student-workspace.png)、[`admin.png`](evidence/screenshots/admin.png)、[`swagger.png`](evidence/screenshots/swagger.png) |

---

## 九、变更记录

| 日期 | 变更 | 验证人 |
|---|---|---|
| 2026-11-23 | 初版：Windows 干净 clone 环境验证（Python 3.10.11 / Node 24.18.0），三入口、Mock 四场景、前端构建与代理、275 项测试 | 薛锦荣 |
| 2026-11-23 | 第二轮修正：同步 main @ `a789f53`；S4 问句改为「学院有哪些实验室？」；补充三入口与上游集成（25 项）证据；说明 28 项跳过构成；明确真实 Qwen 需两个条件同时满足；统一 pydantic 版本；日志去除本机用户目录 | 薛锦荣 |
| 2026-11-29 | 第三阶段：同步 main @ `30d26b9`（含 #61 学生端、#69 联调报告）；新增 `scripts/windows/` 一键脚本（setup/start-backend/start-frontend/check-health）；全新目录 clone 后从零安装并验证三入口、CORS、前端构建/学生端单元测试与代理；记录 PowerShell 5.1 BOM/UTF-8 问题与修复；测试更新为 417 项并登记 1 项上游断言漂移；更新截图与证据 | 薛锦荣 |
| 2026-11-30 | 复审收尾：`setup-backend.ps1` 复用 `.venv` 时校验 Python 版本、`-PipIndexUrl` 作用于 pip 升级、检查 pip 升级退出码；补充 CORS 5199 允许/5173 拒绝记录；修正 pip 缓存表述；统一 PR 提交来源 | 薛锦荣 |
| 2026-12-02 | 同步 main @ `fd7abc2` 并于全新目录（无历史 `.venv`/`node_modules`）重新验证三入口、CORS、前端 `npm ci`/dev/`test:student`/build、Vite 代理；全仓库测试更新为 505 项（490 通过、3 跳过、11 预期失败、1 已知上游失败）；上游集成 98 项（97 通过、1 失败）；更新全部证据与截图 | 薛锦荣 |
| 2026-12-03 | 同步最新 main @ `7ad1ecb`（含 `ed22c78` 与 #71/#73/#74/#76）；干净目录重装并复验三入口、CORS、前端 9 项测试与构建；全仓库测试 517 项（507 通过、3 跳过、5 预期失败、2 项上游断言漂移失败）；上游集成 98 项（96 通过、2 失败）；更新证据 | 薛锦荣 |
| 2026-12-04 | 同步最新 main @ `394587d`（含 #77/#81/#83/#84/#85/#86）；全新目录重装并复验三入口、CORS、前端 9 项测试与构建；全仓库测试 532 项（525 通过、3 跳过、4 预期失败、0 失败）；上游集成 98 项全部通过；记录 approved 7 包/466 片段、青禾 R3/R4 passed 但 blocked、旧青禾 35 片段隔离 | 薛锦荣 |
