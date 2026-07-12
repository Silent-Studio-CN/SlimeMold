"""
Qt 可视化窗口：绘制地图 + 路径推算动画。
基于 PySide6，Win/Mac 原生渲染。
"""
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QGraphicsScene, QGraphicsView,
    QGraphicsRectItem, QGraphicsEllipseItem, QGraphicsTextItem,
    QStatusBar, QWidget, QHBoxLayout
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QBrush, QPen, QColor, QFont

from .console import get_console

# ── 默认样式 ──
DEFAULT_STYLE = {
    "floor": "#f0f0e8",
    "wall": "#2d2d2d",
    "wall_border": "#1a1a1a",
    "path": "#f39c12",
    "path_border": "#e67e22",
    "start": "#e74c3c",
    "goal": "#2ecc71",
    "start_label": "S",
    "goal_label": "G",
    "background": "#1a1a1a",
    "font": "Monaco",
}


def window(slime_mold_instance, start=None, goal=None, strategy="optimal",
           **options):
    """
    打开 Qt 窗口展示网格地图和路径动画。

    位置参数:
        slime_mold_instance: SlimeMold 实例
        start: 起点 (row, col)，默认 (0, 0)
        goal:  终点 (row, col)，默认 (rows-1, cols-1)
        strategy: 'shortest' | 'optimal'

    可选关键字:
        exploration_rate: float = 0.15
        cell_size: int = 40
        delay: float = 0.03
        title: str = "SlimeMold"
        verbose: bool = True
        console_format: str = "rich"
        style: dict = {}   # 覆盖默认颜色/字体
    """
    sm = slime_mold_instance
    grid = sm.grid
    rows, cols = sm.rows, sm.cols

    # ── 参数解析 ──
    exploration_rate = options.get("exploration_rate", 0.15)
    cell_size = options.get("cell_size", 40)
    delay = options.get("delay", 0.03)
    title = options.get("title", "SlimeMold")
    verbose = options.get("verbose", True)
    console_format = options.get("console_format", "rich")
    user_style = options.get("style", {})

    # ── 合并样式 ──
    style = {**DEFAULT_STYLE, **user_style}

    if start is None:
        start = (0, 0)
    if goal is None:
        goal = (rows - 1, cols - 1)

    path = sm.find_path(start, goal, strategy=strategy, exploration_rate=exploration_rate)
    console = get_console(console_format) if verbose else None

    if console:
        if path:
            console.start(start, goal, strategy, len(path) - 1)
        else:
            console.no_path()

    # ── Qt 应用 ──
    app = QApplication.instance()
    if app is None:
        app = QApplication([])

    # ── 窗口 ──
    win = QMainWindow()
    win.setWindowTitle(
        f"{title}  |  {start} → {goal}  |  strategy={strategy}  |  {len(path)} steps"
    )
    win.setFixedSize(cols * cell_size + 20, rows * cell_size + 80)

    # ── 场景 ──
    scene = QGraphicsScene()
    view = QGraphicsView(scene)
    view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    view.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    view.setFixedSize(cols * cell_size + 4, rows * cell_size + 4)
    view.setStyleSheet(f"border: none; background: {style['background']};")

    # ── 颜色 ──
    c_floor = QColor(style["floor"])
    c_wall = QColor(style["wall"])
    c_wall_border = QColor(style["wall_border"])
    c_path = QColor(style["path"])
    c_path_border = QColor(style["path_border"])
    c_start = QColor(style["start"])
    c_goal = QColor(style["goal"])

    # ── 画网格 ──
    for r in range(rows):
        for c in range(cols):
            x, y = c * cell_size, r * cell_size
            rect = QGraphicsRectItem(x, y, cell_size, cell_size)
            if grid[r][c] == 1:
                rect.setBrush(QBrush(c_wall))
                rect.setPen(QPen(c_wall_border, 1))
            else:
                rect.setBrush(QBrush(c_floor))
                rect.setPen(QPen(QColor("#cccccc"), 0.5))
            scene.addItem(rect)

    # ── 画起点/终点标记 ──
    def add_marker(r, c, color, label):
        x, y = c * cell_size, r * cell_size
        margin = cell_size * 0.15
        rect = QGraphicsRectItem(x + margin, y + margin, cell_size - 2 * margin, cell_size - 2 * margin)
        rect.setBrush(QBrush(color))
        rect.setPen(Qt.NoPen)
        scene.addItem(rect)

        text = QGraphicsTextItem(label)
        text.setDefaultTextColor(Qt.white)
        font = QFont(style["font"], int(cell_size * 0.4))
        font.setBold(True)
        text.setFont(font)
        tw = text.boundingRect().width()
        th = text.boundingRect().height()
        text.setPos(x + (cell_size - tw) / 2, y + (cell_size - th) / 2 - 2)
        scene.addItem(text)

    add_marker(*start, c_start, style["start_label"])
    add_marker(*goal, c_goal, style["goal_label"])

    # ── 状态栏 ──
    status = QStatusBar()
    win.setStatusBar(status)
    if not path:
        status.showMessage("无可行路径")
    else:
        status.showMessage(f"准备开始  |  共 {len(path) - 1} 步")

    # ── 主布局 ──
    central = QWidget()
    main_layout = QHBoxLayout(central)
    main_layout.addWidget(view)
    main_layout.setSpacing(0)
    win.setCentralWidget(central)

    win.show()

    if not path:
        app.exec()
        return

    # ── 逐帧动画 ──
    path_items = []
    step_count = 0
    total_steps = max(0, len(path) - 2)

    def draw_frame():
        nonlocal path_items, step_count
        try:
            r, c = next(frame_iter)
        except StopIteration:
            timer.stop()
            status.showMessage(f"完成  |  总步数: {total_steps}  |  策略: {strategy}")
            if console:
                console.done(total_steps, strategy)
            return

        if (r, c) != start and (r, c) != goal:
            x, y = c * cell_size, r * cell_size
            margin = cell_size * 0.25
            oval = QGraphicsEllipseItem(x + margin, y + margin, cell_size - 2 * margin, cell_size - 2 * margin)
            oval.setBrush(QBrush(c_path))
            oval.setPen(QPen(c_path_border, 1.5))
            scene.addItem(oval)
            path_items.append(oval)
            step_count += 1
            status.showMessage(f"步数: {step_count}/{total_steps}  |  当前: ({r}, {c})")
            if console:
                console.step(step_count, total_steps, (r, c), total_steps - step_count)

    frame_iter = iter(path)
    timer = QTimer()
    timer.timeout.connect(draw_frame)
    timer.start(int(delay * 1000))

    app.exec()