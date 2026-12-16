from task_5.algorithms.astar import AStar

class PathService:
    """Связывает интерфейс с алгоритмом, не занимается отрисовкой."""

    def __init__(self, algorithm=None):
        self.algorithm = algorithm or AStar()

    def find(self, grid, start, goal):
        return self.algorithm.find_path(grid, start, goal)
