# AgentLaunchContextMenu — 项目规范

> 本文档是项目的规范说明与 AI 助手行为指南。
> **工作区通用规范**参见父目录的 [`AGENTS.md`](../AGENTS.md)。

---

## 一、项目概述

为 Windows 文件夹右键菜单添加「Agent 启动」级联菜单，下含「Claude Code」「Codex」「DeepSeek Harness」「MiMoCode」四个子项。Claude Code / Codex 使用 PowerShell 启动并自动注入 DeepSeek API 环境变量（API Key 从 api-keys.json 读取）；DeepSeek Harness 在 checkout 目录启动 `pnpm dsh web`（Web UI，默认 127.0.0.1:3080）；MiMoCode 直接启动 mimo.exe。修改 `HKCU\Software\Classes` 注册表，无需管理员权限。

Claude Code 启动后默认进入**多模式协调模式**（`deepseek-v4-flash`），使用过程中通过切换模式自动对应模型：架构 / 编码模式 → `deepseek-v4-pro[1m]`（主力模型），调试 / 多模式协调 / 分析 / 提问模式 → `deepseek-v4-flash`（快速模型）。Codex 启动后自动同步 DeepSeek API Key 到 Codex 配置。DeepSeek Harness 不注入环境变量，直接启动 Web UI（端口已占用则仅打开浏览器）。

**技术要点**：
- 注册表操作使用 `winreg` 标准库
- 启动调用链：右键菜单 → `powershell.exe` → `.ps1` 脚本（设 env vars / 同步 Key / 启动 dsh）→ `claude.cmd` / `codex` / `pnpm dsh web`
- 支持两个右键场景：`Directory\shell`（右键文件夹）和 `Directory\Background\shell`（右键文件夹空白区域）
- 级联菜单父键：`AgentLaunch`（显示名「Agent启动」），下含子项 `ClaudeCode` / `Codex` / `DeepSeekHarness` / `MiMoCode`（嵌套 shell 子键，简单名称）
- 图标由 `generate_icon.py` 生成（纯 Python 标准库，五个图标：claude.ico 暖橙 / codex.ico 青色 / dsh.ico 品牌蓝 / agent.ico 中性蓝 / mimocode.ico 紫罗兰色）
- API Key 单一事实来源：`D:\Work\Config\AIConfigs\modes-unified\api-keys.json`

---

## 二、项目结构

```
AgentLaunchContextMenu/
├── main.py                 # 主程序（install / uninstall / status）
├── launcher_claude.ps1     # Claude Code 启动脚本（读 api-keys.json）
├── launcher_codex.ps1      # Codex 启动脚本（同步 Key 到 config.toml）
├── launcher_dsh.ps1        # DeepSeek Harness 启动脚本（独立新窗口启动 pnpm dsh web + 自动开浏览器）
├── launcher_mimocode.ps1   # MiMoCode 启动脚本（启动 mimo.exe）
├── generate_icon.py        # 图标生成器（生成 claude.ico / codex.ico / dsh.ico / agent.ico / mimocode.ico）
├── install.bat             # 一键安装
├── uninstall.bat           # 一键移除
├── status.bat              # 查看状态
├── AGENTS.md               # 项目规范（本文档）
├── README.md               # 使用说明
└── requirements.txt        # Python 依赖
```

---

## 三、项目专属规范

### 3.1 命令说明

```bash
python main.py install                      # 安装（默认 folder + background）
python main.py install --context folder     # 仅文件夹右键
python main.py install --context background # 仅空白处右键
python main.py uninstall                    # 移除
python main.py status                       # 查看状态
```

### 3.2 注册表路径

级联菜单父键（两个 context 各一套）：

- `HKCU\Software\Classes\Directory\shell\AgentLaunch`
  - `HKCU\Software\Classes\Directory\shell\AgentLaunch\shell\ClaudeCode`
  - `HKCU\Software\Classes\Directory\shell\AgentLaunch\shell\Codex`
  - `HKCU\Software\Classes\Directory\shell\AgentLaunch\shell\DeepSeekHarness`
  - `HKCU\Software\Classes\Directory\shell\AgentLaunch\shell\MiMoCode`
- `HKCU\Software\Classes\Directory\Background\shell\AgentLaunch`（结构相同，command 目标变量用 `%V`）

父键与每个子项的显示名均使用 `MUIVerb` 值，**默认值保持为空**；父键含 `Icon`（agent.ico）与 `SubCommands`（值为**空字符串**），每个子项含 `Icon` 与 `command`。

> 级联菜单采用 Windows 静态级联菜单的「嵌套键」方式：父键 `SubCommands` 值为空字符串，子项作为父键 `shell` 子键下的**简单名称**子键（`ClaudeCode` / `Codex` / `DeepSeekHarness` / `MiMoCode`，不带点号前缀）。若 `SubCommands` 写入子命令名列表或子键名带点号前缀，Windows 会去 `CommandStore` 查找命名空间，导致子项无法展开。
>
> 另一个关键约束：**有子菜单的键（父键、以及含 `command` 子键的子项）默认值必须为空**，显示名须改用 `MUIVerb` 值。若给这类键设置了默认值（例如把「Agent启动」写进默认值），Windows 不会显示其子菜单。因此父键与子项的显示名都通过 `MUIVerb` 写入，并确保默认值为空。

