"""Настройки стоимости клеток и отображения."""
CELL_COSTS = {
    "sand": 3,
    "water": 60,
    "teleport": 20,
    "tree": 10,
}

TELEPORT_COST = CELL_COSTS["teleport"]
CELL_SIZE_CM = 0.5
DEFAULT_ROWS = 32
DEFAULT_COLS = 50
EXTRA_TELEPORT_PAIRS = 2

COLORS = {
    "sand": "#e8d18b",
    "water": "#4b9bd3",
    "tree": "#32834a",
    "teleport": "#a65bd4",
    "path": "#ffdf45",
    "start": "#20c997",
    "goal": "#ef476f",
    "grid": "#24445a",
}
