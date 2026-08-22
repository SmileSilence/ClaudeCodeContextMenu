param($TargetDir)

# 确保 npm 目录在 PATH 中（快捷方式启动时 PATH 可能不完整）
$npmDir = "$env:APPDATA\npm"
if (Test-Path $npmDir) {
    $env:Path = "$npmDir;$env:Path"
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "           Codex                        " -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Set-Location $TargetDir
Write-Host "Working directory: $TargetDir" -ForegroundColor Green

& "C:\Users\19163\AppData\Local\Programs\OpenAI\Codex\bin\codex.exe"
