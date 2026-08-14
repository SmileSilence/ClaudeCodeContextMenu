param($TargetDir)

# ── DeepSeek API 环境变量（多模式协调模式） ──
# API Key 从 api-keys.json 读取（单一事实来源），不再使用 config.json。
# 启动后默认进入多模式协调模式（对应 deepseek-v4-flash 模型）。
# 使用过程中可通过切换模式自动对应模型：
#   架构 / 编码 模式        → deepseek-v4-pro[1m]（主力模型）
#   调试 / 多模式协调 / 分析 / 提问 模式 → deepseek-v4-flash（快速模型）
$apiKeysPath = "D:\Work\Config\AIConfigs\modes-unified\api-keys.json"
if (Test-Path $apiKeysPath) {
    $apiKeys = Get-Content $apiKeysPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $env:ANTHROPIC_AUTH_TOKEN = $apiKeys.providers.deepseek.api_key
} else {
    Write-Host "⚠ 未找到 API Key 配置: $apiKeysPath" -ForegroundColor Yellow
}
$env:ANTHROPIC_BASE_URL = "https://api.deepseek.com/anthropic"
$env:ANTHROPIC_MODEL = "deepseek-v4-flash"
$env:ANTHROPIC_DEFAULT_OPUS_MODEL = "deepseek-v4-flash"
$env:ANTHROPIC_DEFAULT_SONNET_MODEL = "deepseek-v4-flash"
$env:ANTHROPIC_DEFAULT_HAIKU_MODEL = "deepseek-v4-flash"
$env:CLAUDE_CODE_SUBAGENT_MODEL = "deepseek-v4-flash"
$env:CLAUDE_CODE_EFFORT_LEVEL = "max"

Write-Host "╔══════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║   Claude Code — DeepSeek（多模式协调）   ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════╝" -ForegroundColor Cyan

Set-Location $TargetDir
Write-Host "工作目录: $TargetDir" -ForegroundColor Green

& "C:\Users\19163\AppData\Roaming\npm\claude.cmd"
