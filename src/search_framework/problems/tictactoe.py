"""Model Tic-Tac-Toe as a two-player adversarial game."""

from __future__ import annotations

from collections.abc import Iterable

from search_framework.problems.base import AdversarialGame

_EMPTY = " "
_X = "X"
_O = "O"
_WIN_LINES = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)


class TicTacToeGame(AdversarialGame[tuple[str, ...], int]):
    """Represent a Tic-Tac-Toe game with X as player 1 and O as player -1."""

    def __init__(self, initial_state: tuple[str, ...]) -> None:
        """Initialize the game with a validated board state.

        Args:
            initial_state: The board, flattened row by row into nine cells.

        Raises:
            ValueError: If the board is malformed or has inconsistent marks.
        """
        self._size = 3
        self._validate_state(initial_state)
        super().__init__(initial_state)

    def _validate_state(self, state: tuple[str, ...]) -> None:
        """Validate the board shape, cell values, and turn counts.

        Args:
            state: The board state to validate.

        Raises:
            ValueError: If the state cannot represent a valid Tic-Tac-Toe board.
        """
        if len(state) != self._size * self._size:
            raise ValueError(
                f"State must contain exactly {self._size * self._size} cells"
            )
        if any(cell not in (_EMPTY, _X, _O) for cell in state):
            raise ValueError("Each cell must be 'X', 'O', or ' '")

        x_count = state.count(_X)
        o_count = state.count(_O)
        if x_count not in {o_count, o_count + 1}:
            raise ValueError("Invalid number of X and O marks")

        x_won = any(
            state[a] == state[b] == state[c] == _X for a, b, c in _WIN_LINES
        )
        o_won = any(
            state[a] == state[b] == state[c] == _O for a, b, c in _WIN_LINES
        )
        if x_won and o_won:
            raise ValueError("Both players cannot win in the same state")
        if x_won and x_count != o_count + 1:
            raise ValueError("An X win requires one more X mark than O marks")
        if o_won and x_count != o_count:
            raise ValueError("An O win requires equal numbers of X and O marks")

    @staticmethod
    def _winner(state: tuple[str, ...]) -> str | None:
        """Return the winning mark, or None if neither player has won.

        Args:
            state: A validated board state.

        Returns:
            The mark of the winner, or None if there is no winner.
        """
        for a, b, c in _WIN_LINES:
            if state[a] != _EMPTY and state[a] == state[b] == state[c]:
                return state[a]
        return None

    def current_player(self, state: tuple[str, ...]) -> int:
        """Determine whose turn it is.

        Args:
            state: The current board state.

        Returns:
            1 when X is next to move, or -1 when O is next to move.

        Raises:
            ValueError: If state is not a valid board.
        """
        self._validate_state(state)
        return 1 if state.count(_X) == state.count(_O) else -1

    def actions(self, state: tuple[str, ...]) -> Iterable[int]:
        """List legal moves as indices of empty cells.

        Args:
            state: The current board state.

        Returns:
            The indices of empty cells, or an empty iterable for a terminal
            state.

        Raises:
            ValueError: If state is not a valid board.
        """
        self._validate_state(state)
        if self.is_terminal(state):
            return ()
        return tuple(index for index, cell in enumerate(state) if cell == _EMPTY)

    def result(self, state: tuple[str, ...], action: int) -> tuple[str, ...]:
        """Apply a legal move and return the resulting board.

        Args:
            state: The current board state.
            action: The index of the empty cell where the current player moves.

        Returns:
            A new board state with the current player's mark placed.

        Raises:
            ValueError: If state is invalid or action is not a legal move.
        """
        self._validate_state(state)
        if type(action) is not int or action not in self.actions(state):
            raise ValueError(f"Invalid action: {action}")

        player_mark = _X if self.current_player(state) == 1 else _O
        new_state = list(state)
        new_state[action] = player_mark
        return tuple(new_state)

    def is_terminal(self, state: tuple[str, ...]) -> bool:
        """Check whether the game has ended.

        Args:
            state: The current board state.

        Returns:
            True if a player has won or the board is full; otherwise, False.

        Raises:
            ValueError: If state is not a valid board.
        """
        self._validate_state(state)
        return self._winner(state) is not None or _EMPTY not in state

    def utility(self, state: tuple[str, ...], player: int) -> float:
        """Evaluate a terminal state from one player's perspective.

        Args:
            state: The terminal board state to evaluate.
            player: The player to evaluate, where 1 represents X and -1
                represents O.

        Returns:
            1.0 for a win, -1.0 for a loss, or 0.0 for a draw.

        Raises:
            ValueError: If state is invalid or non-terminal, or player is not
                1 or -1.
        """
        self._validate_state(state)
        if type(player) is not int or player not in (1, -1):
            raise ValueError("Player must be 1 (X) or -1 (O)")

        winner = self._winner(state)
        if winner is None:
            if _EMPTY not in state:
                return 0.0
            raise ValueError("Utility is defined only for terminal states")

        player_mark = _X if player == 1 else _O
        return 1.0 if winner == player_mark else -1.0
