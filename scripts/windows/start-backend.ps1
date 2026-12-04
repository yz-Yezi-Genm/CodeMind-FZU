#Requires -Version 5.1
<#
.SYNOPSIS
    启动后端（Mock / 真实 Alpha / 默认骨架）。

.DESCRIPTION
    自动切换到仓库根目录，使用 .venv 中的 Python 启动 uvicorn。
    - Entry mock  : backend.app.dev:app，固定模拟回答，无需密钥。
    - Entry alpha : backend.app.alpha:app，需要 backend/.env 中的 QWEN_API_KEY 与已审核资料。
    - Entry main  : backend.app.main:app，问答固定 503，仅契约自检。

.PARAMETER Entry
    mock | alpha | main，默认 mock。
.PARAMETER Port
    监听端口，默认 8000。
.PARAMETER Reload
    开发模式自动重载。
.PARAMETER EnvFile
    alpha 入口使用的环境变量文件，默认 backend/.env；文件不存在时给出提示并继续启动（缺少 Key 时问答返回 503 SERVICE_NOT_CONFIGURED）。
.PARAMETER NoEnvFile
    不加载任何 .env 文件。

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\windows\start-backend.ps1 -Entry mock

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\windows\start-backend.ps1 -Entry alpha -Reload
#>
[CmdletBinding()]
param(
    [ValidateSet("mock", "alpha", "main")]
    [string]$Entry = "mock",
    [int]$Port = 8000,
    [switch]$Reload,
    [string]$EnvFile = "backend/.env",
    [switch]$NoEnvFile
)

$ErrorActionPreference = "Stop"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $repo

$venvPython = Join-Path $repo ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    throw "未找到 .venv。请先执行：powershell -ExecutionPolicy Bypass -File scripts\windows\setup-backend.ps1"
}

$app = switch ($Entry) {
    "mock" { "backend.app.dev:app" }
    "alpha" { "backend.app.alpha:app" }
    "main" { "backend.app.main:app" }
}

$listening = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
if ($listening) {
    $owners = ($listening | Select-Object -ExpandProperty OwningProcess -Unique) -join ","
    throw "端口 $Port 已被占用（PID: $owners）。请先结束进程，或使用 -Port 指定其他端口。"
}

$arguments = @("-m", "uvicorn", $app, "--host", "127.0.0.1", "--port", "$Port")
if ($Reload) { $arguments += "--reload" }

$envPath = Join-Path $repo $EnvFile
if ($Entry -eq "alpha" -and -not $NoEnvFile) {
    if (Test-Path $envPath) {
        $arguments += @("--env-file", $EnvFile)
        Write-Host "已加载环境变量文件: $EnvFile"
    }
    else {
        Write-Warning "未找到 $EnvFile；真实入口将缺少 QWEN_API_KEY，/api/v1/ask 会返回 503 SERVICE_NOT_CONFIGURED。"
        Write-Warning "若 ALPHA_PACKAGE_DIR 指向不存在或无审核包的目录，则返回 503 KNOWLEDGE_BASE_UNAVAILABLE。"
        Write-Warning "可先执行：copy backend\.env.example backend\.env"
    }
}

Write-Host ""
Write-Host "启动后端：$app"
Write-Host "监听地址：http://127.0.0.1:$Port"
Write-Host "健康检查：http://127.0.0.1:$Port/api/v1/health"
Write-Host "接口文档：http://127.0.0.1:$Port/docs"
Write-Host "按 Ctrl+C 停止。"
Write-Host ""

# Windows 控制台默认可能是 GBK；强制 Python 使用 UTF-8，避免中文日志/错误信息乱码。
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"

& $venvPython @arguments
exit $LASTEXITCODE
