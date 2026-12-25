from __future__ import annotations

import math

from search_framework.core import GridPosition
from search_framework.problems.maze import MazeProblem


class ManhattanGridHeuristic:
    def __call__(self, state: GridPosition, problem: MazeProblem) -> float:
        return float(
            abs(state.row - problem.goal.row) + abs(state.col - problem.goal.col)
        )


class EuclideanGridHeuristic:
    def __call__(self, state: GridPosition, problem: MazeProblem) -> float:
        return math.hypot(
            state.row - problem.goal.row,
            state.col - problem.goal.col,
        )