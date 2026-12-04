#Requires -Version 5.1
<#
.SYNOPSIS
    安装前端依赖并启动 Vite 开发服务器（或执行构建）。

.DESCRIPTION
    自动切换到 frontend/ 目录；优先使用 npm.cmd，避免 PowerShell 执行策略拦截 npm.ps1。
    - 未安装 node_modules 时默认执行 npm ci（锁定版本）。
    - -Build 只构建，不启动开发服务器。
    - -NoInstall 跳过自动安装，直接启动。

.PARAMETER NoInstall
    跳过 npm ci。
.PARAMETER Build
    执行 npm run build，而不是启动开发服务器。
.PARAMETER Registry
    npm 镜像地址，例如 https://registry.npmmirror.com。

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\windows\start-frontend.ps1

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\windows\start-frontend.ps1 -Build
#>
[CmdletBinding()]
param(
    [switch]$NoInstall,
    [switch]$Build,
    [string]$Registry = ""
)

$ErrorActionPreference = "Stop"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$frontend = Join-Path $repo "frontend"
if (-not (Test-Path (Join-Path $frontend "package.json"))) {
    throw "未找到 frontend/package.json，请确认脚本位于仓库 scripts\windows\ 下。"
}
Set-Location $frontend

$node = Get-Command node -ErrorAction SilentlyContinue
if (-not $node) { throw "未找到 node。请安装 Node.js >= 18.18（推荐 20/22 LTS）。" }

$nodeVersionText = (& node -v).Trim().TrimStart("v")
try { $nodeVersion = [version]$nodeVersionText }
catch { throw "无法解析 Node.js 版本：$nodeVersionText" }
if ($nodeVersion -lt [version]"18.18.0") {
    throw "Node.js 版本过低：当前 $nodeVersionText，要求 >= 18.18（推荐 20/22 LTS）。"
}

$npm = Get-Command npm.cmd -ErrorAction SilentlyContinue
if (-not $npm) { $npm = Get-Command npm -ErrorAction SilentlyContinue }
if (-not $npm) { throw "未找到 npm。请重新安装 Node.js 并勾选 npm。" }
$npmExe = $npm.Source

Write-Host "Node: $(& node -v)  npm: $(& $npmExe -v)"

$nodeModules = Join-Path $frontend "node_modules"
$lockFile = Join-Path $frontend "package-lock.json"
if (-not $NoInstall -and -not (Test-Path $nodeModules)) {
    $installArgs = @()
    if (Test-Path $lockFile) { $installArgs += "ci" } else { $installArgs += "install" }
    $installArgs += @("--no-audit", "--no-fund")
    if ($Registry) { $installArgs += @("--registry", $Registry) }
    Write-Host "安装前端依赖：npm $($installArgs -join ' ')"
    & $npmExe @installArgs
    if ($LASTEXITCODE -ne 0) { throw "前端依赖安装失败，退出码 $LASTEXITCODE" }
}

if ($Build) {
    Write-Host "执行前端构建：npm run build"
    & $npmExe run build
    exit $LASTEXITCODE
}

$listening = Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue
if ($listening) {
    $owners = ($listening | Select-Object -ExpandProperty OwningProcess -Unique) -join ","
    throw "端口 5173 已被占用（PID: $owners）。Vite 使用 strictPort，请先结束进程。"
}

Write-Host ""
Write-Host "启动前端开发服务器：http://127.0.0.1:5173/"
Write-Host "学生端：http://127.0.0.1:5173/    管理端：http://127.0.0.1:5173/admin/index.html"
Write-Host "API 代理：/api -> http://127.0.0.1:8000"
Write-Host "按 Ctrl+C 停止。"
Write-Host ""

& $npmExe run dev
exit $LASTEXITCODE
