#Requires -Version 5.1
<#
.SYNOPSIS
    检查后端健康状态，可选发送一次 /api/v1/ask 请求。

.DESCRIPTION
    使用 HttpWebRequest 并显式按 UTF-8 解码响应，兼容 Windows PowerShell 5.1
    （Invoke-RestMethod 在缺少 charset 时可能按 Latin-1 解码中文）。
    健康检查失败时返回退出码 1，成功返回 0。

.PARAMETER BaseUrl
    后端地址，默认 http://127.0.0.1:8000。
.PARAMETER Ask
    可选：发送该问题到 POST /api/v1/ask。
.PARAMETER ConversationId
    可选：追问时传入的 conversation_id（UUID）。

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\windows\check-health.ps1

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\windows\check-health.ps1 -Ask "国家奖学金申请需要哪些条件？"
#>
[CmdletBinding()]
param(
    [string]$BaseUrl = "http://127.0.0.1:8000",
    [string]$Ask = "",
    [string]$ConversationId = ""
)

$ErrorActionPreference = "Stop"
$BaseUrl = $BaseUrl.TrimEnd("/")

function Invoke-Utf8Request {
    param(
        [string]$Method,
        [string]$Url,
        [byte[]]$Body = $null
    )

    $request = [System.Net.HttpWebRequest]::Create($Url)
    $request.Method = $Method
    $request.Accept = "application/json"
    $request.Timeout = 60000
    $request.ReadWriteTimeout = 60000

    if ($null -ne $Body) {
        $request.ContentType = "application/json; charset=utf-8"
        $request.ContentLength = $Body.Length
        $stream = $request.GetRequestStream()
        try { $stream.Write($Body, 0, $Body.Length) } finally { $stream.Dispose() }
    }

    $response = $null
    try {
        $response = $request.GetResponse()
    }
    catch [System.Net.WebException] {
        $response = $_.Exception.Response
        if ($null -eq $response) { throw }
    }

    $status = [int]$response.StatusCode
    $reader = New-Object System.IO.StreamReader($response.GetResponseStream(), [System.Text.Encoding]::UTF8)
    try { $text = $reader.ReadToEnd() } finally { $reader.Dispose(); $response.Dispose() }

    return @{ Status = $status; Text = $text }
}

try {
    $healthResult = Invoke-Utf8Request -Method "GET" -Url "$BaseUrl/api/v1/health"
}
catch {
    Write-Host "[ERROR] 健康检查请求失败：$($_.Exception.Message)" -ForegroundColor Red
    Write-Host "排查：后端是否已启动？端口是否正确？是否被防火墙/代理拦截？"
    exit 1
}

if ($healthResult.Status -ne 200) {
    Write-Host "[ERROR] 健康检查返回 HTTP $($healthResult.Status)：$($healthResult.Text)" -ForegroundColor Red
    exit 1
}

$health = $healthResult.Text | ConvertFrom-Json
Write-Host "[OK] GET $BaseUrl/api/v1/health"
$health | ConvertTo-Json -Depth 5

if ($Ask) {
    $payload = @{ query = $Ask }
    if ($ConversationId) { $payload["conversation_id"] = $ConversationId }
    $json = $payload | ConvertTo-Json -Compress
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)

    try {
        $askResult = Invoke-Utf8Request -Method "POST" -Url "$BaseUrl/api/v1/ask" -Body $bytes
    }
    catch {
        Write-Host "[ERROR] 问答请求失败：$($_.Exception.Message)" -ForegroundColor Red
        exit 1
    }

    Write-Host ""
    Write-Host "POST $BaseUrl/api/v1/ask -> HTTP $($askResult.Status)"
    if ($askResult.Status -ne 200) {
        Write-Host "[ERROR] 问答未返回 200：$($askResult.Text)" -ForegroundColor Red
        if ($askResult.Status -eq 503) {
            Write-Host "503 通常表示：真实入口缺少 QWEN_API_KEY，或 approved/ 下没有审核通过的资料包。"
        }
        exit 1
    }

    $response = $askResult.Text | ConvertFrom-Json
    Write-Host "status: $($response.status)"
    if ($response.answer) { Write-Host "answer: $($response.answer)" }
    if ($response.clarifying_question) { Write-Host "clarifying_question: $($response.clarifying_question)" }
    if ($response.warnings) { Write-Host "warnings: $($response.warnings | ConvertTo-Json -Compress)" }
    if ($response.citations) { Write-Host "citations: $($response.citations.Count)" }
    $response | ConvertTo-Json -Depth 8
}

exit 0
