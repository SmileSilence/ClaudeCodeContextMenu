# ClaudeCodeContextMenu — 项目特殊规范

## 平台限制
- 仅支持 Windows
- 修改 `HKCU` 注册表，无需管理员权限
- 需要 PowerShell 5.1+

## 依赖
- 无外部依赖，纯 Python 标准库

## 图标
- 由 `generate_icon.py` 生成 `claude.ico`
- 多分辨率：16x16 / 32x32 / 48x48 / 256x256
- Claude 暖橙色星形（火花）图案，深色背景

## 变更记录
- 2026-07-22 — 初始版本：右键菜单、bat 快捷脚本、自定义图标生成
- 2026-07-25 — v2 重构：双模型变体（V4 Pro / V4 Flash）、PowerShell 启动、DeepSeek 环境变量注入
- 2026-08-14 — v3 简化：取消双变体，合并为单菜单项（ClaudeCode），默认多模式协调模式（deepseek-v4-flash），使用中切换模式对应模型
