# Generate 4 quick-launch shortcuts (Claude Code / Codex / DeepSeek Harness / MiMoCode)
# Each shortcut calls agentlaunch.exe <tool> "<workDir>"; icons from exe embedded resources
# (0=agent, 1=claude, 2=codex, 3=dsh, 4=mimocode).
# You can also double-click agentlaunch.exe (no args) to regenerate these shortcuts.
$ErrorActionPreference = 'Stop'

$projectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$exe = Join-Path $projectDir 'agentlaunch.exe'
$workDir = 'D:\Work\Project'

$items = @(
    @{ Name = 'Claude Code';      Tool = 'claude';    IconIndex = 1 },
    @{ Name = 'Codex';            Tool = 'codex';     IconIndex = 2 },
    @{ Name = 'DeepSeek Harness'; Tool = 'dsh';       IconIndex = 3 },
    @{ Name = 'MiMoCode';         Tool = 'mimocode';  IconIndex = 4 }
)

$ws = New-Object -ComObject WScript.Shell
foreach ($item in $items) {
    $lnkPath = Join-Path $projectDir ($item.Name + '.lnk')
    $overwrite = Test-Path $lnkPath
    $lnk = $ws.CreateShortcut($lnkPath)
    $lnk.TargetPath = $exe
    $lnk.Arguments = $item.Tool + ' "' + $workDir + '"'
    $lnk.IconLocation = $exe + ',' + $item.IconIndex
    $lnk.WorkingDirectory = $workDir
    $lnk.Description = 'Quick launch ' + $item.Name + ' (AgentLaunch)'
    $lnk.Save()
    if ($overwrite) { Write-Output ("Updated: " + $lnkPath) }
    else            { Write-Output ("Created: " + $lnkPath) }
}
