"""应用入口"""
import sys

from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QApplication

from .ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationVersion('1.1.0')
    app.setFont(QFont('Microsoft YaHei UI', 12))
    app.setStyle('Fusion')  # 跨平台一致的现代观感

    window = MainWindow()
    window.show()
    return app.exec_()


if __name__ == '__main__':
    sys.exit(main())
