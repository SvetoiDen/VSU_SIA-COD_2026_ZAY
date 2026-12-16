from typing import List, Tuple
from .cell import Cell
from .teleport import Teleport

Position = Tuple[int, int]


class Grid:
    """Модель карты, не зависящая от PyQt."""

    def __init__(self, rows: int, cols: int):
        self.rows = rows
        self.cols = cols
        self.cells: List[List[Cell]] = []
        self.teleports: List[Teleport] = []
        self.teleports_enabled = True
        self._teleport_lookup = [
            [[] for _ in range(cols)] for _ in range(rows)
        ]

    def in_bounds(self, pos: Position) -> bool:
        row, col = pos
        return 0 <= row < self.rows and 0 <= col < self.cols

    def cell(self, pos: Position) -> Cell:
        return self.cells[pos[0]][pos[1]]

    def set_cells(self, cells):
        self.cells = cells

    def set_teleports(self, teleports):
        self.teleports = list(teleports)
        self._teleport_lookup = [
            [[] for _ in range(self.cols)] for _ in range(self.rows)
        ]

        for teleport in self.teleports:
            r1, c1 = teleport.first
            r2, c2 = teleport.second
            self._teleport_lookup[r1][c1].append(teleport)
            self._teleport_lookup[r2][c2].append(teleport)

    def neighbors(self, pos: Position):
        row, col = pos

        for nr, nc in (
            (row - 1, col), (row + 1, col),
            (row, col - 1), (row, col + 1)
        ):
            next_pos = (nr, nc)
            if self.in_bounds(next_pos):
                yield next_pos, self.cell(next_pos).weight

        if self.teleports_enabled:
            for teleport in self._teleport_lookup[row][col]:
                destination = teleport.other_end(pos)
                if destination is not None:
                    yield destination, teleport.cost
