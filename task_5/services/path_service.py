from task_5.algorithms.astar import AStar


class PathService:
    """Связывает интерфейс с алгоритмом, не занимается отрисовкой."""

    def __init__(self, algorithm=None):
        self.algorithm = algorithm or AStar()

    def find(self, grid, start, goal):
        return self.algorithm.find_path(grid, start, goal)

    def find_k(self, grid, start, goal, k):
        return self.algorithm.find_k_paths(grid, start, goal, k)
