"""Các heuristic cho bài toán 8-puzzle."""

from __future__ import annotations

from search_framework.problems.eight_puzzle import (
    DEFAULT_GOAL_BOARD,
    EightPuzzleProblem,
    _validate_board,
)
from search_framework.problems.heuristics.base import Heuristic


class MisplacedTilesHeuristic(Heuristic[tuple[int, ...], EightPuzzleProblem]):
    """Đếm số ô khác vị trí đích, không tính ô trống."""

    def __init__(self, goal_board: tuple[int, ...] = DEFAULT_GOAL_BOARD) -> None:
        """Tạo heuristic với bảng đích mặc định hoặc do người dùng cung cấp."""
        goal_board = tuple(goal_board)
        _validate_board(goal_board, "goal_board")
        self._goal_board = goal_board

    def __call__(
        self,
        state: tuple[int, ...],
        problem: EightPuzzleProblem,
    ) -> float:
        """Trả về số ô đang sai vị trí."""
        _validate_board(state, "state")
        misplaced = sum(
            1
            for index, tile in enumerate(state)
            if tile != 0 and tile != self._goal_board[index]
        )
        return float(misplaced)


class ManhattanPuzzleHeuristic(Heuristic[tuple[int, ...], EightPuzzleProblem]):
    """Tính tổng khoảng cách Manhattan tới bảng đích."""

    def __init__(self, goal_board: tuple[int, ...] = DEFAULT_GOAL_BOARD) -> None:
        """Tạo heuristic với bảng đích mặc định hoặc do người dùng cung cấp."""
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
        """Trả về tổng khoảng cách Manhattan của các ô số."""
        _validate_board(state, "state")
        distance = sum(
            abs(row - self._goal_positions[tile][0])
            + abs(col - self._goal_positions[tile][1])
            for index, tile in enumerate(state)
            if tile != 0
            for row, col in (divmod(index, 3),)
        )
        return float(distance)
