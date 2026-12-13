"""CLI 入口: python -m src"""
import sys

try:
    # 作为包运行: python -m src
    from .app import main
except ImportError:
    # 作为脚本运行(例如 PyInstaller 指向该文件)
    from src.app import main


if __name__ == '__main__':
    sys.exit(main())
