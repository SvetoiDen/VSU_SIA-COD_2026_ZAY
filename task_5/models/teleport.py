from dataclasses import dataclass
from typing import Tuple

Position = Tuple[int, int]

@dataclass(frozen=True)
class Teleport:
    first: Position
    second: Position
    cost: int

    def other_end(self, position: Position):
        if position == self.first:
            return self.second
        if position == self.second:
            return self.first
        return None
