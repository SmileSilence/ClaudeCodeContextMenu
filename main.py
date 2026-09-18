r"""
Agent 启动 右键菜单工具 — Windows 文件夹右键级联菜单
在文件夹右键菜单中添加「Agent 启动」级联菜单，下含「Claude Code」「Codex」「MiMoCode」子项。
使用 PowerShell 启动，自动注入 DeepSeek API 环境变量（API Key 从 api-keys.json 读取）。
修改 HKCU\Software\Classes 注册表，无需管理员权限。
"""

import sys
import argparse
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

# 级联菜单父键配置
AGENT_LAUNCH_KEY = "AgentLaunch"
AGENT_LAUNCH_NAME = "Agent启动"
AGENT_ICON_PATH = PROJECT_DIR / "agent.ico"

# API Key 单一事实来源（api-keys.json，与全局规范一致）
API_KEYS_PATH = Path(r"D:\Work\Config\AIConfigs\modes-unified\api-keys.json")

# 可执行文件路径
CLAUDE_CMD = r"C:\Users\19163\AppData\Roaming\npm\claude.cmd"
CODEX_CMD = r"C:\Users\19163\AppData\Local\Programs\OpenAI\Codex\bin\codex.exe"
MIMOCODE_EXE = r"C:\Users\19163\.mimocode\bin\mimo.exe"

# 注册表基础路径（HKCU 下，无需管理员权限）
REG_PATHS = {
    "folder": r"Software\Classes\Directory\shell",
    "background": r"Software\Classes\Directory\Background\shell",
}

# 同步脚本（存在时，「同步配置」子项才显示）
SYNC_SCRIPT = Path(r"D:\Work\Config\AIConfigs\modes-unified\sync.ps1")

# remove 时需要清理的所有可能子键（含条件性的 SyncConfig，用于清理残留）
ALL_SUBKEYS = ["ClaudeCode", "Codex", "DeepSeekHarness", "MiMoCode", "SyncConfig"]

# 级联菜单子项配置：subkey 名 / 显示名 / 图标路径 / command
# 注意：subkey 必须是「简单名称」（不带点号前缀），
# 否则 Windows 会将其当作命名空间去 CommandStore 查找，无法匹配到嵌套 shell 子键。
def build_submenus(target_var: str) -> list:
    """构建所有应显示的子项（含条件性的「同步配置」）。
    每项含 subkey / name / icon / command 四个字段。"""
    def launcher_cmd(script: Path, keep_open: bool = True) -> str:
        """构建启动脚本命令。
        keep_open=False 时省略 -NoExit：脚本退出后启动器窗口自动关闭
        （launcher_dsh.ps1 会在独立新窗口中启动服务，无需驻留本窗口）。"""
        no_exit = " -NoExit" if keep_open else ""
        return (
            f'powershell.exe{no_exit} -ExecutionPolicy Bypass '
            f'-File "{script}" -TargetDir "{target_var}"'
        )

    items = [
        {
            "subkey": "ClaudeCode",
            "name": "Claude Code",
            "icon": PROJECT_DIR / "claude.ico",
            "command": launcher_cmd(PROJECT_DIR / "launcher_claude.ps1"),
        },
        {
            "subkey": "Codex",
            "name": "Codex",
            "icon": PROJECT_DIR / "codex.ico",
            "command": launcher_cmd(PROJECT_DIR / "launcher_codex.ps1"),
        },
        {
            "subkey": "DeepSeekHarness",
            "name": "DeepSeek Harness",
            "icon": PROJECT_DIR / "dsh.ico",
            # keep_open=False：DSH 在独立新窗口启动服务，启动器窗口不驻留
            "command": launcher_cmd(PROJECT_DIR / "launcher_dsh.ps1", keep_open=False),
        },
        {
            "subkey": "MiMoCode",
            "name": "MiMoCode",
            "icon": PROJECT_DIR / "mimocode.ico",
            "command": launcher_cmd(PROJECT_DIR / "launcher_mimocode.ps1"),
        },
    ]
    # 「同步配置」子项：仅当同步脚本存在时才显示。
    # 同步脚本是可选依赖（由外部统一配置提供），不存在时不应暴露无效的菜单入口。
    if SYNC_SCRIPT.exists():
        items.append({
            "subkey": "SyncConfig",
            "name": "同步配置",
            "icon": PROJECT_DIR / "agent.ico",
            "command": (
                f'powershell.exe -NoExit -ExecutionPolicy Bypass '
                f'-File "{SYNC_SCRIPT}"'
            ),
        })
    return items

