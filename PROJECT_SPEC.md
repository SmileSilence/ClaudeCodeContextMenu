# AgentLaunchContextMenu — 项目特殊规范

## 平台限制
- 仅支持 Windows
- 修改 `HKCU` 注册表，无需管理员权限
- 需要 PowerShell 5.1+

## 依赖
- 无外部依赖，纯 Python 标准库

## 图标
- 由 `generate_icon.py` 生成五个图标：
  - `claude.ico` — Claude 暖橙 `(217, 119, 87)`
  - `codex.ico` — Codex 青色 `(45, 212, 191)`
  - `agent.ico` — Agent 中性蓝 `(96, 165, 250)`
  - `dsh.ico` — DeepSeek Harness 品牌蓝
  - `mimocode.ico` — MiMoCode 紫罗兰色
- 多分辨率：16x16 / 32x32 / 48x48 / 256x256
- 统一的星形（火花）图案 + 深色圆角背景，仅主色不同

## API Key 来源
- 统一从 `D:\Work\Config\AIConfigs\modes-unified\api-keys.json` 读取（单一事实来源）
- 不再使用项目内 `config.json`，安装/状态均不涉及 Key 交互输入

## 变更记录
- 2026-07-22 — 初始版本：右键菜单、bat 快捷脚本、自定义图标生成
- 2026-07-25 — v2 重构：双模型变体（V4 Pro / V4 Flash）、PowerShell 启动、DeepSeek 环境变量注入
- 2026-08-14 — v3 简化：取消双变体，合并为单菜单项（ClaudeCode），默认多模式协调模式（deepseek-v4-flash），使用中切换模式对应模型
- 2026-08-14 — v4 级联菜单：改为「Agent启动 → Claude Code / Codex」，新增 Codex 支持，图标重构为三图标，API Key 改由 api-keys.json 读取
- 2026-08-19 — v8 修复卸载残留 bug：卸载时补删 `shell` 中间键并兜底清理未知残留子键（此前空 `shell` 子键残留导致父键删不掉、「Agent启动」菜单仍显示）；卸载失败改为显式报错，不再静默提示「移除完成」；文档图标章节同步为五图标
