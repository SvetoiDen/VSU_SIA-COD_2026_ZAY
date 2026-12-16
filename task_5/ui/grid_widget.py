from random import randint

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
        self.check_line = False
        self.as_K = False
        self.k_path = []
        self.setMinimumSize(500, 400)
        self.cell_pixels = max(24, round(self.logicalDpiX() * CELL_SIZE_CM / 2.54))

        self.label = QLabel("0,0", self)
        self.label.setGeometry(0, 0, 30, 12)
        self.label.setStyleSheet("background: black; color: white")
        self.label.hide()

    def set_data(self, grid, path=None, start=None, goal=None, show_path=True, check_line=False):
        self.grid = grid
        self.path = path or []
        self.start = start
        self.goal = goal
        self.show_path = show_path
        self.check_line = check_line
        if grid is not None:
            self.setFixedSize(grid.cols * self.cell_pixels, grid.rows * self.cell_pixels)
        self.update()

    def set_K(self, k_path=None):
        self.as_K = k_path is not None
        self.k_path = k_path or []

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.grid is None:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)

        if self.as_K:
            color_k = QColor(randint(0, 255), randint(0, 255), randint(0, 255))
            self.draw_path(painter, color_k, self.k_path)
        else:
            self.draw_path(painter)

        painter.end()

    def draw_path(self, painter: QPainter, k_color=None, k_path=None):
        rows, cols = self.grid.rows, self.grid.cols
        cell_w = self.cell_pixels
        cell_h = self.cell_pixels
        path_set = set(self.path) if self.show_path else set()

        if k_color is None and k_path is None:
            self.__drawRectGrid(painter, rows, cols, cell_w, cell_h, path_set, COLORS['path'])
        else:
            self.__drawRectGrid(painter, rows, cols, cell_w, cell_h, k_path, k_color)

        if self.check_line:
            self.draw_path_line(painter, self.path)

    def __drawRectGrid(self, painter, rows, cols, cell_w, cell_h, path_set, colorpath):
        for r in range(rows):
            rectcol = []
            for c in range(cols):
                cell = self.grid.cells[r][c]
                color = QColor(COLORS[cell.terrain])
                pos = (r, c)

                if pos in path_set:
                    color = QColor(colorpath)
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

        painter.setPen(QPen(QColor(COLORS["teleport"]), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for teleport in self.grid.teleports:
            for r, c in (teleport.first, teleport.second):
                painter.drawEllipse(
                    QRectF(c * cell_w + cell_w * 0.25, r * cell_h + cell_h * 0.25,
                           cell_w * 0.5, cell_h * 0.5)
                )

    def draw_path_line(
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

            # Проверяем корректность координат.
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
