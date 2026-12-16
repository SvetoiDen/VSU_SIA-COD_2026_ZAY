from task_5.algorithms.min_heap import MinHeap


class AStar:
    """A* и поиск K кратчайших простых маршрутов алгоритмом Йена."""

    def __init__(self):
        self.__paths = []

    def find_path(self, grid, start, goal):
        return self._find_path(grid, start, goal)

    def find_k_paths(self, grid, start, goal, k):
        self.__paths = []

        if k <= 0:
            return self.__paths

        if not grid.in_bounds(start) or not grid.in_bounds(goal):
            return self.__paths

        first_path, first_cost = self._find_path(grid, start, goal)

        if first_path is None:
            return self.__paths

        self.__paths.append(first_path)
        candidates = MinHeap()
        candidate_paths = []
        sequence = 0

        while len(self.__paths) < k:
            previous_path = self.__paths[-1]

            for spur_index in range(len(previous_path) - 1):
                root_path = previous_path[:spur_index + 1]
                spur_node = root_path[-1]
                banned_edges = []

                for accepted_path in self.__paths:
                    if len(accepted_path) > spur_index + 1 and self._same_prefix(accepted_path, root_path):
                        banned_edges.append((
                            accepted_path[spur_index],
                            accepted_path[spur_index + 1]
                        ))

                banned_nodes = root_path[:-1]

                spur_path, spur_cost = self._find_path(
                    grid,
                    spur_node,
                    goal,
                    banned_nodes,
                    banned_edges
                )

                if spur_path is None:
                    continue

                total_path = root_path[:-1] + spur_path

                if self._contains_path(self.__paths, total_path) or self._contains_path(candidate_paths, total_path):
                    continue

                root_cost = self._path_cost(
                    grid, root_path
                )

                if root_cost == float("inf"):
                    continue

                total_cost = root_cost + spur_cost
                sequence += 1

                candidates.push((
                    total_cost,
                    sequence,
                    tuple(total_path)
                ))

                candidate_paths.append(total_path)

            if candidates.is_empty():
                break

            next_cost, _, next_path = candidates.pop()

            next_path = list(next_path)
            self.__paths.append(next_path)

            self._remove_path(
                candidate_paths, next_path
            )

        return self.__paths

    def _find_path(
            self,
            grid,
            start,
            goal,
            banned_nodes=None,
            banned_edges=None
    ):
        """
        Внутренний поиск A*.

        banned_nodes — запрещённые вершины.
        banned_edges — запрещённые направленные рёбра.
        """
        if banned_nodes is None:
            banned_nodes = []

        if banned_edges is None:
            banned_edges = []

        if not grid.in_bounds(start) or not grid.in_bounds(goal):
            return None, float("inf")

        if self._contains_position(banned_nodes, start) or self._contains_position(banned_nodes, goal):
            return None, float("inf")

        if start == goal:
            return [start], 0

        rows = grid.rows
        cols = grid.cols

        infinity = float("inf")

        g_score = [
            [infinity for _ in range(cols)]
            for _ in range(rows)
        ]

        parent = [
            [None for _ in range(cols)]
            for _ in range(rows)
        ]

        closed = [
            [False for _ in range(cols)]
            for _ in range(rows)
        ]

        min_step = self._find_min_step_cost(grid)

        def heuristic(position):
            if grid.teleports_enabled and grid.teleports:
                return 0
            return (abs(position[0] - goal[0]) + abs(position[1] - goal[1])) * min_step

        open_heap = MinHeap()
        sequence = 0
        g_score[start[0]][start[1]] = 0

        open_heap.push((
            heuristic(start),
            0,
            sequence,
            start
        ))

        while not open_heap.is_empty():
            _, current_cost, _, current = open_heap.pop()
            row, col = current

            if current_cost != g_score[row][col]:
                continue

            if closed[row][col]:
                continue

            if current == goal:
                return self._reconstruct_path(parent, start, goal), current_cost

            closed[row][col] = True

            for neighbor, edge_cost in grid.neighbors(current):
                nr, nc = neighbor

                if closed[nr][nc]:
                    continue

                if self._contains_position(banned_nodes, neighbor):
                    continue

                if self._contains_edge(banned_edges, current, neighbor):
                    continue

                new_cost = current_cost + edge_cost

                if new_cost < g_score[nr][nc]:
                    g_score[nr][nc] = new_cost

                    parent[nr][nc] = current

                    sequence += 1
                    priority = new_cost + heuristic(neighbor)

                    open_heap.push((
                        priority,
                        new_cost,
                        sequence,
                        neighbor
                    ))

        return None, infinity

    @staticmethod
    def _find_min_step_cost(grid):
        min_cost = float("inf")

        for row in grid.cells:
            for cell in row:
                if cell.weight < min_cost:
                    min_cost = cell.weight

        return min_cost

    @staticmethod
    def _reconstruct_path(parent, start, goal):
        path = []
        current = goal

        while current is not None:
            path.append(current)
            if current == start:
                break

            row, col = current
            current = parent[row][col]

        if not path or path[-1] != start:
            return None

        path.reverse()
        return path

    @staticmethod
    def _same_prefix(path, prefix):
        if len(path) < len(prefix):
            return False

        for i in range(len(prefix)):
            if path[i] != prefix[i]:
                return False

        return True

    @staticmethod
    def _contains_path(paths, target):
        for path in paths:

            if len(path) == len(target) and AStar._same_prefix(path, target):
                return True

        return False

    @staticmethod
    def _contains_position(positions, target):
        for position in positions:
            if position == target:
                return True

        return False

    @staticmethod
    def _contains_edge(edges, source, destination):
        for edge_source, edge_destination in edges:
            if edge_source == source and edge_destination == destination:
                return True

        return False

    @staticmethod
    def _remove_path(paths, target):
        for i in range(len(paths)):
            if len(paths[i]) == len(target) and AStar._same_prefix(paths[i], target):
                paths.pop(i)
                return

    @staticmethod
    def _path_cost(grid, path):
        total = 0

        for i in range(len(path) - 1):
            edge_cost = float("inf")

            for neighbor, cost in grid.neighbors(path[i]):
                if neighbor == path[i + 1] and cost < edge_cost:
                    edge_cost = cost

            if edge_cost == float("inf"):
                return edge_cost
            total += edge_cost
        return total
