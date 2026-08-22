param($TargetDir, [switch]$ServerWindow)

# DeepSeek Harness (DSH) launcher script
# DSH is a web service (default http://127.0.0.1:3080)
$dshDir = "C:\Users\19163\deepseek-harness"
$dshUrl = "http://127.0.0.1:3080"
$dshPort = 3080

# Launcher mode
if (-not $ServerWindow) {
    if (-not (Test-Path $dshDir)) {
        Write-Host "Error: DSH checkout not found: $dshDir" -ForegroundColor Red
        Read-Host "Press Enter to close"
        exit 1
    }

    # Already running?
    $listening = Get-NetTCPConnection -LocalPort $dshPort -State Listen -ErrorAction SilentlyContinue
    if ($listening) {
        Write-Host "Done: DeepSeek Harness is already running: $dshUrl" -ForegroundColor Green
        exit 0
    }

    # Not running: start in a new window
    Write-Host "Starting DeepSeek Harness in a new window..." -ForegroundColor Green
    Start-Process powershell.exe -ArgumentList @(
        '-NoExit', '-ExecutionPolicy', 'Bypass',
        '-File', $PSCommandPath,
        '-ServerWindow'
    )
    exit 0
}

# Server window mode
$Host.UI.RawUI.WindowTitle = "DeepSeek Harness - $dshUrl"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   DeepSeek Harness - Web UI" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Set-Location $dshDir
Write-Host "Starting DeepSeek Harness..." -ForegroundColor Green

# Background job: open browser when port is ready (max 90 seconds)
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
    # Ensure pnpm is in PATH
    $npmDir = "$env:APPDATA\npm"
    if (Test-Path $npmDir) {
        $env:Path = "$npmDir;$env:Path"
    }

    $pnpm = Get-Command pnpm -ErrorAction SilentlyContinue
    if ($pnpm) {
        & pnpm dsh web --no-open
    } else {
        Write-Host "pnpm not found, trying node directly..." -ForegroundColor Yellow
        & node "$dshDir\apps\cli\lib\bin.js" web --no-open
    }
} finally {
    Stop-Job $opener -ErrorAction SilentlyContinue
    Remove-Job $opener -ErrorAction SilentlyContinue
}