from typing import Dict, List, Tuple
from .cell import Cell
from .teleport import Teleport

Position = Tuple[int, int]

class Grid:
    """Модель карты. Не зависит от PyQt и способа отображения."""

    def __init__(self, rows: int, cols: int):
        self.rows = rows
        self.cols = cols
        self.cells: List[List[Cell]] = []
        self.teleports: List[Teleport] = []
        self.teleports_enabled = True
        self._teleport_lookup: Dict[Position, list] = {}

    def in_bounds(self, pos: Position) -> bool:
        r, c = pos
        return 0 <= r < self.rows and 0 <= c < self.cols

    def cell(self, pos: Position) -> Cell:
        return self.cells[pos[0]][pos[1]]

    def set_cells(self, cells):
        self.cells = cells

    def set_teleports(self, teleports):
        self.teleports = list(teleports)
        self._teleport_lookup = {}
        for teleport in self.teleports:
            self._teleport_lookup.setdefault(teleport.first, []).append(teleport)
            self._teleport_lookup.setdefault(teleport.second, []).append(teleport)

    def neighbors(self, pos: Position):
        """Соседи по четырём направлениям. Вес — стоимость входа в клетку."""
        r, c = pos
        for nr, nc in ((r-1,c), (r+1,c), (r,c-1), (r,c+1)):
            nxt = (nr, nc)
            if self.in_bounds(nxt):
                yield nxt, self.cell(nxt).weight

        if self.teleports_enabled:
            for teleport in self._teleport_lookup.get(pos, []):
                destination = teleport.other_end(pos)
                if destination is not None:
                    yield destination, teleport.cost
