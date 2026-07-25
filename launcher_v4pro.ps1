param($TargetDir)

# ── DeepSeek API 环境变量（V4 Pro 主力模型） ──
$env:ANTHROPIC_BASE_URL = "https://api.deepseek.com/anthropic"
$configPath = Join-Path $PSScriptRoot "config.json"
if (Test-Path $configPath) {
    $config = Get-Content $configPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $env:ANTHROPIC_AUTH_TOKEN = $config.api_key
}
$env:ANTHROPIC_MODEL = "deepseek-v4-pro[1m]"
$env:ANTHROPIC_DEFAULT_OPUS_MODEL = "deepseek-v4-pro[1m]"
$env:ANTHROPIC_DEFAULT_SONNET_MODEL = "deepseek-v4-pro[1m]"
$env:ANTHROPIC_DEFAULT_HAIKU_MODEL = "deepseek-v4-flash"
$env:CLAUDE_CODE_SUBAGENT_MODEL = "deepseek-v4-flash"
$env:CLAUDE_CODE_EFFORT_LEVEL = "max"

Write-Host "╔══════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║   Claude Code — DeepSeek V4 Pro [1m]     ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

Set-Location $TargetDir
Write-Host "工作目录: $TargetDir" -ForegroundColor Green
Write-Host ""

& "C:\Users\19163\AppData\Roaming\npm\claude.cmd"
