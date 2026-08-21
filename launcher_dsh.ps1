param($TargetDir, [switch]$ServerWindow)

# ── DeepSeek Harness（DSH）启动脚本 ──
# DSH 是 Web 服务（默认 http://127.0.0.1:3080），在仓库 checkout 目录下启动。
# 本脚本分两种模式：
#   1. 启动器模式（右键菜单调用，不带 -ServerWindow）：
#      - 端口 3080 已在监听 → 直接打开浏览器，本窗口随即退出
#      - 未运行 → 在【独立新控制台窗口】中重新启动本脚本（-ServerWindow），本窗口随即退出
#   2. 服务窗口模式（-ServerWindow，由启动器在新窗口中调用）：
#      前台保持 pnpm dsh web 日志，后台任务轮询端口就绪后自动打开浏览器
$dshDir = "C:\Users\19163\deepseek-harness"
$dshUrl = "http://127.0.0.1:3080"
$dshPort = 3080

# ── 启动器模式 ──
if (-not $ServerWindow) {
    if (-not (Test-Path $dshDir)) {
        Write-Host "✗ 未找到 DSH checkout: $dshDir" -ForegroundColor Red
        Read-Host "按回车关闭窗口"
        exit 1
    }

    # 已在运行？直接开浏览器
    $listening = Get-NetTCPConnection -LocalPort $dshPort -State Listen -ErrorAction SilentlyContinue
    if ($listening) {
        Write-Host "✓ DeepSeek Harness 已在运行: $dshUrl" -ForegroundColor Green
        Start-Process $dshUrl
        exit 0
    }

    # 未运行：在独立新窗口中启动服务窗口（本窗口随即自动关闭）
    Write-Host "正在独立新窗口启动 DeepSeek Harness..." -ForegroundColor Green
    Start-Process powershell.exe -ArgumentList @(
        '-NoExit', '-ExecutionPolicy', 'Bypass',
        '-File', $PSCommandPath,
        '-ServerWindow'
    )
    exit 0
}

# ── 服务窗口模式（独立新窗口） ──
$Host.UI.RawUI.WindowTitle = "DeepSeek Harness — $dshUrl"

Write-Host "╔══════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║     DeepSeek Harness — Web UI            ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════╝" -ForegroundColor Cyan

Set-Location $dshDir
Write-Host "启动 DeepSeek Harness..." -ForegroundColor Green

# 后台任务：端口就绪后自动打开浏览器（最多等 90 秒）
$opener = Start-Job -ArgumentList $dshUrl -ScriptBlock {
    param($url)
    for ($i = 0; $i -lt 90; $i++) {
        Start-Sleep -Seconds 1
        try {
            $resp = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 2
            if ($resp.StatusCode -eq 200) {
                Start-Process $url
                break
            }
        } catch { }
    }
}

try {
    $pnpm = Get-Command pnpm -ErrorAction SilentlyContinue
    if ($pnpm) {
        & pnpm dsh web
    } else {
        & node "$dshDir\apps\cli\lib\bin.js" web
    }
} finally {
    Stop-Job $opener -ErrorAction SilentlyContinue
    Remove-Job $opener -ErrorAction SilentlyContinue
}