# 旧版注册表键（v3 单菜单项 + v2 双菜单项，安装时自动清理）
OLD_REG_KEYS = ["ClaudeCode", "ClaudeCodeV4Pro", "ClaudeCodeV4Flash"]

# v4 首版的旧带点号级联子键（错误写法，带点号前缀，需在 install/uninstall 时清理，
# 否则残留会导致子项重复，且父键因含残留子键而删除失败）
OLD_CASCADE_SUBKEYS = ["AgentLaunch.ClaudeCode", "AgentLaunch.Codex"]

# 旧版启动脚本（安装时自动清理）
OLD_LAUNCHERS = [
    PROJECT_DIR / "launcher.ps1",          # v3 旧名（已被 launcher_claude.ps1 取代）
    PROJECT_DIR / "launcher_v4pro.ps1",    # v2
    PROJECT_DIR / "launcher_v4flash.ps1",  # v2
]


# ── 旧菜单清理 ───────────────────────────────────────
def remove_old_menu():
    """移除旧版本（v3 单菜单项 + v2 双菜单项）的注册表键和旧启动脚本。"""
    removed_any = False

    # 删除旧的注册表键（每个键含各自 command 子键）
    for context in ["folder", "background"]:
        base = REG_PATHS[context]
        for reg_key in OLD_REG_KEYS:
            for path in [rf"{base}\{reg_key}\command", rf"{base}\{reg_key}"]:
                try:
                    winreg.DeleteKey(winreg.HKEY_CURRENT_USER, path)
                    print(f"  ✓ 已清理旧菜单: HKCU\\{path}")
                    removed_any = True
                except FileNotFoundError:
                    pass
                except OSError as e:
                    print(f"  ⚠ 清理旧菜单失败: HKCU\\{path}: {e}")

    # 清理 v4 首版的旧带点号级联子键（位于父键的 shell 子键下）。
    # 若不清除，install 后新旧子键并存导致菜单重复，且 uninstall 时父键因含残留子键而删除失败。
    for context in ["folder", "background"]:
        base = REG_PATHS[context]
        for subkey in OLD_CASCADE_SUBKEYS:
            for path in [
                rf"{base}\{AGENT_LAUNCH_KEY}\shell\{subkey}\command",
                rf"{base}\{AGENT_LAUNCH_KEY}\shell\{subkey}",
            ]:
                try:
                    winreg.DeleteKey(winreg.HKEY_CURRENT_USER, path)
                    print(f"  ✓ 已清理旧级联子键: HKCU\\{path}")
                    removed_any = True
                except FileNotFoundError:
                    pass
                except OSError as e:
                    print(f"  ⚠ 清理旧级联子键失败: HKCU\\{path}: {e}")

    # 删除旧的启动脚本（如果存在）
    for launcher in OLD_LAUNCHERS:
        if launcher.exists():
            launcher.unlink()
            print(f"  ✓ 已删除旧启动脚本: {launcher.name}")
            removed_any = True

    if removed_any:
        print()


