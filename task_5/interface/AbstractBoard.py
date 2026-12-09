from abc import abstractmethod, ABC


class AbstractBoard(ABC):
    @abstractmethod
    def draw(self) -> None:
        pass

    @abstractmethod
    @property
    def width(self) -> int:
        pass

    @abstractmethod
    @property
    def height(self) -> int:
        pass
