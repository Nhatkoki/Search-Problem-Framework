from __future__ import annotations

from collections.abc import Iterable, Sequence
from pathlib import Path

from search_framework.core import GridPosition
from search_framework.problems.base import SearchProblem

_VALID_CELLS = frozenset({"#", ".", "S", "G"})
_DIRECTIONS: dict[str, GridPosition] = {
    "UP": GridPosition(-1, 0),
    "DOWN": GridPosition(1, 0),
    "LEFT": GridPosition(0, -1),
    "RIGHT": GridPosition(0, 1),
}


class MazeProblem(SearchProblem[GridPosition, str]):
    def __init__(
        self,
        grid: Sequence[Sequence[str]],
        start: GridPosition,
        goal: GridPosition,
    ) -> None:
        copied = tuple(tuple(row) for row in grid)
        if not copied or not copied[0]:
            raise ValueError("Grid maze cannot be empty")

        rows, cols = len(copied), len(copied[0])
        if any(len(r) != cols for r in copied):
            raise ValueError("All rows in grid need to have same cols")
        if any(cell not in _VALID_CELLS for r in copied for cell in r):
            raise ValueError("Maze contain invalid char")

        for name, pos in (("start", start), ("goal", goal)):
            if not (0 <= pos.row < rows and 0 <= pos.col < cols):
                raise ValueError(f"Pos {name}: out_bound grid")
            if copied[pos.row][pos.col] == "#":
                raise ValueError(f"Pos {name}: cannot be in '#'")

        super().__init__(start)
        self._grid: tuple[tuple[str, ...], ...] = copied
        self._goal = goal

    @property
    def goal(self) -> GridPosition:
        return self._goal

    @property
    def grid(self) -> tuple[tuple[str, ...], ...]:
        return self._grid

    def _in_bounds(self, pos: GridPosition) -> bool:
        return 0 <= pos.row < len(self._grid) and 0 <= pos.col < len(self._grid[0])

    @classmethod
    def from_file(cls, filepath: Path) -> MazeProblem:
        with filepath.open(encoding="utf-8") as f:
            rows = [tuple(stripped) for line in f if (stripped := line.strip())]
        if not rows:
            raise ValueError("Maze File is empty")

        found: dict[str, list[GridPosition]] = {"S": [], "G": []}
        for r, row_cells in enumerate(rows):
            for c, cell in enumerate(row_cells):
                if cell in found:
                    found[cell].append(GridPosition(r, c))

        if len(found["S"]) != 1 or len(found["G"]) != 1:
            raise ValueError("Maze have 1 'S' and 1 'G'")
        return cls(rows, found["S"][0], found["G"][0])

    def actions(self, state: GridPosition) -> Iterable[str]:
        valid: list[str] = []
        for action, dir in _DIRECTIONS.items():
            nxt = state + dir
            if self._in_bounds(nxt) and self._grid[nxt.row][nxt.col] != "#":
                valid.append(action)
        return tuple(valid)

    def result(self, state: GridPosition, action: str) -> GridPosition:
        if action not in _DIRECTIONS:
            raise ValueError(f"Invalid action: {action}")
        nxt = state + _DIRECTIONS[action]
        if not self._in_bounds(nxt) or self._grid[nxt.row][nxt.col] == "#":
            raise ValueError(f"Cannot take action '{action}' from {state}")
        return nxt

    def is_goal(self, state: GridPosition) -> bool:
        return state == self._goal

    def __repr__(self) -> str:
        return (
            f"MazeProblem(rows={len(self._grid)}, cols={len(self._grid[0])}, "
            f"start={self.initial_state}, goal={self._goal})"
        )