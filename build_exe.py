#!/usr/bin/env python3
"""
AgentLaunchContextMenu 打包脚本
使用 PyInstaller 将项目打包为单文件 EXE
"""

import subprocess
import sys
from pathlib import Path


def main():
    """执行打包"""
    project_dir = Path(__file__).parent
    main_script = project_dir / "main.py"
    dist_dir = project_dir / "dist"
    
    # PyInstaller 参数
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name", "AgentLaunchContextMenu",
        "--distpath", str(dist_dir),
        "--workpath", str(project_dir / "build"),
        "--specpath", str(project_dir),
        "--icon", str(project_dir / "agent.ico"),
        str(main_script),
    ]
    
    print(f"执行打包命令: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=project_dir)
    
    if result.returncode == 0:
        print(f"\n✅ 打包成功！输出目录: {dist_dir}")
        # 清理临时文件
        build_dir = project_dir / "build"
        spec_file = project_dir / "AgentLaunchContextMenu.spec"
        
        if build_dir.exists():
            import shutil
            shutil.rmtree(build_dir)
            print(f"已清理临时目录: {build_dir}")
        
        if spec_file.exists():
            spec_file.unlink()
            print(f"已清理 spec 文件: {spec_file}")
    else:
        print(f"\n❌ 打包失败，错误码: {result.returncode}")
        sys.exit(1)


if __name__ == "__main__":
    main()
