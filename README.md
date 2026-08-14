# Claude Code Context Menu

为 Windows 文件夹右键菜单添加 Claude Code 启动项，使用 PowerShell 启动并自动注入 DeepSeek API 环境变量。

启动后默认进入**多模式协调模式**（`deepseek-v4-flash`），使用过程中可通过切换模式自动对应模型：
- 架构 / 编码模式 → `deepseek-v4-pro[1m]`（主力模型）
- 调试 / 多模式协调 / 分析 / 提问模式 → `deepseek-v4-flash`（快速模型）

## 安装

```bash
python main.py install                      # 安装（默认 folder + background）
python main.py install --context folder     # 仅文件夹右键
python main.py install --context background # 仅空白处右键
```

## 移除

```bash
python main.py uninstall
```

## 查看状态

```bash
python main.py status
```
