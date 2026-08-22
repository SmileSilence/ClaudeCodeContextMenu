param($TargetDir)

$mimoDir = "C:\Users\19163\.mimocode\bin"
$mimoExe = Join-Path $mimoDir "mimo.exe"

if (-not (Test-Path $mimoExe)) {
    Write-Host "MiMoCode not found: $mimoExe" -ForegroundColor Red
    Read-Host "Press Enter to close"
    exit 1
}

# 确保 npm 目录在 PATH 中（快捷方式启动时 PATH 可能不完整）
$npmDir = "$env:APPDATA\npm"
if (Test-Path $npmDir) {
    $env:Path = "$npmDir;$env:Path"
}

Write-Host "=== MiMoCode ===" -ForegroundColor Cyan

Set-Location $TargetDir
Write-Host "Working directory: $TargetDir" -ForegroundColor Green

& $mimoExe
