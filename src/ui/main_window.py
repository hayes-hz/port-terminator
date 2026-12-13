"""主窗口 - 复刻截图 UI"""
import re
from typing import List, Optional

from PyQt5.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt5.QtGui import QFont, QIcon, QPixmap, QPainter, QColor, QBrush
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFrame, QListWidget, QListWidgetItem,
    QMessageBox, QStatusBar, QSizePolicy,
)

from .styles import STYLES
from ..core.models import PortOccupant
from ..core.port_query import query_port
from ..core.process_kill import kill_occupants, KillResult


# 端口号校验
PORT_RE = re.compile(r'^\d{1,5}$')


def make_bolt_icon() -> QIcon:
    """绘制紫色闪电图标 (避免外部资源依赖)"""
    pixmap = QPixmap(QSize(64, 64))
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setBrush(QBrush(QColor('#7C3AED')))
    painter.setPen(Qt.NoPen)

    # 闪电形状 (多边形)
    from PyQt5.QtCore import QPointF
    from PyQt5.QtGui import QPolygonF
    poly = QPolygonF([
        QPointF(34, 6),  QPointF(14, 34), QPointF(28, 34),
        QPointF(22, 58), QPointF(50, 26), QPointF(36, 26),
        QPointF(42, 6),
    ])
    painter.drawPolygon(poly)
    painter.end()
    return QIcon(pixmap)


class QueryWorker(QThread):
    """后台查询 - 不阻塞 UI"""
    finished = pyqtSignal(list)  # List[PortOccupant]
    failed = pyqtSignal(str)

    def __init__(self, port: int):
        super().__init__()
        self.port = port

    def run(self):
        try:
            result = query_port(self.port)
            self.finished.emit(result)
        except Exception as e:
            self.failed.emit(str(e))


class KillWorker(QThread):
    """后台杀进程 - 不阻塞 UI"""
    finished = pyqtSignal(list)  # List[KillResult]
    failed = pyqtSignal(str)

    def __init__(self, occupants: List[PortOccupant]):
        super().__init__()
        self.occupants = occupants

    def run(self):
        try:
            results = kill_occupants(self.occupants)
            self.finished.emit(results)
        except Exception as e:
            self.failed.emit(str(e))


