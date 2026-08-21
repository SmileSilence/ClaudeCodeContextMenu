# Agent 启动 — 右键菜单工具

为 Windows 文件夹右键菜单添加「Agent 启动」级联菜单，下含四个子项：

- **Claude Code** — 使用 PowerShell 启动并自动注入 DeepSeek API 环境变量，默认进入多模式协调模式（`deepseek-v4-flash`）
- **Codex** — 使用 PowerShell 启动并同步 DeepSeek API Key 到 Codex 配置
- **DeepSeek Harness** — 在 `C:\Users\19163\deepseek-harness` checkout 下启动 `pnpm dsh web`（在**独立新窗口**中运行，启动器窗口自动关闭），Web UI 默认 `http://127.0.0.1:3080`，服务就绪后自动打开浏览器（已运行则直接打开）
- **MiMoCode** — 直接启动 `mimo.exe`

API Key 统一从 `D:\Work\Config\AIConfigs\modes-unified\api-keys.json`（单一事实来源）读取，不再使用项目内的 `config.json`。

修改 `HKCU\Software\Classes` 注册表，无需管理员权限。

## 安装

```bash
python main.py install                      # 安装（默认 folder + background）
python main.py install --context folder     # 仅文件夹右键
python main.py install --context background # 仅空白处右键
```

安装时会自动清理旧版菜单项（v3 的 `ClaudeCode`、v2 的 `ClaudeCodeV4Pro` / `ClaudeCodeV4Flash`）及旧启动脚本。

## 移除

```bash
python main.py uninstall
```

## 查看状态

```bash
python main.py status
```

## 图标

由 `generate_icon.py` 生成五个图标（纯 Python 标准库，多分辨率 16/32/48/256px）：

```bash
python generate_icon.py
```

- `claude.ico` — Claude 暖橙色
- `codex.ico` — Codex 青色
- `dsh.ico` — DeepSeek Harness 品牌蓝
- `agent.ico` — Agent 中性蓝
- `mimocode.ico` — MiMoCode 紫罗兰色
