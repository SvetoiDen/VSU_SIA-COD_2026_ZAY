from dataclasses import dataclass

@dataclass
class Cell:
    row: int
    col: int
    terrain: str
    weight: int

    @property
    def position(self):
        return (self.row, self.col)

    @property
    def walkable(self):
        # Вода проходима, но имеет высокую стоимость.
        return True
