#Requires -Version 5.1
<#
.SYNOPSIS
    创建（或复用）仓库根目录的 .venv，并安装后端运行依赖。

.DESCRIPTION
    在仓库根目录执行，兼容 Windows PowerShell 5.1 与 PowerShell 7。
    默认使用 py -3.10 / py -3 / python 中第一个满足 Python >= 3.10 的解释器。

.PARAMETER Python
    指定 Python 可执行文件（如 C:\Python310\python.exe）。
.PARAMETER WithTestDependencies
    同时安装 scripts/requirements-alpha-verification.txt（跑测试/验证脚本时需要）。
.PARAMETER PipIndexUrl
    pip 镜像地址，例如 https://pypi.tuna.tsinghua.edu.cn/simple。

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\windows\setup-backend.ps1

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\windows\setup-backend.ps1 -WithTestDependencies -PipIndexUrl https://pypi.tuna.tsinghua.edu.cn/simple
#>
[CmdletBinding()]
param(
    [string]$Python = "",
    [switch]$WithTestDependencies,
    [string]$PipIndexUrl = ""
)

$ErrorActionPreference = "Stop"

function Get-RepoRoot {
    return (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
}

function Test-PythonCandidate {
    param([string]$Exe, [string[]]$PrefixArgs)
    try {
        $null = & $Exe @PrefixArgs -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" 2>$null
        return ($LASTEXITCODE -eq 0)
    }
    catch {
        return $false
    }
}

function Resolve-Python {
    param([string]$Explicit)

    if ($Explicit) {
        if (-not (Test-PythonCandidate -Exe $Explicit -PrefixArgs @())) {
            throw "指定的 Python 不可用或版本低于 3.10：$Explicit"
        }
        return @{ Exe = $Explicit; Args = @() }
    }

    $candidates = @(
        @{ Exe = "py"; Args = @("-3.10") },
        @{ Exe = "py"; Args = @("-3") },
        @{ Exe = "python"; Args = @() }
    )
    foreach ($candidate in $candidates) {
        if (Test-PythonCandidate -Exe $candidate.Exe -PrefixArgs $candidate.Args) {
            return $candidate
        }
    }
    throw "未找到 Python >= 3.10。请安装 Python 3.10+（勾选 py launcher），或用 -Python 指定路径。"
}

$repo = Get-RepoRoot
Set-Location $repo
Write-Host "[1/4] 仓库根目录: $repo"

$venvPython = Join-Path $repo ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    $resolved = Resolve-Python -Explicit $Python
    Write-Host "[2/4] 创建虚拟环境 .venv（$($resolved.Exe) $($resolved.Args -join ' ')）"
    & $resolved.Exe @($resolved.Args + @("-m", "venv", ".venv"))
    if ($LASTEXITCODE -ne 0) { throw "创建虚拟环境失败，退出码 $LASTEXITCODE" }
}
else {
    Write-Host "[2/4] 复用已存在的 .venv"
}

if (-not (Test-Path $venvPython)) { throw "未找到 $venvPython" }

# 复用已有 .venv 时也必须确认其 Python 版本满足要求，避免旧环境混入。
$venvVersion = & $venvPython -c "import sys; print(sys.version.split()[0]); raise SystemExit(0 if sys.version_info >= (3, 10) else 1)"
if ($LASTEXITCODE -ne 0) {
    throw "已存在的 .venv Python 版本低于 3.10（当前：$venvVersion）。请删除 .venv 后重新执行本脚本。"
}
Write-Host "[2/4] 使用 Python $venvVersion（$venvPython）"

Write-Host "[3/4] 安装后端运行依赖 backend/requirements.txt"
$pipUpgradeArgs = @("-m", "pip", "install", "--upgrade", "pip")
if ($PipIndexUrl) { $pipUpgradeArgs += @("-i", $PipIndexUrl) }
& $venvPython @pipUpgradeArgs
if ($LASTEXITCODE -ne 0) { throw "pip 升级失败，退出码 $LASTEXITCODE；请检查网络或 -PipIndexUrl。" }

$pipArgs = @("-m", "pip", "install", "-r", "backend/requirements.txt")
if ($PipIndexUrl) { $pipArgs += @("-i", $PipIndexUrl) }
& $venvPython @pipArgs
if ($LASTEXITCODE -ne 0) { throw "后端依赖安装失败，退出码 $LASTEXITCODE" }

if ($WithTestDependencies) {
    Write-Host "[3/4] 安装测试/验证依赖 scripts/requirements-alpha-verification.txt"
    $testArgs = @("-m", "pip", "install", "-r", "scripts/requirements-alpha-verification.txt")
    if ($PipIndexUrl) { $testArgs += @("-i", $PipIndexUrl) }
    & $venvPython @testArgs
    if ($LASTEXITCODE -ne 0) { throw "验证依赖安装失败，退出码 $LASTEXITCODE" }
}

Write-Host "[4/4] 校验依赖导入"
& $venvPython -c "import sys, fastapi, pydantic, uvicorn, httpx; print('Python', sys.version.split()[0]); print('fastapi', fastapi.__version__); print('pydantic', pydantic.__version__); print('uvicorn', uvicorn.__version__); print('httpx', httpx.__version__)"
if ($LASTEXITCODE -ne 0) { throw "依赖导入失败" }

Write-Host ""
Write-Host "完成。下一步："
Write-Host "  1) copy backend\.env.example backend\.env  （真实入口需要填写 QWEN_API_KEY）"
Write-Host "  2) powershell -ExecutionPolicy Bypass -File scripts\windows\start-backend.ps1 -Entry mock"
Write-Host "  3) powershell -ExecutionPolicy Bypass -File scripts\windows\start-frontend.ps1"
