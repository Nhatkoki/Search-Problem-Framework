"""Model the 8-puzzle problem using a one-dimensional tuple state."""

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
    """Validate that a board is a permutation of the integers from 0 to 8.

    Args:
        board: Board state to validate.
        name: Name of the value, used in validation error messages.

    Raises:
        ValueError: If the board is not a valid 3-by-3 permutation.
    """
    if len(board) != 9:
        raise ValueError(f"{name} must contain exactly 9 tiles")
    if any(type(tile) is not int for tile in board):
        raise ValueError(f"{name} must contain only integers")
    if set(board) != _BOARD_VALUES:
        raise ValueError(f"{name} must be a permutation of the integers 0 through 8")


def _is_solvable(
    board: tuple[int, ...],
    goal_board: tuple[int, ...],
) -> bool:
    """Check whether a board is solvable relative to a goal board.

    Args:
        board: Initial board state.
        goal_board: Target board state.

    Returns:
        True if the initial state can reach the goal state.
    """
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
    """Represent an 8-puzzle problem on a 3-by-3 board."""

    def __init__(
        self,
        initial_state: tuple[int, ...],
        goal_board: tuple[int, ...] = DEFAULT_GOAL_BOARD,
    ) -> None:
        """Initialize the puzzle and validate its initial and goal states.

        Args:
            initial_state: Initial board as a flattened tuple of tile values.
            goal_board: Target board; defaults to the standard solved board.

        Raises:
            ValueError: If either board is invalid or the initial state is
                unsolvable relative to the goal.
        """
        initial_state = tuple(initial_state)
        goal_board = tuple(goal_board)
        _validate_board(initial_state, "initial_state")
        _validate_board(goal_board, "goal_board")
        if not _is_solvable(initial_state, goal_board):
            raise ValueError("initial_state cannot be solved to goal_board")

        super().__init__(initial_state)
        self._goal_board = goal_board

    @property
    def goal_board(self) -> tuple[int, ...]:
        """Return the immutable goal board.

        Returns:
            The target board as a flattened tuple.
        """
        return self._goal_board

    @classmethod
    def from_file(cls, path: Path | str) -> EightPuzzleProblem:
        """Read and validate a 3-by-3 board from a text file.

        Args:
            path: Path to the text file containing three rows of tile values.

        Returns:
            A puzzle initialized with the board from the file.

        Raises:
            ValueError: If the file has an invalid shape, contains non-integer
                values, or describes an invalid or unsolvable board.
        """
        lines = Path(path).read_text(encoding="utf-8").splitlines()
        if len(lines) != 3:
            raise ValueError("The 8-puzzle file must contain exactly 3 lines")

        rows = [line.split() for line in lines]
        if any(len(row) != 3 for row in rows):
            raise ValueError("Each line in the 8-puzzle file must contain 3 values")
        try:
            initial_state = tuple(int(value) for row in rows for value in row)
        except ValueError as error:
            raise ValueError("The 8-puzzle file must contain only integers") from error

        return cls(initial_state)

    def actions(self, state: tuple[int, ...]) -> Iterable[str]:
        """Return the legal moves for the blank tile in a deterministic order.

        Args:
            state: Board state from which to generate moves.

        Returns:
            Legal move names in the fixed order UP, DOWN, LEFT, RIGHT.

        Raises:
            ValueError: If state is not a valid board.
        """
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
        """Apply a legal move to the blank tile and return the new board.

        Args:
            state: Current board state.
            action: Direction in which to move the blank tile.

        Returns:
            The resulting board as a flattened tuple.

        Raises:
            ValueError: If state is invalid, action is unknown, or the move
                would take the blank tile outside the board.
        """
        _validate_board(state, "state")
        blank_row, blank_col = divmod(state.index(0), 3)
        for candidate, row_delta, col_delta in _MOVES:
            if action == candidate:
                next_row = blank_row + row_delta
                next_col = blank_col + col_delta
                break
        else:
            raise ValueError(f"Invalid action: {action}")

        if not (0 <= next_row < 3 and 0 <= next_col < 3):
            raise ValueError(f"Action {action} moves the blank tile outside the board")

        next_index = next_row * 3 + next_col
        next_state = list(state)
        blank_index = blank_row * 3 + blank_col
        next_state[blank_index], next_state[next_index] = (
            next_state[next_index],
            next_state[blank_index],
        )
        return tuple(next_state)

    def is_goal(self, state: tuple[int, ...]) -> bool:
        """Check whether a state matches the configured goal board.

        Args:
            state: Board state to compare with the goal.

        Returns:
            True if state matches the goal board.

        Raises:
            ValueError: If state is not a valid board.
        """
        _validate_board(state, "state")
        return state == self._goal_board
