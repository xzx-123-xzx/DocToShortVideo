#!/usr/bin/env python3
import sys
import subprocess
import os
from pathlib import Path


def main():
    print("🎬 DocToShortVideo - AI 文档转短视频")
    print("=" * 60)
    print("\n请选择要启动的服务:")
    print("1. 启动 FastAPI 后端")
    print("2. 启动 Streamlit 前端")
    print("3. 同时启动后端和前端")

    choice = input("\n请输入选项 (1/2/3): ").strip()

    project_root = Path(__file__).parent
    os.chdir(project_root)

    if choice == "1":
        print("\n🚀 正在启动 FastAPI 后端...")
        subprocess.run(
            [sys.executable, "-m", "uvicorn", "ai_fastapi.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"]
        )
    elif choice == "2":
        print("\n🎨 正在启动 Streamlit 前端...")
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", "ai_streamlit/app.py"]
        )
    elif choice == "3":
        print("\n🚀 正在启动 FastAPI 后端（后台）...")
        backend = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "ai_fastapi.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"]
        )
        print("\n🎨 正在启动 Streamlit 前端...")
        try:
            frontend = subprocess.run(
                [sys.executable, "-m", "streamlit", "run", "ai_streamlit/app.py"]
            )
        finally:
            backend.terminate()
    else:
        print("❌ 无效的选项")


if __name__ == "__main__":
    main()
