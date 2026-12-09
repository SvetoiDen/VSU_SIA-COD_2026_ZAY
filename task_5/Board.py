from interface.AbstractBoard import AbstractBoard


class Board(AbstractBoard):
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h

    @property
    def width(self) -> int:
        return self.w

    @property
    def height(self) -> int:
        return self.h

    def draw(self) -> None:
        pass
