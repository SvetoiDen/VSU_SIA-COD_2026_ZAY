from task_5.algorithms.min_heap import MinHeap


class AStar:
    def find_path(self, grid, start, goal):
        if not grid.in_bounds(start) or not grid.in_bounds(goal):
            return None, float("inf")
        if start == goal:
            return [start], 0

        rows, cols = grid.rows, grid.cols
        infinity = float("inf")

        # прямое индексирование по координатам клетки.
        g_score = [[infinity for _ in range(cols)] for _ in range(rows)]
        parent = [[None for _ in range(cols)] for _ in range(rows)]
        closed = [[False for _ in range(cols)] for _ in range(rows)]

        min_step = self._find_min_step_cost(grid)

        def heuristic(position):
            # Произвольный телепорт может резко сократить расстояние.
            # h=0 — допустимая эвристика, гарантирующая оптимальность.
            if grid.teleports_enabled and grid.teleports:
                return 0
            return (
                abs(position[0] - goal[0]) +
                abs(position[1] - goal[1])
            ) * min_step

        open_heap = MinHeap()
        sequence = 0
        g_score[start[0]][start[1]] = 0
        open_heap.push((heuristic(start), 0, sequence, start))

        while not open_heap.is_empty():
            _, current_cost, _, current = open_heap.pop()
            row, col = current

            # Пропускаем устаревшие элементы, оставшиеся в куче.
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

                new_cost = current_cost + edge_cost
                if new_cost < g_score[nr][nc]:
                    g_score[nr][nc] = new_cost
                    parent[nr][nc] = current
                    sequence += 1
                    priority = new_cost + heuristic(neighbor)
                    open_heap.push((priority, new_cost, sequence, neighbor))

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
