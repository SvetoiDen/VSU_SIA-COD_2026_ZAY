import random
from collections import deque
from task_5.config import CELL_COSTS, EXTRA_TELEPORT_PAIRS, TELEPORT_COST
from task_5.models.cell import Cell
from task_5.models.teleport import Teleport
from task_5.models.grid import Grid

class IslandGenerator:
    """Создаёт ландшафт, находит острова BFS и соединяет их телепортами."""

    def __init__(self, tree_probability=0.28, extra_pairs=EXTRA_TELEPORT_PAIRS):
        self.tree_probability = tree_probability
        self.extra_pairs = extra_pairs

    def generate(self, rows, cols, seed=None):
        rng = random.Random(seed)
        terrain = [["water" for _ in range(cols)] for _ in range(rows)]

        # Несколько эллиптических пятен суши.
        island_count = max(3, min(9, (rows * cols) // 500))
        for _ in range(island_count):
            center_r = rng.randrange(rows)
            center_c = rng.randrange(cols)
            radius_r = rng.randint(max(2, rows // 12), max(3, rows // 6))
            radius_c = rng.randint(max(2, cols // 12), max(3, cols // 6))
            for r in range(max(0, center_r-radius_r), min(rows, center_r+radius_r+1)):
                for c in range(max(0, center_c-radius_c), min(cols, center_c+radius_c+1)):
                    value = ((r-center_r)/radius_r)**2 + ((c-center_c)/radius_c)**2
                    if value <= 1 and rng.random() > 0.10:
                        terrain[r][c] = "tree" if rng.random() < self.tree_probability else "sand"

        grid = Grid(rows, cols)
        cells = [
            [Cell(r, c, terrain[r][c], CELL_COSTS[terrain[r][c]]) for c in range(cols)]
            for r in range(rows)
        ]
        grid.set_cells(cells)

        components = self._land_components(terrain, rows, cols)
        # Для телепортов выбираем случайные клетки каждой компоненты.
        anchors = [rng.choice(component) for component in components if component]
        teleports = []
        if len(anchors) >= 2:
            for i in range(len(anchors)-1):
                teleports.append(Teleport(anchors[i], anchors[i+1], TELEPORT_COST))

            possible = [(i, j) for i in range(len(anchors)) for j in range(i+2, len(anchors))]
            rng.shuffle(possible)
            used = set()
            for i, j in possible:
                if len(used) >= self.extra_pairs:
                    break
                pair = (i, j)
                if pair not in used:
                    teleports.append(Teleport(anchors[i], anchors[j], TELEPORT_COST))
                    used.add(pair)

        # Телепорт визуально заменяет тип клетки, но сохраняет исходную стоимость ландшафта
        # отдельно: цена телепорта хранится в объекте Teleport.
        grid.set_teleports(teleports)
        return grid

    def _land_components(self, terrain, rows, cols):
        visited = [[False] * cols for _ in range(rows)]
        components = []
        for r in range(rows):
            for c in range(cols):
                if terrain[r][c] == "water" or visited[r][c]:
                    continue
                queue = deque([(r, c)])
                visited[r][c] = True
                component = []
                while queue:
                    cr, cc = queue.popleft()
                    component.append((cr, cc))
                    for nr, nc in ((cr-1,cc),(cr+1,cc),(cr,cc-1),(cr,cc+1)):
                        if (0 <= nr < rows and 0 <= nc < cols
                                and not visited[nr][nc]
                                and terrain[nr][nc] != "water"):
                            visited[nr][nc] = True
                            queue.append((nr, nc))
                components.append(component)
        return components
