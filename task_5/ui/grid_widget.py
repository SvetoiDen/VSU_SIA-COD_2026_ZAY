from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QFont
from PyQt6.QtWidgets import QWidget, QLabel

from task_5.config import COLORS, CELL_SIZE_CM


class GridWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.grid = None
        self.path = []
        self.start = None
        self.goal = None
        self.rects = []
        self.rectGrid = []
        self.show_path = True
        self.show_line = False
        self.setMinimumSize(500, 400)
        self.cell_pixels = max(24, round(self.logicalDpiX() * CELL_SIZE_CM / 2.54))

        self.label = QLabel("0,0", self)
        self.label.setGeometry(0, 0, 30, 12)
        self.label.setStyleSheet("background: black; color: white")
        self.label.hide()

    def set_data(self, grid, path=None, start=None, goal=None, show_path=True, show_line=False):
        self.grid = grid
        self.path = path or []
        self.start = start
        self.goal = goal
        self.show_path = show_path
        self.show_line = show_line
        if grid is not None:
            self.setFixedSize(grid.cols * self.cell_pixels, grid.rows * self.cell_pixels)
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.grid is None:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)

        rows, cols = self.grid.rows, self.grid.cols
        cell_w = self.cell_pixels
        cell_h = self.cell_pixels
        path_set = set(self.path) if self.show_path else set()

        for r in range(rows):
            rectcol = []
            for c in range(cols):
                cell = self.grid.cells[r][c]
                color = QColor(COLORS[cell.terrain])
                pos = (r, c)
                if pos in path_set:
                    color = QColor(COLORS["path"])
                if pos == self.start:
                    color = QColor(COLORS["start"])
                if pos == self.goal:
                    color = QColor(COLORS["goal"])
                rect = QRectF(c * cell_w, r * cell_h, cell_w, cell_h)
                painter.fillRect(rect, color)
                painter.setPen(QPen(QColor(COLORS["grid"]), 0.5))
                painter.drawRect(rect)
                rectcol.append(rect)
                self.rects.append((rect, r, c))
                if cell_w >= 24 and cell_h >= 20:
                    painter.setPen(Qt.GlobalColor.black)
                    painter.setFont(QFont("Arial", 7))
                    painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(cell.weight))

            self.rectGrid.append(rectcol)

        # Телепорты обозначаются фиолетовыми окружностями поверх ландшафта.
        painter.setPen(QPen(QColor(COLORS["teleport"]), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for teleport in self.grid.teleports:
            for r, c in (teleport.first, teleport.second):
                painter.drawEllipse(
                    QRectF(c * cell_w + cell_w * 0.25, r * cell_h + cell_h * 0.25,
                           cell_w * 0.5, cell_h * 0.5)
                )

        if self.show_line:
            self.draw_path(painter, self.path)

        painter.end()

    def draw_path(
            self,
            painter: QPainter,
            path: list[tuple[int, int]]
    ) -> None:
        cells = self.rectGrid
        if len(path) < 2:
            return

        # Сохраняем текущее состояние QPainter.
        painter.save()

        # Настраиваем перо для отрисовки маршрута.
        pen = QPen(QColor(255, 0, 0))
        pen.setWidth(3)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)

        painter.setPen(pen)

        for i in range(len(path) - 1):
            row1, col1 = path[i]
            row2, col2 = path[i + 1]

            if (
                    not (0 <= row1 < len(cells))
                    or not (0 <= col1 < len(cells[row1]))
                    or not (0 <= row2 < len(cells))
                    or not (0 <= col2 < len(cells[row2]))
            ):
                continue

            start_point = cells[row1][col1].center()
            end_point = cells[row2][col2].center()

            painter.drawLine(start_point, end_point)

        painter.restore()

    def mousePressEvent(self, e):
        p = e.pos()
        x, y = p.x(), p.y()
        for rect, r, c in self.rects:
            if rect.contains(x, y):
                self.label.setGeometry(x + 5, y - 10, 30, 12)
                self.label.setText(f"{r}, {c}")
                self.label.show()
                break