class PortRow(QFrame):
    """单条进程行: PID + 进程名 + 协议 + 地址"""
    def __init__(self, occ: PortOccupant, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QFrame {
                background: white;
                border: 1px solid #E5E2F5;
                border-radius: 10px;
            }
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(16)

        # 进程名
        name_lbl = QLabel(occ.process_name or '?')
        name_lbl.setStyleSheet("font-size: 18px; font-weight: 600; color: #2D2A4A; border: none;")
        name_lbl.setMinimumWidth(170)
        layout.addWidget(name_lbl)

        # PID
        pid_lbl = QLabel(f"PID {occ.pid}")
        pid_lbl.setStyleSheet("font-size: 16px; color: #7C3AED; font-weight: 600; border: none;")
        pid_lbl.setMinimumWidth(90)
        layout.addWidget(pid_lbl)

        # 协议
        proto_lbl = QLabel(occ.proto)
        proto_lbl.setStyleSheet(f"""
            font-size: 13px; font-weight: 600; padding: 4px 11px;
            border-radius: 11px; border: none;
            color: {'#0E7CC2' if occ.proto == 'TCP' else '#C2410C'};
            background: {'#DBEAFE' if occ.proto == 'TCP' else '#FED7AA'};
        """)
        layout.addWidget(proto_lbl)

        # 地址
        addr_lbl = QLabel(occ.local_addr)
        addr_lbl.setStyleSheet("font-size: 15px; color: #5A5775; font-family: 'Consolas', monospace; border: none;")
        addr_lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        layout.addWidget(addr_lbl)

        # 状态 (TCP 才显示)
        if occ.proto == 'TCP' and occ.state:
            state_lbl = QLabel(occ.state)
            state_lbl.setStyleSheet("font-size: 13px; color: #8B89A8; border: none;")
            layout.addWidget(state_lbl)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('端口终结者  v1.1.0 · PyQt5 · Windows')
        self.setWindowIcon(make_bolt_icon())
        self.setMinimumSize(1000, 750)
        self.resize(1280, 900)

        self.current_occupants: List[PortOccupant] = []
        self.current_port: Optional[int] = None
        self.query_worker: Optional[QueryWorker] = None
        self.kill_worker: Optional[KillWorker] = None

        self._build_ui()
        self.setStyleSheet(STYLES)

    # ---------- UI 构建 ----------
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(30, 24, 30, 18)
        root.setSpacing(18)

        # --- 头部: 图标 + 标题 ---
        header = QHBoxLayout()
        header.setSpacing(16)

        self.icon_lbl = QLabel('⚡')
        self.icon_lbl.setObjectName('iconLabel')
        self.icon_lbl.setFixedSize(64, 64)
        self.icon_lbl.setAlignment(Qt.AlignCenter)
        self.icon_lbl.setPixmap(make_bolt_icon().pixmap(56, 56))
        header.addWidget(self.icon_lbl)

        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        self.title_lbl = QLabel('端口终结者')
        self.title_lbl.setObjectName('titleLabel')
        title_box.addWidget(self.title_lbl)
        self.subtitle_lbl = QLabel('一键查询 · 一键结束  ·  端口占用终结者')
        self.subtitle_lbl.setObjectName('subtitleLabel')
        title_box.addWidget(self.subtitle_lbl)
        header.addLayout(title_box)
        header.addStretch()
        root.addLayout(header)

        # --- 输入区 ---
        input_row = QHBoxLayout()
        input_row.setSpacing(12)

        self.input_field = QLineEdit()
        self.input_field.setObjectName('inputField')
        self.input_field.setMinimumHeight(54)
        self.input_field.setPlaceholderText('输入端口号, 如 8080')
        self.input_field.returnPressed.connect(self._on_query)
        input_row.addWidget(self.input_field, 1)

        self.query_btn = QPushButton('🔍 查询')
        self.query_btn.setObjectName('queryBtn')
        self.query_btn.setCursor(Qt.PointingHandCursor)
        self.query_btn.setMinimumHeight(54)
        self.query_btn.clicked.connect(self._on_query)
        input_row.addWidget(self.query_btn)

        self.kill_btn = QPushButton('⚡ 结束占用')
        self.kill_btn.setObjectName('killBtn')
        self.kill_btn.setCursor(Qt.PointingHandCursor)
        self.kill_btn.setMinimumHeight(54)
        self.kill_btn.setEnabled(False)
        self.kill_btn.clicked.connect(self._on_kill)
        input_row.addWidget(self.kill_btn)
        root.addLayout(input_row)

        # --- 结果卡片 ---
        self.result_card = QFrame()
        self.result_card.setObjectName('resultCard')
        card_layout = QVBoxLayout(self.result_card)
        card_layout.setContentsMargins(20, 18, 20, 18)
        card_layout.setSpacing(14)

        self.result_title = QLabel('准备就绪')
        self.result_title.setObjectName('resultTitle')
        card_layout.addWidget(self.result_title)

        # 占位/空状态标签
        self.empty_lbl = QLabel('在上方输入端口号, 然后点击「查询」')
        self.empty_lbl.setObjectName('resultEmpty')
        self.empty_lbl.setAlignment(Qt.AlignCenter)
        self.empty_lbl.setMinimumHeight(340)
        card_layout.addWidget(self.empty_lbl)

        # 进程列表 (默认隐藏)
        self.process_list = QListWidget()
        self.process_list.setObjectName('processList')
        self.process_list.setSpacing(8)
        self.process_list.setVisible(False)
        self.process_list.setStyleSheet("QListWidget::item { background: transparent; border: none; padding: 0; }")
        card_layout.addWidget(self.process_list)

        card_layout.addStretch()
        root.addWidget(self.result_card, 1)

        # --- 状态栏 ---
        self.status = QStatusBar()
        self.status.setObjectName('statusBar')
        self.setStatusBar(self.status)
        self._set_status('就绪  ·  请输入端口号 (1-65535)')

    # ---------- 状态栏 ----------
    def _set_status(self, text: str):
        self.status.showMessage(text)

    # ---------- 校验 ----------
    def _parse_port(self) -> Optional[int]:
        text = self.input_field.text().strip()
        if not text:
            self._set_status('⚠ 请输入端口号')
            self.input_field.setFocus()
            return None
        if not PORT_RE.match(text):
            self._set_status('⚠ 端口号格式错误, 应为 1-65535 的整数')
            self.input_field.selectAll()
            self.input_field.setFocus()
            return None
        port = int(text)
        if not (1 <= port <= 65535):
            self._set_status('⚠ 端口号超出范围 1-65535')
            return None
        return port

    # ---------- 查询 ----------
    def _on_query(self):
        port = self._parse_port()
        if port is None:
            return

        # 防止重复点击
        if self.query_worker and self.query_worker.isRunning():
            return
        if self.kill_worker and self.kill_worker.isRunning():
            self._set_status('⚠ 上一操作未结束, 请稍候')
            return

        self._set_busy(True, f'正在查询端口 {port} ...')
        self.query_worker = QueryWorker(port)
        self.query_worker.finished.connect(lambda r: self._on_query_done(port, r))
        self.query_worker.failed.connect(self._on_query_failed)
        self.query_worker.start()

    def _on_query_done(self, port: int, occupants: List[PortOccupant]):
        self._set_busy(False)
        self.current_occupants = occupants
        self.current_port = port

        if not occupants:
            self._show_empty(port)
            self.kill_btn.setEnabled(False)
        else:
            self._show_occupants(port, occupants)
            self.kill_btn.setEnabled(True)

    def _on_query_failed(self, err: str):
        self._set_busy(False)
        self._set_status(f'❌ 查询失败: {err}')
        QMessageBox.critical(self, '查询失败', f'查询过程出错:\n{err}')

    def _show_empty(self, port: int):
        self.result_title.setText(f'占用进程 / 端口 {port}')
        self.empty_lbl.setText(f'✓ 端口 {port} 当前空闲, 无占用进程')
        self.empty_lbl.setStyleSheet("""
            color: #2EAD6B;
            font-size: 22px;
            font-weight: 600;
        """)
        self.empty_lbl.setVisible(True)
        self.process_list.setVisible(False)
        self._set_status(f'✓ 端口 {port} 空闲')

    def _show_occupants(self, port: int, occupants: List[PortOccupant]):
        self.result_title.setText(f'占用进程 / 端口 {port}  ·  共 {len(occupants)} 个')
        self.process_list.clear()
        for occ in occupants:
            item = QListWidgetItem()
            row = PortRow(occ)
            item.setSizeHint(row.sizeHint())
            self.process_list.addItem(item)
            self.process_list.setItemWidget(item, row)
        self.process_list.setVisible(True)
        self.empty_lbl.setVisible(False)
        self._set_status(f'🔍 端口 {port} 被 {len(occupants)} 个进程占用')

    # ---------- 杀进程 ----------
    def _on_kill(self):
        if not self.current_occupants:
            return
        if self.kill_worker and self.kill_worker.isRunning():
            return

        # 确认框
        lines = '\n'.join(
            f'  · {o.process_name or "?"} (PID {o.pid}, {o.proto}, {o.local_addr})'
            for o in self.current_occupants
        )
        reply = QMessageBox.question(
            self,
            '确认强制结束',
            f'确认强制结束？\n\n以下 {len(self.current_occupants)} 个进程将被强制结束:\n{lines}\n\n此操作不可撤销!',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            self._set_status('已取消')
            return

        self._set_busy(True, f'正在结束 {len(self.current_occupants)} 个进程 ...')
        self.kill_btn.setEnabled(False)
        self.kill_worker = KillWorker(self.current_occupants)
        self.kill_worker.finished.connect(self._on_kill_done)
        self.kill_worker.failed.connect(self._on_kill_failed)
        self.kill_worker.start()

    def _on_kill_done(self, results: list):
        self._set_busy(False)
        ok = sum(1 for r in results if r.success)
        fail = len(results) - ok
        port = self.current_port

        # 弹结果
        lines = []
        for r in results:
            mark = '✓' if r.success else '✗'
            lines.append(f'  {mark} {r.process_name} (PID {r.pid})  —  {r.message}')
        body = '\n'.join(lines)
        if fail == 0:
            QMessageBox.information(self, '结束完成', f'全部 {ok} 个进程已结束:\n\n{body}')
        else:
            QMessageBox.warning(self, '部分失败', f'成功 {ok}, 失败 {fail}:\n\n{body}')

        # 自动重新查询
        if port is not None:
            self._set_status(f'已结束 {ok} 个, 失败 {fail}  ·  重新查询端口 {port} ...')
            self._on_query()
        else:
            self._set_status(f'已结束 {ok} 个, 失败 {fail}')

    def _on_kill_failed(self, err: str):
        self._set_busy(False)
        self._set_status(f'❌ 结束失败: {err}')
        QMessageBox.critical(self, '结束失败', f'结束过程出错:\n{err}')

    # ---------- 状态切换 ----------
    def _set_busy(self, busy: bool, msg: Optional[str] = None):
        self.input_field.setEnabled(not busy)
        self.query_btn.setEnabled(not busy)
        if busy:
            if msg:
                self._set_status(msg)
        else:
            if not self.current_occupants:
                self.kill_btn.setEnabled(False)