# ── 注册表操作 ───────────────────────────────────────
def add_context_menu(context: str) -> bool:
    """
    添加级联右键菜单（父键 + 各子项）。
    context: "folder"（右键文件夹）或 "background"（右键空白区域）
    """
    target_var = "%1" if context == "folder" else "%V"
    base = REG_PATHS[context]
    parent_path = f"{base}\\{AGENT_LAUNCH_KEY}"

    # 动态构建子项列表（「同步配置」子项仅在 sync.ps1 存在时加入）
    submenus = build_submenus(target_var)

    # 父键（MUIVerb 显示名 + Icon + SubCommands）
    # 注意：有子菜单的键，其默认值必须保持为空，显示名改用 MUIVerb 值；
    # 若给这类键设置了默认值，Windows 不会显示其子菜单（微软 SubCommands 级联菜单文档规定）。
    try:
        key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, parent_path)
        winreg.SetValueEx(key, "MUIVerb", 0, winreg.REG_SZ, AGENT_LAUNCH_NAME)
        winreg.SetValueEx(key, "Icon", 0, winreg.REG_SZ, str(AGENT_ICON_PATH))
        # SubCommands 必须为空字符串：Windows 静态级联菜单靠「空 SubCommands + 嵌套 shell 子键」实现，
        # 若写入子命令名列表（如 "ClaudeCode;Codex"），Windows 会去 CommandStore 查找而无法展开嵌套子键。
        winreg.SetValueEx(key, "SubCommands", 0, winreg.REG_SZ, "")
        # 清除旧版本可能残留的默认值「Agent启动」：残留默认值仍违反「默认值必须为空」的规则，子菜单依旧不显示。
        try:
            winreg.DeleteValue(key, "")
        except FileNotFoundError:
            pass
        winreg.CloseKey(key)
        print(f"  ✓ 已创建父键: HKCU\\{parent_path}")
    except OSError as e:
        print(f"  ✗ 创建父键失败: {e}")
        return False

    # 子项：\shell\<subkey>（MUIVerb 显示名 + Icon）+ \command（默认值）
    # 子项本身也是「含 command 子键的键」，默认值同样必须为空，显示名改用 MUIVerb。
    for sub in submenus:
        submenu_path = f"{parent_path}\\shell\\{sub['subkey']}"
        command_path = f"{submenu_path}\\command"

        try:
            key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, submenu_path)
            winreg.SetValueEx(key, "MUIVerb", 0, winreg.REG_SZ, sub["name"])
            winreg.SetValueEx(key, "Icon", 0, winreg.REG_SZ, str(sub["icon"]))
            # 清除旧版本可能残留的默认值，避免子项同样因默认值非空而不显示。
            try:
                winreg.DeleteValue(key, "")
            except FileNotFoundError:
                pass
            winreg.CloseKey(key)
        except OSError as e:
            print(f"  ✗ 创建子项失败: HKCU\\{submenu_path}: {e}")
            return False

        # command 直接取自 build_submenus 预生成的字符串，不再在此处拼接 launcher + TargetDir
        command = sub["command"]
        try:
            key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, command_path)
            winreg.SetValueEx(key, "", 0, winreg.REG_SZ, command)
            winreg.CloseKey(key)
            print(f"  ✓ 已创建子项: {sub['name']}")
            print(f"    命令: {command}")
        except OSError as e:
            print(f"  ✗ 创建命令键失败: HKCU\\{command_path}: {e}")
            return False

    return True


def remove_context_menu(context: str) -> bool:
    """移除级联右键菜单。按「子项 command → 子项键 → shell 中间键 → 父键」顺序删除。"""
    base = REG_PATHS[context]
    parent_path = f"{base}\\{AGENT_LAUNCH_KEY}"
    shell_path = f"{parent_path}\\shell"
    errors = []

    # 先删除各子项的 command 与子项键。
    # 遍历固定的 ALL_SUBKEYS（含条件性的 SyncConfig），而非动态构建的列表：
    # 即使 sync.ps1 已不存在，「同步配置」残留键也能被清理干净。
    for subkey in ALL_SUBKEYS:
        submenu_path = f"{shell_path}\\{subkey}"
        command_path = f"{submenu_path}\\command"
        for path in [command_path, submenu_path]:
            try:
                winreg.DeleteKey(winreg.HKEY_CURRENT_USER, path)
                print(f"  ✓ 已删除: HKCU\\{path}")
            except FileNotFoundError:
                print(f"  - 不存在，跳过: HKCU\\{path}")
            except OSError as e:
                errors.append(f"HKCU\\{path}: {e}")

    # 兜底清理 shell 子键下不在 ALL_SUBKEYS 清单内的残留子键（旧版本遗留）。
    # winreg.DeleteKey 不能删除仍含子键的键，任何残留都会连锁导致父键删除失败、
    # 「Agent启动」菜单项继续显示（2026-08 实际发生的卸载残留问题）。
    try:
        shell_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, shell_path)
        try:
            count, _, _ = winreg.QueryInfoKey(shell_key)
            leftovers = [winreg.EnumKey(shell_key, i) for i in range(count)]
        finally:
            winreg.CloseKey(shell_key)
        for subkey in leftovers:
            if subkey in ALL_SUBKEYS:
                continue  # 上一步已处理过，避免重复报错
            for path in [rf"{shell_path}\{subkey}\command", rf"{shell_path}\{subkey}"]:
                try:
                    winreg.DeleteKey(winreg.HKEY_CURRENT_USER, path)
                    print(f"  ✓ 已清理残留子键: HKCU\\{path}")
                except FileNotFoundError:
                    pass
                except OSError as e:
                    errors.append(f"HKCU\\{path}: {e}")
    except FileNotFoundError:
        pass  # shell 子键本就不存在，无需兜底

    # 删除 shell 中间键本身：即使所有子项已删光，残留的空 shell 子键
    # 依然会让父键删除失败，菜单项将继续显示。
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, shell_path)
        print(f"  ✓ 已删除: HKCU\\{shell_path}")
    except FileNotFoundError:
        print(f"  - 不存在，跳过: HKCU\\{shell_path}")
    except OSError as e:
        errors.append(f"HKCU\\{shell_path}: {e}")

    # 最后删除父键
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, parent_path)
        print(f"  ✓ 已删除: HKCU\\{parent_path}")
    except FileNotFoundError:
        print(f"  - 不存在，跳过: HKCU\\{parent_path}")
    except OSError as e:
        errors.append(f"HKCU\\{parent_path}: {e}")

    # 删除失败必须显式报告：此前错误被静默收集而 main 仍打印「移除完成」，
    # 用户无从察觉卸载未生效。
    if errors:
        print("  ✗ 以下键删除失败（右键菜单可能仍显示）:")
        for err in errors:
            print(f"    - {err}")

    return len(errors) == 0


