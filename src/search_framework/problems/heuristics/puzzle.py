"""Heuristics for the 8-puzzle problem."""

from __future__ import annotations

from search_framework.problems.eight_puzzle import (
    EightPuzzleProblem,
    _validate_board,
)
from search_framework.problems.heuristics.base import Heuristic


class MisplacedTilesHeuristic(Heuristic[tuple[int, ...], EightPuzzleProblem]):
    """Count tiles that are not in their goal positions, excluding the blank."""

    def __call__(
        self,
        state: tuple[int, ...],
        problem: EightPuzzleProblem,
    ) -> float:
        """Return the number of misplaced numbered tiles.

        Args:
            state: Board state to evaluate.
            problem: Puzzle associated with the state.

        Returns:
            Number of misplaced tiles as a float.

        Raises:
            ValueError: If state is not a valid 3-by-3 board.
        """
        _validate_board(state, "state")
        goal_board = problem.goal_board
        misplaced = sum(
            1
            for index, tile in enumerate(state)
            if tile != 0 and tile != goal_board[index]
        )
        return float(misplaced)


class ManhattanPuzzleHeuristic(Heuristic[tuple[int, ...], EightPuzzleProblem]):
    """Sum the Manhattan distances of the tiles to their goal positions."""

    def __call__(
        self,
        state: tuple[int, ...],
        problem: EightPuzzleProblem,
    ) -> float:
        """Return the total Manhattan distance of all numbered tiles.

        Args:
            state: Board state to evaluate.
            problem: Puzzle associated with the state.

        Returns:
            Sum of tile distances as a float, excluding the blank tile.

        Raises:
            ValueError: If state is not a valid 3-by-3 board.
        """
        _validate_board(state, "state")
        goal_positions = {
            tile: divmod(index, 3)
            for index, tile in enumerate(problem.goal_board)
        }
        distance = sum(
            abs(row - goal_positions[tile][0])
            + abs(col - goal_positions[tile][1])
            for index, tile in enumerate(state)
            if tile != 0
            for row, col in (divmod(index, 3),)
        )
        return float(distance)
