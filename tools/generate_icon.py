"""将项目 SVG 图标渲染为 Windows ICO。"""
from pathlib import Path

from PyQt5.QtCore import QByteArray, QSize, Qt
from PyQt5.QtGui import QImage, QPainter
from PyQt5.QtSvg import QSvgRenderer


ROOT = Path(__file__).resolve().parents[1]
svg_path = ROOT / "assets" / "port-terminator.svg"
ico_path = ROOT / "assets" / "port-terminator.ico"

renderer = QSvgRenderer(QByteArray(svg_path.read_bytes()))
images = []
for size in (16, 24, 32, 48, 64, 128, 256):
    image = QImage(QSize(size, size), QImage.Format_ARGB32)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.Antialiasing)
    renderer.render(painter)
    painter.end()
    images.append(image)

# Qt 的 ICO 写入器支持将多张 QImage 写入同一个图标文件。
writer = __import__("PyQt5.QtGui", fromlist=["QImageWriter"]).QImageWriter(str(ico_path), b"ico")
if not writer.write(images[-1]):
    raise SystemExit(f"无法写入 ICO: {writer.errorString()}")
print(f"已生成: {ico_path}")