安装时会自动清理旧版菜单项（v3 的 `ClaudeCode`、v2 的 `ClaudeCodeV4Pro` / `ClaudeCodeV4Flash`）及旧启动脚本（`launcher.ps1` / `launcher_v4pro.ps1` / `launcher_v4flash.ps1`）。

**卸载删除顺序**：按「子项 `command` → 子项键 → `shell` 中间键 → 父键」逐层删除。`winreg.DeleteKey` 不能删除仍含子键的键——若不删中间的 `shell` 子键（即使已空），父键删除必然失败，残留的父键（带 `MUIVerb=Agent启动`）仍会被 Windows 渲染进右键菜单；卸载时还会兜底清理 `shell` 下不在子项清单内的未知残留子键。删除失败必须显式报错，不得静默提示「移除完成」。

### 3.3 环境变量配置

启动默认进入**多模式协调模式**，环境变量按 `deepseek-v4-flash` 注入；使用过程中切换模式自动对应模型：

| 变量 | 启动默认（多模式协调） | 架构 / 编码模式 |
|------|------------------------|-----------------|
| `ANTHROPIC_BASE_URL` | `https://api.deepseek.com/anthropic` | 同 |
| `ANTHROPIC_MODEL` | `deepseek-v4-flash` | `deepseek-v4-pro[1m]` |
| `ANTHROPIC_DEFAULT_OPUS_MODEL` | `deepseek-v4-flash` | `deepseek-v4-pro[1m]` |
| `ANTHROPIC_DEFAULT_SONNET_MODEL` | `deepseek-v4-flash` | `deepseek-v4-pro[1m]` |
| `ANTHROPIC_DEFAULT_HAIKU_MODEL` | `deepseek-v4-flash` | `deepseek-v4-flash` |
| `CLAUDE_CODE_SUBAGENT_MODEL` | `deepseek-v4-flash` | `deepseek-v4-flash` |
| `CLAUDE_CODE_EFFORT_LEVEL` | `max` | `max` |

> 调试 / 分析 / 提问模式与多模式协调一致，均为 `deepseek-v4-flash`。模式与模型映射见全局规范 `~/.claude/agents/*.md`。

Codex 启动不注入 `ANTHROPIC_*` 环境变量，而是从 `api-keys.json` 读取 Key 并同步写入 `~/.codex/config.toml` 的 `experimental_bearer_token` 字段（用无 BOM 的 UTF-8 写回，避免破坏 TOML）。

「Agent启动」级联菜单下含「同步配置」子项，仅当 `D:\Work\Config\AIConfigs\modes-unified\sync.ps1` 存在时才显示；点击后执行同步（把统一配置 `modes.json` 同步到 `ClaudeCode-Config\modes.json` 与 `Codex-Config\modes.json`）。启动脚本（`launcher_claude.ps1` / `launcher_codex.ps1`）不再在启动工具前自动执行同步。

---

## 四、Git 规范

- 主分支：`main`
- 分支命名：`feat/xxx`（功能）、`fix/xxx`（修复）、`refactor/xxx`（重构）、`docs/xxx`（文档）
- 一个提交对应一个逻辑变更，不混入无关修改

---

## 五、项目专属规范

> 参见 `PROJECT_SPEC.md`。

---

---

## 版本记录

| 日期 | 版本 | 变更说明 |
|------|------|----------|
| 2026-08-19 | v8 | 修复卸载残留 bug：删除父键前先删 `shell` 中间键并兜底清理未知残留子键（空 `shell` 残留曾导致父键删不掉、菜单仍显示）；卸载失败改为显式报错（此前静默提示「移除完成」） |
| 2026-08-19 | v7 | 新增「MiMoCode」子项（launcher_mimocode.ps1：启动 mimo.exe）；图标生成器扩为五图标（+mimocode.ico 紫罗兰色） |
| 2026-08-19 | v6 | DeepSeek Harness 改为在独立新窗口启动服务：launcher_dsh.ps1 双模式（启动器模式检测端口后拉起 `-ServerWindow` 新窗口并自动关闭，服务窗口前台运行 pnpm dsh web）；main.py 中 DSH 子项命令不再带 `-NoExit` |
| 2026-08-14 | v5 | 新增「DeepSeek Harness」子项（launcher_dsh.ps1：pnpm dsh web + 端口检测 + 自动开浏览器）；图标生成器扩为四图标（+dsh.ico 品牌蓝） |
| 2026-08-14 | v4 | 改为级联菜单「Agent启动 → Claude Code / Codex」；API Key 改由 api-keys.json 读取（移除 config.json 及交互式输入）；新增 launcher_claude.ps1 / launcher_codex.ps1；图标生成器重构为三图标（claude/codex/agent） |
| 2026-08-14 | v3 | 取消双模型变体，简化为单菜单项（ClaudeCode）；启动默认多模式协调模式（deepseek-v4-flash），使用中切换模式对应模型 |
| 2026-07-25 | v2 | 重构为模版格式（编号章节、添加工作区引用、项目结构、Git 规范）；新增版本记录章节 |
| — | v1 | 初始版本 |
