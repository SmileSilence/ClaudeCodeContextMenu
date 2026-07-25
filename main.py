"""
Claude Code Context Menu — Windows 右键菜单工具
为文件夹右键菜单添加两个 Claude Code 启动项（V4 Pro / V4 Flash），
使用 PowerShell 启动并注入 DeepSeek API 环境变量。
"""

import sys
import os
import json
import argparse
import subprocess
from pathlib import Path

# 强制 UTF-8 输出，避免 GBK 编码问题
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

if sys.platform == "win32":
    import winreg
else:
    print("错误：此工具仅支持 Windows 平台。")
    sys.exit(1)


# ── 常量 ──────────────────────────────────────────────
PROJECT_DIR = Path(__file__).parent
ICON_PATH = PROJECT_DIR / "claude.ico"
CONFIG_PATH = PROJECT_DIR / "config.json"

# Claude 可执行文件路径
CLAUDE_CMD = r"C:\Users\19163\AppData\Roaming\npm\claude.cmd"

# 旧的单菜单项（安装时自动清理）
OLD_MENU_KEY = "ClaudeCode"
OLD_LAUNCHER = PROJECT_DIR / "launcher.bat"

# 注册表基础路径（HKCU 下，无需管理员权限）
REG_PATHS = {
    "folder": r"Software\Classes\Directory\shell",
    "background": r"Software\Classes\Directory\Background\shell",
}

# 两个模型变体配置
VARIANTS = {
    "v4pro": {
        "menu_name": "Claude Code (V4 Pro)",
        "reg_key": "ClaudeCodeV4Pro",
        "launcher": PROJECT_DIR / "launcher_v4pro.ps1",
    },
    "v4flash": {
        "menu_name": "Claude Code (V4 Flash)",
        "reg_key": "ClaudeCodeV4Flash",
        "launcher": PROJECT_DIR / "launcher_v4flash.ps1",
    },
}


# ── 旧菜单清理 ───────────────────────────────────────
def remove_old_menu():
    """移除旧版本（v1）的单菜单项和 launcher.bat。"""
    removed_any = False

    # 删除旧注册表键
    for context in ["folder", "background"]:
        base = REG_PATHS[context]
        for path in [rf"{base}\{OLD_MENU_KEY}\command", rf"{base}\{OLD_MENU_KEY}"]:
            try:
                winreg.DeleteKey(winreg.HKEY_CURRENT_USER, path)
                print(f"  ✓ 已清理旧菜单: HKCU\\{path}")
                removed_any = True
            except FileNotFoundError:
                pass
            except OSError as e:
                print(f"  ⚠ 清理旧菜单失败: HKCU\\{path}: {e}")

    # 删除旧的 launcher.bat
    if OLD_LAUNCHER.exists():
        OLD_LAUNCHER.unlink()
        print(f"  ✓ 已删除旧启动脚本: {OLD_LAUNCHER.name}")
        removed_any = True

    if removed_any:
        print()


# ── 注册表操作 ───────────────────────────────────────
def get_menu_key_path(context: str, variant: str) -> str:
    """获取完整的注册表菜单键路径。"""
    base = REG_PATHS[context]
    return f"{base}\\{VARIANTS[variant]['reg_key']}"


def add_context_menu(context: str, variant: str) -> bool:
    """
    添加右键菜单项。
    context: "folder"（右键文件夹）或 "background"（右键空白区域）
    variant: "v4pro" 或 "v4flash"
    """
    target_var = "%1" if context == "folder" else "%V"
    key_path = get_menu_key_path(context, variant)
    menu_name = VARIANTS[variant]["menu_name"]
    launcher = VARIANTS[variant]["launcher"]

    if not launcher.exists():
        print(f"  ✗ 启动脚本不存在: {launcher}")
        return False

    # 菜单键（名称 + 图标）
    try:
        key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path)
        winreg.SetValueEx(key, "", 0, winreg.REG_SZ, menu_name)
        winreg.SetValueEx(key, "Icon", 0, winreg.REG_SZ, str(ICON_PATH))
        winreg.CloseKey(key)
        print(f"  ✓ 已创建菜单键: HKCU\\{key_path}")
    except OSError as e:
        print(f"  ✗ 创建菜单键失败: {e}")
        return False

    # 命令键：使用 PowerShell 调用 .ps1 启动脚本
    command_path = f"{key_path}\\command"
    command = (
        f'powershell.exe -NoExit -ExecutionPolicy Bypass '
        f'-File "{launcher}" -TargetDir "{target_var}"'
    )
    try:
        key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, command_path)
        winreg.SetValueEx(key, "", 0, winreg.REG_SZ, command)
        winreg.CloseKey(key)
        print(f"  ✓ 已创建命令键: HKCU\\{command_path}")
        print(f"    命令: {command}")
    except OSError as e:
        print(f"  ✗ 创建命令键失败: {e}")
        return False

    return True


def remove_context_menu(context: str, variant: str) -> bool:
    """移除右键菜单项。"""
    key_path = get_menu_key_path(context, variant)
    command_path = f"{key_path}\\command"

    errors = []
    for path in [command_path, key_path]:
        try:
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, path)
            print(f"  ✓ 已删除: HKCU\\{path}")
        except FileNotFoundError:
            print(f"  - 不存在，跳过: HKCU\\{path}")
        except OSError as e:
            errors.append(f"HKCU\\{path}: {e}")

    return len(errors) == 0


def check_status() -> dict:
    """检查当前菜单项状态。返回 {variant: {context: 状态}}。"""
    status = {}
    for variant_key in VARIANTS:
        status[variant_key] = {}
        for context in ["folder", "background"]:
            key_path = get_menu_key_path(context, variant_key)
            try:
                winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path)
                status[variant_key][context] = "已安装"
            except FileNotFoundError:
                status[variant_key][context] = "未安装"
    return status


