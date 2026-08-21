param($TargetDir)

# ── Codex 启动脚本 ──
# API Key 从 api-keys.json 读取（单一事实来源），并同步到 Codex 的 config.toml。
$apiKeysPath = "D:\Work\Config\AIConfigs\modes-unified\api-keys.json"
$codexConfigPath = Join-Path $HOME ".codex\config.toml"
if (Test-Path $apiKeysPath) {
    $apiKeys = Get-Content $apiKeysPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $apiKey = $apiKeys.providers.deepseek.api_key
    if (Test-Path $codexConfigPath) {
        $content = [System.IO.File]::ReadAllText($codexConfigPath)
        $updated = [regex]::Replace($content, '(experimental_bearer_token\s*=\s*")[^"]*(")', ('${1}' + $apiKey + '${2}'))
        if ($updated -ne $content) {
            # 用 WriteAllText + UTF8Encoding($false)（无 BOM）写回，避免破坏 TOML
            [System.IO.File]::WriteAllText($codexConfigPath, $updated, (New-Object System.Text.UTF8Encoding($false)))
            Write-Host "✓ 已同步 DeepSeek API Key 到 Codex 配置" -ForegroundColor Green
        }
    }
} else {
    Write-Host "⚠ 未找到 API Key 配置: $apiKeysPath" -ForegroundColor Yellow
}

Write-Host "╔══════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║        Codex — DeepSeek                  ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════╝" -ForegroundColor Cyan

Set-Location $TargetDir
Write-Host "工作目录: $TargetDir" -ForegroundColor Green

& "C:\Users\19163\AppData\Local\Programs\OpenAI\Codex\bin\codex.exe"
