param($TargetDir)

# Claude Code launcher script
# DeepSeek API environment variables
$env:ANTHROPIC_BASE_URL = "https://api.deepseek.com/anthropic"
$env:ANTHROPIC_MODEL = "deepseek-v4-flash"
$env:ANTHROPIC_DEFAULT_OPUS_MODEL = "deepseek-v4-flash"
$env:ANTHROPIC_DEFAULT_SONNET_MODEL = "deepseek-v4-flash"
$env:ANTHROPIC_DEFAULT_HAIKU_MODEL = "deepseek-v4-flash"
$env:CLAUDE_CODE_SUBAGENT_MODEL = "deepseek-v4-flash"
$env:CLAUDE_CODE_EFFORT_LEVEL = "max"

# DeepSeek API Key (read from system env vars, set as ANTHROPIC_API_KEY for Claude Code)
$deepseekKey = [System.Environment]::GetEnvironmentVariable("DEEPSEEK_API_KEY", "User")
if ($deepseekKey) {
    $env:ANTHROPIC_API_KEY = $deepseekKey
    Write-Host "Done: ANTHROPIC_API_KEY set (DeepSeek)" -ForegroundColor Green
}
else {
    Write-Host "Warning: DEEPSEEK_API_KEY not found" -ForegroundColor Yellow
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   Claude Code - DeepSeek" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Set-Location $TargetDir
Write-Host "Working directory: $TargetDir" -ForegroundColor Green

& "C:\Users\19163\AppData\Roaming\npm\claude.cmd"