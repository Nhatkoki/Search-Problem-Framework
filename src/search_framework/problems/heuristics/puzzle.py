"""Heuristics for the 8-puzzle problem."""

from __future__ import annotations

from search_framework.problems.eight_puzzle import (
    DEFAULT_GOAL_BOARD,
    EightPuzzleProblem,
    _validate_board,
)
from search_framework.problems.heuristics.base import Heuristic


class MisplacedTilesHeuristic(Heuristic[tuple[int, ...], EightPuzzleProblem]):
    """Count tiles that are not in their goal positions, excluding the blank."""

    def __init__(self, goal_board: tuple[int, ...] = DEFAULT_GOAL_BOARD) -> None:
        """Initialize the heuristic with a validated goal board.

        Args:
            goal_board: Target board; defaults to the standard solved board.

        Raises:
            ValueError: If goal_board is not a valid 3-by-3 board.
        """
        goal_board = tuple(goal_board)
        _validate_board(goal_board, "goal_board")
        self._goal_board = goal_board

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
        misplaced = sum(
            1
            for index, tile in enumerate(state)
            if tile != 0 and tile != self._goal_board[index]
        )
        return float(misplaced)


class ManhattanPuzzleHeuristic(Heuristic[tuple[int, ...], EightPuzzleProblem]):
    """Sum the Manhattan distances of the tiles to their goal positions."""

    def __init__(self, goal_board: tuple[int, ...] = DEFAULT_GOAL_BOARD) -> None:
        """Initialize the heuristic with a validated goal board.

        Args:
            goal_board: Target board; defaults to the standard solved board.

        Raises:
            ValueError: If goal_board is not a valid 3-by-3 board.
        """
        goal_board = tuple(goal_board)
        _validate_board(goal_board, "goal_board")
        self._goal_positions = {
            tile: divmod(index, 3) for index, tile in enumerate(goal_board)
        }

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
        distance = sum(
            abs(row - self._goal_positions[tile][0])
            + abs(col - self._goal_positions[tile][1])
            for index, tile in enumerate(state)
            if tile != 0
            for row, col in (divmod(index, 3),)
        )
        return float(distance)
