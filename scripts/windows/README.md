# Windows 本机启动脚本

本目录提供 Beta 阶段的 Windows PowerShell 启动脚本，面向**没有参与开发的新成员**：
按顺序执行即可完成依赖安装、后端启动、前端启动与健康检查。

> 手动命令与完整排查说明见 [`docs/assignment-03/beta/windows-runtime-test.md`](../../docs/assignment-03/beta/windows-runtime-test.md)。

## 一、前置条件

| 项目 | 要求 |
|---|---|
| 系统 | Windows 10 / 11 |
| PowerShell | Windows PowerShell 5.1 或 PowerShell 7+ |
| Python | 3.10 及以上（安装时勾选 `py` launcher） |
| Node.js | 18.18 及以上（推荐 20 / 22 LTS，含 npm） |
| 网络 | 首次安装依赖需要；可使用国内镜像 |

如果 PowerShell 禁止运行脚本，在**当前窗口**放开：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

或直接使用下面的 `powershell -ExecutionPolicy Bypass -File ...` 形式。

## 二、快速开始（三个终端）

### 1. 安装后端依赖（首次执行一次）

```powershell
powershell -ExecutionPolicy Bypass -File scripts\windows\setup-backend.ps1
```

- 自动创建仓库根目录 `.venv`（若已存在则复用）；
- 安装 `backend/requirements.txt`；
- 需要跑测试时加 `-WithTestDependencies`；
- 国内网络可加 `-PipIndexUrl https://pypi.tuna.tsinghua.edu.cn/simple`。

### 2. 配置环境变量（真实入口需要）

```powershell
copy backend\.env.example backend\.env
notepad backend\.env
```

- `backend/.env` 已被 `.gitignore` 忽略，**不会提交**；
- 只填本地真实 `QWEN_API_KEY`，禁止写进仓库、PR 或截图；
- 仅使用 Mock 入口联调时，可以跳过这一步。

### 3. 启动后端

```powershell
# Mock：不需要密钥/审核资料，适合前后端联调
powershell -ExecutionPolicy Bypass -File scripts\windows\start-backend.ps1 -Entry mock

# 真实入口：需要 .env 中的 QWEN_API_KEY 与 approved/ 审核资料
powershell -ExecutionPolicy Bypass -File scripts\windows\start-backend.ps1 -Entry alpha -Reload
```

### 4. 启动前端（新终端）

```powershell
powershell -ExecutionPolicy Bypass -File scripts\windows\start-frontend.ps1
```

首次会自动 `npm ci`；已安装可加 `-NoInstall` 跳过。

### 5. 健康检查（新终端）

```powershell
powershell -ExecutionPolicy Bypass -File scripts\windows\check-health.ps1

# 同时发一次问答请求
powershell -ExecutionPolicy Bypass -File scripts\windows\check-health.ps1 -Ask "国家奖学金申请需要哪些条件？"
```

## 三、脚本说明

| 脚本 | 作用 | 常用参数 |
|---|---|---|
| `setup-backend.ps1` | 创建 `.venv`、安装后端依赖、校验导入 | `-WithTestDependencies`、`-PipIndexUrl`、`-Python` |
| `start-backend.ps1` | 启动 uvicorn（mock / alpha / main） | `-Entry`、`-Port`、`-Reload`、`-EnvFile` |
| `start-frontend.ps1` | 安装前端依赖并启动 Vite / 构建 | `-NoInstall`、`-Build`、`-Registry` |
| `check-health.ps1` | 健康检查，可选调用 `/api/v1/ask` | `-BaseUrl`、`-Ask`、`-ConversationId` |

## 四、访问地址

| 服务 | 地址 |
|---|---|
| 后端健康检查 | <http://127.0.0.1:8000/api/v1/health> |
| Swagger | <http://127.0.0.1:8000/docs> |
| 学生端 | <http://127.0.0.1:5173/> |
| 后台管理端 | <http://127.0.0.1:5173/admin/index.html> |
| Vite 代理 | `/api` → `http://127.0.0.1:8000` |

## 五、脚本做了什么（可审计）

- 所有脚本用 `$PSScriptRoot` 反推仓库根目录，**不依赖当前工作目录**；
- 后端统一使用 `.venv\Scripts\python.exe -m uvicorn ...`，避免 `uvicorn` 不在 PATH；
- 前端优先调用 `npm.cmd`，规避 PowerShell 对 `npm.ps1` 的执行策略限制；
- 启动前检查端口占用（8000 / 5173），给出 PID 而不是静默失败；
- 健康检查用 UTF-8 字节发送 JSON，并显式按 UTF-8 解码响应，避免 Windows PowerShell 5.1 中文乱码；
- 脚本不读取、不打印、不提交 `QWEN_API_KEY`。

## 六、常见问题

| 现象 | 处理 |
|---|---|
| `无法加载文件 ...ps1，因为在此系统上禁止运行脚本` | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`，或用 `powershell -ExecutionPolicy Bypass -File ...` |
| `未找到 Python >= 3.10` | 安装 Python 3.10+ 并勾选 py launcher，或 `setup-backend.ps1 -Python C:\Path\python.exe` |
| `未找到 .venv` | 先执行 `setup-backend.ps1` |
| `端口 8000 已被占用` | `netstat -ano \| findstr :8000` 后 `taskkill /PID <PID> /F`，或 `-Port 8001` |
| 真实入口 `/api/v1/ask` 返回 503 | 检查 `QWEN_API_KEY` 是否填写、`ALPHA_PACKAGE_DIR` 是否有审核通过的资料包 |
| 前端显示“后端未连接” | 先访问 8000 健康检查；确认在 `frontend/` 启动且 8000 正常 |
| `npm ci` 出现 esbuild allow-scripts 警告 | 警告不影响构建；必要时 `npm approve-scripts esbuild` 后重装 |
| 管理端提示后台接口不可用 | Beta 阶段管理端 API 尚未实现，属当前边界 |

## 七、安全约定

- 不把 `backend/.env`、真实 Key、数据库密码提交到仓库；
- 不在日志、截图、PR 中粘贴真实 Key；
- 示例与文档只使用占位符；
- 如需分享配置，只分享 `.env.example`。
