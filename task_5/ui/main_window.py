from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QSpinBox, QMessageBox, QScrollArea
)

from task_5.config import DEFAULT_ROWS, DEFAULT_COLS
from task_5.generators.island_generator import IslandGenerator
from task_5.services.path_service import PathService
from task_5.ui.grid_widget import GridWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Острова с телепортами — A*")
        self.resize(1200, 800)
        self.generator = IslandGenerator()
        self.path_service = PathService()
        self.grid = None
        self.current_path = []

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        controls = QHBoxLayout()
        controls.addWidget(QLabel("Старт (строка,столбец):"))
        self.start_input = QLineEdit("2,2")
        controls.addWidget(self.start_input)
        controls.addWidget(QLabel("Финиш (строка,столбец):"))
        self.goal_input = QLineEdit("20,30")
        controls.addWidget(self.goal_input)

        self.draw_path = QCheckBox("Отрисовывать путь")
        self.draw_path.setChecked(True)
        controls.addWidget(self.draw_path)

        self.find_button = QPushButton("Воссоздать путь")
        self.find_button.clicked.connect(self.find_path)
        controls.addWidget(self.find_button)

        self.teleports_check = QCheckBox("Телепорты включены")
        self.teleports_check.setChecked(True)
        self.teleports_check.stateChanged.connect(self.toggle_teleports)
        controls.addWidget(self.teleports_check)

        root.addLayout(controls)

        generation = QHBoxLayout()
        generation.addWidget(QLabel("Строки:"))
        self.rows_spin = QSpinBox()
        self.rows_spin.setRange(5, 150)
        self.rows_spin.setValue(DEFAULT_ROWS)
        generation.addWidget(self.rows_spin)
        generation.addWidget(QLabel("Столбцы:"))
        self.cols_spin = QSpinBox()
        self.cols_spin.setRange(5, 200)
        self.cols_spin.setValue(DEFAULT_COLS)
        generation.addWidget(self.cols_spin)
        self.generate_button = QPushButton("Сгенерировать острова")
        self.generate_button.clicked.connect(self.generate_map)
        generation.addWidget(self.generate_button)
        self.status = QLabel("Сгенерируйте карту.")
        generation.addWidget(self.status, 1)
        self.as_K_path = QCheckBox('Воссоздавать "K" пути?')
        self.as_K_path.setChecked(False)
        generation.addWidget(self.as_K_path)
        generation.addWidget(QLabel('Сколько сохранить "K" путей'))
        self.input_k = QSpinBox()
        self.input_k.setRange(1, 500)
        self.input_k.setValue(3)
        generation.addWidget(self.input_k)
        generation.addWidget(QLabel('Выберете конкретный "K" путь'))
        self.input_current_k = QSpinBox()
        self.input_current_k.setRange(1, 500)
        self.input_current_k.setValue(1)
        generation.addWidget(self.input_current_k)

        self.check_line = QCheckBox("Нарисовать линию пути?")
        self.check_line.setChecked(False)
        generation.addWidget(self.check_line)
        root.addLayout(generation)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(False)
        self.grid_widget = GridWidget()
        self.scroll_area.setWidget(self.grid_widget)
        root.addWidget(self.scroll_area, 1)

        self.generate_map()

    @staticmethod
    def parse_position(text):
        parts = text.split(",")
        if len(parts) != 2:
            raise ValueError("Введите координаты в формате строка,столбец.")
        return int(parts[0].strip()), int(parts[1].strip())

    def generate_map(self):
        self.grid = self.generator.generate(
            self.rows_spin.value(), self.cols_spin.value()
        )
        self.grid.teleports_enabled = self.teleports_check.isChecked()
        self.current_path = []
        self.grid_widget.set_data(self.grid)
        self.status.setText(
            f"Карта: {self.grid.rows} × {self.grid.cols}; "
            f"телепортов: {len(self.grid.teleports)}"
        )

    def toggle_teleports(self, state):
        if self.grid is None:
            return
        self.grid.teleports_enabled = bool(state)
        self.current_path = []
        self.grid_widget.set_data(self.grid)
        self.status.setText("Телепорты включены." if state else "Телепорты отключены.")

    def find_path(self):
        if self.grid is None:
            return
        try:
            start = self.parse_position(self.start_input.text())
            goal = self.parse_position(self.goal_input.text())
            if not self.grid.in_bounds(start) or not self.grid.in_bounds(goal):
                raise ValueError("Координаты находятся за пределами карты.")
        except ValueError as error:
            QMessageBox.warning(self, "Некорректные координаты", str(error))
            return

        path, cost = self.path_service.find(self.grid, start, goal)

        if self.as_K_path.isChecked():
            k = self.input_k.value()
            path_k = self.path_service.find_k(self.grid, start, goal, k)
            current_k = self.input_current_k.value()

            if current_k > k:
                QMessageBox.warning(self, "Выход за предел K-путей", "Вы вышли за индекс K-путей. Измените и повторите попытку")
                return

            self.grid_widget.set_K(path_k[current_k])
        else:
            self.grid_widget.set_K()

        self.current_path = path or []
        self.grid_widget.set_data(
            self.grid, path, start, goal, self.draw_path.isChecked(), self.check_line.isChecked()
        )
        if path is None:
            self.status.setText("Маршрут не найден.")
        else:
            self.status.setText(
                f"Стоимость маршрута: {cost}; клеток в пути: {len(path)}"
            )
