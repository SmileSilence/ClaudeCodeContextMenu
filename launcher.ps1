param($TargetDir)

# ── DeepSeek API 环境变量（多模式协调模式） ──
# 启动后默认进入多模式协调模式（对应 deepseek-v4-flash 模型）。
# 使用过程中可通过切换模式自动对应模型：
#   架构 / 编码 模式        → deepseek-v4-pro[1m]（主力模型）
#   调试 / 多模式协调 / 分析 / 提问 模式 → deepseek-v4-flash（快速模型）
$env:ANTHROPIC_BASE_URL = "https://api.deepseek.com/anthropic"
$configPath = Join-Path $PSScriptRoot "config.json"
if (Test-Path $configPath) {
    $config = Get-Content $configPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $env:ANTHROPIC_AUTH_TOKEN = $config.api_key
}
$env:ANTHROPIC_MODEL = "deepseek-v4-flash"
$env:ANTHROPIC_DEFAULT_OPUS_MODEL = "deepseek-v4-flash"
$env:ANTHROPIC_DEFAULT_SONNET_MODEL = "deepseek-v4-flash"
$env:ANTHROPIC_DEFAULT_HAIKU_MODEL = "deepseek-v4-flash"
$env:CLAUDE_CODE_SUBAGENT_MODEL = "deepseek-v4-flash"
$env:CLAUDE_CODE_EFFORT_LEVEL = "max"

Write-Host "╔══════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║ Claude Code — DeepSeek（多模式协调） ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

Set-Location $TargetDir
Write-Host "工作目录: $TargetDir" -ForegroundColor Green
Write-Host ""

& "C:\Users\19163\AppData\Roaming\npm\claude.cmd"
