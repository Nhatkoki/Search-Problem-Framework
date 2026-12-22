"""Bài toán 8-puzzle với trạng thái dạng tuple một chiều."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from search_framework.problems.base import SearchProblem

DEFAULT_GOAL_BOARD: tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7, 8, 0)
_BOARD_VALUES = set(range(9))
_MOVES: tuple[tuple[str, int, int], ...] = (
    ("UP", -1, 0),
    ("DOWN", 1, 0),
    ("LEFT", 0, -1),
    ("RIGHT", 0, 1),
)


def _validate_board(board: tuple[int, ...], name: str) -> None:
    """Kiểm tra bảng là hoán vị hợp lệ của các số từ 0 đến 8."""
    if len(board) != 9:
        raise ValueError(f"{name} phải có đúng 9 ô")
    if any(type(tile) is not int for tile in board):
        raise ValueError(f"{name} chỉ được chứa số nguyên")
    if set(board) != _BOARD_VALUES:
        raise ValueError(f"{name} phải là hoán vị của các số từ 0 đến 8")


def _is_solvable(
    board: tuple[int, ...],
    goal_board: tuple[int, ...],
) -> bool:
    """Kiểm tra tính khả giải tương đối với bảng đích."""
    goal_positions = {tile: index for index, tile in enumerate(goal_board)}
    goal_order = [goal_positions[tile] for tile in board if tile != 0]
    inversions = sum(
        1
        for index, tile in enumerate(goal_order)
        for other in goal_order[index + 1 :]
        if tile > other
    )
    return inversions % 2 == 0


class EightPuzzleProblem(SearchProblem[tuple[int, ...], str]):
    """Mô hình bài toán 8-puzzle trên bảng 3x3."""

    def __init__(
        self,
        initial_state: tuple[int, ...],
        goal_board: tuple[int, ...] = DEFAULT_GOAL_BOARD,
    ) -> None:
        """Tạo bài toán và kiểm tra trạng thái đầu cùng trạng thái đích."""
        initial_state = tuple(initial_state)
        goal_board = tuple(goal_board)
        _validate_board(initial_state, "initial_state")
        _validate_board(goal_board, "goal_board")
        if not _is_solvable(initial_state, goal_board):
            raise ValueError("initial_state không thể giải tới goal_board")

        super().__init__(initial_state)
        self._goal_board = goal_board

    @property
    def goal_board(self) -> tuple[int, ...]:
        """Trả về trạng thái đích bất biến."""
        return self._goal_board

    @classmethod
    def from_file(cls, path: Path | str) -> EightPuzzleProblem:
        """Đọc và xác thực bảng 3x3 từ tệp văn bản."""
        lines = Path(path).read_text(encoding="utf-8").splitlines()
        if len(lines) != 3:
            raise ValueError("Tệp 8-puzzle phải có đúng 3 dòng")

        rows = [line.split() for line in lines]
        if any(len(row) != 3 for row in rows):
            raise ValueError("Mỗi dòng của tệp 8-puzzle phải có đúng 3 số")
        try:
            initial_state = tuple(int(value) for row in rows for value in row)
        except ValueError as error:
            raise ValueError("Tệp 8-puzzle chỉ được chứa số nguyên") from error

        return cls(initial_state)

    def actions(self, state: tuple[int, ...]) -> Iterable[str]:
        """Trả về các di chuyển hợp lệ theo thứ tự cố định."""
        _validate_board(state, "state")
        blank_row, blank_col = divmod(state.index(0), 3)
        valid_actions: list[str] = []
        for action, row_delta, col_delta in _MOVES:
            next_row = blank_row + row_delta
            next_col = blank_col + col_delta
            if 0 <= next_row < 3 and 0 <= next_col < 3:
                valid_actions.append(action)
        return tuple(valid_actions)

    def result(self, state: tuple[int, ...], action: str) -> tuple[int, ...]:
        """Áp dụng một di chuyển hợp lệ lên ô trống."""
        _validate_board(state, "state")
        blank_row, blank_col = divmod(state.index(0), 3)
        for candidate, row_delta, col_delta in _MOVES:
            if action == candidate:
                next_row = blank_row + row_delta
                next_col = blank_col + col_delta
                break
        else:
            raise ValueError(f"Action không hợp lệ: {action}")

        if not (0 <= next_row < 3 and 0 <= next_col < 3):
            raise ValueError(f"Action {action} làm ô trống vượt khỏi bảng")

        next_index = next_row * 3 + next_col
        next_state = list(state)
        blank_index = blank_row * 3 + blank_col
        next_state[blank_index], next_state[next_index] = (
            next_state[next_index],
            next_state[blank_index],
        )
        return tuple(next_state)

    def is_goal(self, state: tuple[int, ...]) -> bool:
        """Cho biết trạng thái có bằng bảng đích hay không."""
        _validate_board(state, "state")
        return state == self._goal_board
