import heapq
from itertools import count


class AStar:
    """A* для взвешенной сетки с дополнительными рёбрами-телепортами.

    При включённых телепортах используется h=0: это допустимая эвристика,
    гарантирующая оптимальность даже для телепортов на произвольном расстоянии.
    Без телепортов применяется манхэттенская эвристика, умноженная на
    минимальную цену обычного шага.
    """

    def find_path(self, grid, start, goal):
        if not grid.in_bounds(start) or not grid.in_bounds(goal):
            return None, float("inf")
        if start == goal:
            return [start], 0

        min_step = min(cell.weight for row in grid.cells for cell in row)

        def heuristic(pos):
            if grid.teleports_enabled and grid.teleports:
                return 0
            return (abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])) * min_step

        sequence = count()
        open_heap = [(heuristic(start), 0, next(sequence), start)]
        came_from = {}
        g_score = {start: 0}
        closed = set()

        while open_heap:
            _, current_cost, _, current = heapq.heappop(open_heap)
            if current in closed:
                continue
            if current == goal:
                return self._reconstruct(came_from, current), current_cost
            closed.add(current)

            for neighbor, edge_cost in grid.neighbors(current):
                tentative = current_cost + edge_cost
                if tentative < g_score.get(neighbor, float("inf")):
                    g_score[neighbor] = tentative
                    came_from[neighbor] = current
                    heapq.heappush(
                        open_heap,
                        (tentative + heuristic(neighbor), tentative,
                         next(sequence), neighbor)
                    )
        return None, float("inf")

    @staticmethod
    def _reconstruct(came_from, current):
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path
