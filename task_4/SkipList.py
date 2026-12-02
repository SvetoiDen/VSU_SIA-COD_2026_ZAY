import random
from typing import Any, Iterator, List, Optional


class SkipList:
    # внутренний класс узла
    class _Node:
        def __init__(self, value: Any, level: int) -> None:
            self.value = value
            self.forward: List[Optional["SkipList._Node"]] = [None] * (level + 1)

    def __init__(
            self,
            p: float = 0.5,
            max_level: int = 32,
            rng: Optional[random.Random] = None,
    ) -> None:
        if not (0.0 < p < 1.0):
            raise ValueError("Или 0 или 1")
        if max_level < 1:
            raise ValueError("Больше или равно 1")

        self._p = p
        self._max_level = max_level
        self._rng = rng if rng is not None else random.Random()
        self._head = SkipList._Node(None, max_level)
        self._level = 0  # самый верхний занятый уровень
        self._size = 0

    def _random_level(self) -> int:
        # P(k) = p^k * (1 - p)
        lvl = 0
        while lvl < self._max_level and self._rng.random() < self._p:
            lvl += 1
        return lvl

    def _find_update(self, value: Any) -> List["SkipList._Node"]:
        # Спуск с запоминанием последнего узла < value на каждом уровне.
        update: List[SkipList._Node] = [self._head] * (self._max_level + 1)
        x = self._head
        for i in range(self._level, -1, -1):
            while x.forward[i] is not None and x.forward[i].value < value:
                x = x.forward[i]
            update[i] = x
        return update

    def search(self, value: Any) -> bool:
        x = self._head
        for i in range(self._level, -1, -1):
            while x.forward[i] is not None and x.forward[i].value < value:
                x = x.forward[i]
        x = x.forward[0]
        return x is not None and x.value == value

    def contains(self, value: Any) -> bool:
        return self.search(value)

    def insert(self, value: Any) -> bool:
        update = self._find_update(value)

        # Ловим на дубликат
        nxt = update[0].forward[0]
        if nxt is not None and nxt.value == value:
            return False

        lvl = self._random_level()

        # если новый уровень выше текущего — «доращиваем» список
        if lvl > self._level:
            for i in range(self._level + 1, lvl + 1):
                update[i] = self._head
            self._level = lvl

        node = SkipList._Node(value, lvl)
        for i in range(lvl + 1):
            node.forward[i] = update[i].forward[i]
            update[i].forward[i] = node

        self._size += 1
        return True

    def delete(self, value: Any) -> bool:
        update = self._find_update(value)

        target = update[0].forward[0]
        if target is None or target.value != value:
            return False

        for i in range(self._level + 1):
            if update[i].forward[i] is not target:
                break
            update[i].forward[i] = target.forward[i]

        # если верхний уровень опустел — сжимаемся
        while self._level > 0 and self._head.forward[self._level] is None:
            self._level -= 1

        self._size -= 1
        return True

    def min(self) -> Any:
        x = self._head.forward[0]
        if x is None:
            raise IndexError("min from empty skip list")
        return x.value

    def max(self) -> Any:
        if self._size == 0:
            raise IndexError("max from empty skip list")
        x = self._head
        for i in range(self._level, -1, -1):
            while x.forward[i] is not None:
                x = x.forward[i]
        return x.value

    def clear(self) -> None:
        self._head = SkipList._Node(None, self._max_level)
        self._level = 0
        self._size = 0

    def __contains__(self, value: Any) -> bool:
        return self.search(value)

    def __len__(self) -> int:
        return self._size

    def __bool__(self) -> bool:
        return self._size > 0

    def __iter__(self) -> Iterator[Any]:
        x = self._head.forward[0]
        while x is not None:
            yield x.value
            x = x.forward[0]

    def __repr__(self) -> str:
        return f"SkipList(size={self._size}, level={self._level}, data={list(self)!r})"

    @property
    def level(self):
        return self._level

    @property
    def head(self):
        return self._head