def load_config() -> dict:
    """从 config.json 加载配置，不存在则返回空字典。"""
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def save_config(api_key: str):
    """保存 API Key 到 config.json。"""
    CONFIG_PATH.write_text(
        json.dumps({"api_key": api_key}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def mask_key(api_key: str) -> str:
    """脱敏展示 Key：前 4 位 + ... + 后 4 位。"""
    if len(api_key) <= 8:
        return api_key[:2] + "***" + api_key[-2:]
    return api_key[:4] + "..." + api_key[-4:]


def prompt_api_key(existing_key: str | None) -> str | None:
    """
    交互式输入 API Key。
    - 有已有 Key → 提示可回车保留 / 输入新 Key / 输入 - 清除
    - 无已有 Key → 提示输入
    返回新的 Key，输入 - 返回 None（清除）。
    """
    if existing_key:
        print(f"当前 Key: {mask_key(existing_key)}")
        print("  Enter = 保留  |  输入新 Key = 更新  |  - = 清除")
        new_key = input("API Key: ").strip()
        if new_key == "":
            print("  → 保留原 Key\n")
            return existing_key
        elif new_key == "-":
            print("  → 已清除 Key\n")
            return None
        else:
            print("  → 已更新 Key\n")
            return new_key
    else:
        print("请输入 DeepSeek API Key（从 platform.deepseek.com 获取）")
        while True:
            new_key = input("API Key: ").strip()
            if new_key:
                print()
                return new_key
            print("  ⚠ Key 不能为空，请重新输入")


# ── UI ───────────────────────────────────────────────
def print_banner():
    print("=" * 55)
    print("  Claude Code 右键菜单工具 — DeepSeek 双模型版")
    print("=" * 55)


def main():
    parser = argparse.ArgumentParser(
        description="为 Windows 文件夹右键菜单添加 Claude Code 启动项（V4 Pro / V4 Flash）"
    )
    subparsers = parser.add_subparsers(dest="action", help="操作")

    # install
    install_parser = subparsers.add_parser("install", help="安装右键菜单")
    install_parser.add_argument(
        "--variant", choices=["v4pro", "v4flash", "both"],
        default="both",
        help="模型变体（默认: both）"
    )
    install_parser.add_argument(
        "--context", choices=["folder", "background", "both"],
        default="both",
        help="菜单作用范围（默认: both）"
    )

    # uninstall
    uninstall_parser = subparsers.add_parser("uninstall", help="移除右键菜单")
    uninstall_parser.add_argument(
        "--variant", choices=["v4pro", "v4flash", "both"],
        default="both",
        help="模型变体（默认: both）"
    )
    uninstall_parser.add_argument(
        "--context", choices=["folder", "background", "both"],
        default="both",
        help="菜单作用范围（默认: both）"
    )

    # status
    subparsers.add_parser("status", help="查看安装状态")

    args = parser.parse_args()

    if args.action is None:
        parser.print_help()
        return

    print_banner()

    if args.action == "install":
        # ── API Key 配置 ──
        config = load_config()
        existing_key = config.get("api_key")
        new_key = prompt_api_key(existing_key)
        if new_key:
            save_config(new_key)
        elif existing_key:
            # 用户选择清除 → 删除 config.json
            if CONFIG_PATH.exists():
                CONFIG_PATH.unlink()
                print("  ✓ 已删除配置文件\n")

        # 自动清理旧版本
        remove_old_menu()

        variants = [k for k in VARIANTS] if args.variant == "both" else [args.variant]
        contexts = ["folder", "background"] if args.context == "both" else [args.context]

        print("正在安装右键菜单...\n")
        for vk in variants:
            label = VARIANTS[vk]["menu_name"]
            print(f"[{label}]")
            for ctx in contexts:
                ctx_label = "文件夹右键" if ctx == "folder" else "文件夹空白处右键"
                print(f"  [{ctx_label}]")
                add_context_menu(ctx, vk)
            print()

        print(f"安装完成。在文件夹上右键即可看到菜单项。")

    elif args.action == "uninstall":
        variants = [k for k in VARIANTS] if args.variant == "both" else [args.variant]
        contexts = ["folder", "background"] if args.context == "both" else [args.context]

        print("正在移除右键菜单...\n")
        for vk in variants:
            label = VARIANTS[vk]["menu_name"]
            print(f"[{label}]")
            for ctx in contexts:
                ctx_label = "文件夹右键" if ctx == "folder" else "文件夹空白处右键"
                print(f"  [{ctx_label}]")
                remove_context_menu(ctx, vk)
            print()

        print("移除完成。")

    elif args.action == "status":
        print()
        status = check_status()
        for vk, ctx_status in status.items():
            label = VARIANTS[vk]["menu_name"]
            print(f"[{label}]")
            for ctx, state in ctx_status.items():
                ctx_label = "文件夹右键" if ctx == "folder" else "文件夹空白处右键"
                icon = "✓" if state == "已安装" else "✗"
                print(f"  {icon} {ctx_label}: {state}")
            launcher = VARIANTS[vk]["launcher"]
            print(f"  启动脚本: {launcher}")
            print()

        print(f"图标路径: {ICON_PATH}")
        print()

        # API Key 状态
        config = load_config()
        api_key = config.get("api_key")
        print("[API Key]")
        if api_key:
            print(f"  ✓ 已配置: {mask_key(api_key)}")
        else:
            print("  ✗ 未配置 — 请运行 install 设置 Key")
        print()


if __name__ == "__main__":
    main()
