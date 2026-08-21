param($TargetDir)

$mimoDir = "C:\Users\19163\.mimocode\bin"
$mimoExe = Join-Path $mimoDir "mimo.exe"

if (-not (Test-Path $mimoExe)) {
    Write-Host "MiMoCode not found: $mimoExe" -ForegroundColor Red
    Read-Host "Press Enter to close"
    exit 1
}

Write-Host "=== MiMoCode ===" -ForegroundColor Cyan

Set-Location $TargetDir
Write-Host "Working directory: $TargetDir" -ForegroundColor Green

& $mimoExe