def check_status() -> dict:
    """检查级联菜单父键状态。返回 {context: 状态}。"""
    status = {}
    for context in ["folder", "background"]:
        parent_path = f"{REG_PATHS[context]}\\{AGENT_LAUNCH_KEY}"
        try:
            winreg.OpenKey(winreg.HKEY_CURRENT_USER, parent_path)
            status[context] = "已安装"
        except FileNotFoundError:
            status[context] = "未安装"
    return status


# ── UI ───────────────────────────────────────────────
def print_banner():
    print("=" * 55)
    print("  Agent 启动 右键菜单工具 — Claude Code / Codex / MiMoCode")
    print("=" * 55)


def main():
    parser = argparse.ArgumentParser(
        description="为 Windows 文件夹右键菜单添加 Agent 启动级联菜单（Claude Code / Codex / MiMoCode）"
    )
    subparsers = parser.add_subparsers(dest="action", help="操作")

    # install
    install_parser = subparsers.add_parser("install", help="安装右键菜单")
    install_parser.add_argument(
        "--context", choices=["folder", "background", "both"],
        default="both",
        help="菜单作用范围（默认: both）"
    )

    # uninstall
    uninstall_parser = subparsers.add_parser("uninstall", help="移除右键菜单")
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
        # 自动清理旧版本（v3 单菜单项 + v2 双菜单项）
        remove_old_menu()

        contexts = ["folder", "background"] if args.context == "both" else [args.context]

        print("正在安装级联右键菜单...\n")
        for ctx in contexts:
            ctx_label = "文件夹右键" if ctx == "folder" else "文件夹空白处右键"
            print(f"  [{ctx_label}]")
            add_context_menu(ctx)
            print()

        print("安装完成。在文件夹上右键即可看到「Agent 启动」级联菜单。")

    elif args.action == "uninstall":
        contexts = ["folder", "background"] if args.context == "both" else [args.context]

        print("正在移除级联右键菜单...\n")
        all_ok = True
        for ctx in contexts:
            ctx_label = "文件夹右键" if ctx == "folder" else "文件夹空白处右键"
            print(f"  [{ctx_label}]")
            if not remove_context_menu(ctx):
                all_ok = False
            print()

        if all_ok:
            print("移除完成。")
        else:
            print("移除未完全成功，请按上方错误信息处理后重试。")

    elif args.action == "status":
        print()
        status = check_status()
        for ctx, state in status.items():
            ctx_label = "文件夹右键" if ctx == "folder" else "文件夹空白处右键"
            icon = "✓" if state == "已安装" else "✗"
            print(f"  {icon} {ctx_label}: {state}")

        print(f"  父键图标: {AGENT_ICON_PATH}")
        for sub in build_submenus("%1"):
            print(f"  {sub['name']}: {sub['command']}")
        print(f"  同步脚本: {SYNC_SCRIPT} {'（存在，显示「同步配置」子项）' if SYNC_SCRIPT.exists() else '（不存在，隐藏「同步配置」子项）'}")
        print()

        # API Key 来源（api-keys.json 单一事实来源）
        print("[API Key]")
        print(f"  来源 = {API_KEYS_PATH}")
        if API_KEYS_PATH.exists():
            print("  ✓ 文件存在")
        else:
            print("  ✗ 文件不存在")
        print()


if __name__ == "__main__":
    main()
