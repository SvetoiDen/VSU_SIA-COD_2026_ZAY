class MinHeap:
    """Самописная бинарная минимальная куча на обычном списке."""

    def __init__(self):
        self._items = []

    def is_empty(self):
        return len(self._items) == 0

    def size(self):
        return len(self._items)

    def push(self, item):
        self._items.append(item)
        self._sift_up(len(self._items) - 1)

    def pop(self):
        if self.is_empty():
            raise IndexError("Нельзя извлечь элемент из пустой кучи")

        minimum = self._items[0]
        last = self._items.pop()

        if self._items:
            self._items[0] = last
            self._sift_down(0)

        return minimum

    def _sift_up(self, index):
        while index > 0:
            parent = (index - 1) // 2
            if self._items[parent] <= self._items[index]:
                break
            self._items[parent], self._items[index] = (
                self._items[index], self._items[parent]
            )
            index = parent

    def _sift_down(self, index):
        size = len(self._items)
        while True:
            left = 2 * index + 1
            right = 2 * index + 2
            smallest = index

            if left < size and self._items[left] < self._items[smallest]:
                smallest = left
            if right < size and self._items[right] < self._items[smallest]:
                smallest = right
            if smallest == index:
                break

            self._items[index], self._items[smallest] = (
                self._items[smallest], self._items[index]
            )
            index = smallest
