# ClaudeCodeContextMenu — 项目规范

> 本文档是项目的规范说明与 AI 助手行为指南。
> **工作区通用规范**参见父目录的 [`CLAUDE.md`](../CLAUDE.md)。

---

## 一、项目概述

为 Windows 文件夹右键菜单添加 Claude Code 启动项。使用 PowerShell 启动，自动注入 DeepSeek API 环境变量。修改 `HKCU\Software\Classes` 注册表，无需管理员权限。

启动后默认进入**多模式协调模式**（`deepseek-v4-flash`），使用过程中通过切换模式自动对应模型：架构 / 编码模式 → `deepseek-v4-pro[1m]`（主力模型），调试 / 多模式协调 / 分析 / 提问模式 → `deepseek-v4-flash`（快速模型）。

**技术要点**：
- 注册表操作使用 `winreg` 标准库
- 启动调用链：右键菜单 → `powershell.exe` → `.ps1` 脚本（设 env vars）→ `claude.cmd`
- 支持两个右键场景：`Directory\shell`（右键文件夹）和 `Directory\Background\shell`（右键文件夹空白区域）
- 单菜单项：`ClaudeCode`
- 图标由 `generate_icon.py` 生成（纯 Python 标准库，Claude 暖橙色星形图标）

---

## 二、项目结构

```
ClaudeCodeContextMenu/
├── main.py                 # 主程序（install / uninstall / status）
├── launcher.ps1            # 启动脚本（PowerShell，默认多模式协调模式）
├── generate_icon.py        # 图标生成器（生成 claude.ico）
├── install.bat             # 一键安装
├── uninstall.bat           # 一键移除
├── status.bat              # 查看状态
├── CLAUDE.md               # 项目规范（本文档）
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

- `HKCU\Software\Classes\Directory\shell\ClaudeCode`
- `HKCU\Software\Classes\Directory\Background\shell\ClaudeCode`

安装时会自动清理旧版双菜单项（`ClaudeCodeV4Pro` / `ClaudeCodeV4Flash`）及旧启动脚本。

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
| 2026-08-14 | v3 | 取消双模型变体，简化为单菜单项（ClaudeCode）；启动默认多模式协调模式（deepseek-v4-flash），使用中切换模式对应模型 |
| 2026-07-25 | v2 | 重构为模版格式（编号章节、添加工作区引用、项目结构、Git 规范）；新增版本记录章节 |
| — | v1 | 初始版本 |
