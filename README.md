# Claude Code Context Menu

为 Windows 文件夹右键菜单添加两个 Claude Code 启动项：
- **Claude Code (V4 Pro)** — DeepSeek V4 Pro [1m] 主力模型
- **Claude Code (V4 Flash)** — DeepSeek V4 Flash 快速模型

使用 PowerShell 启动，自动注入 DeepSeek API 环境变量。

## 安装

```bash
# 安装两个变体（默认）
python main.py install

# 仅安装 V4 Pro
python main.py install --variant v4pro

# 仅安装 V4 Flash
python main.py install --variant v4flash
```

## 移除

```bash
python main.py uninstall
```

## 查看状态

```bash
python main.py status
```
