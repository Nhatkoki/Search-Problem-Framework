import pytest

from search_framework.problems.tictactoe import TicTacToeGame

EMPTY_STATE = (" ",) * 9


@pytest.mark.parametrize(
    "state",
    [
        (" ",) * 8,
        ("?",) + (" ",) * 8,
        ("X", "X", " ", " ", " ", " ", " ", " ", " "),
        ("X", "X", "X", "O", "O", "O", " ", " ", " "),
    ],
)
def test_constructor_rejects_invalid_states(state: tuple[str, ...]) -> None:
    with pytest.raises(ValueError):
        TicTacToeGame(state)


def test_initial_player_and_actions() -> None:
    game = TicTacToeGame(EMPTY_STATE)

    assert game.current_player(EMPTY_STATE) == 1
    assert tuple(game.actions(EMPTY_STATE)) == tuple(range(9))


def test_result_places_the_current_players_mark_without_mutating_state() -> None:
    game = TicTacToeGame(EMPTY_STATE)

    after_x = game.result(EMPTY_STATE, 4)

    assert after_x == (" ", " ", " ", " ", "X", " ", " ", " ", " ")
    assert EMPTY_STATE == (" ",) * 9
    assert game.current_player(after_x) == -1
    assert game.result(after_x, 0)[0] == "O"


@pytest.mark.parametrize("action", [-1, 9, 1.5, True])
def test_result_rejects_invalid_actions(action: int) -> None:
    game = TicTacToeGame(EMPTY_STATE)

    with pytest.raises(ValueError):
        game.result(EMPTY_STATE, action)


def test_result_rejects_occupied_cells_and_moves_after_game_over() -> None:
    game = TicTacToeGame(EMPTY_STATE)
    after_x = game.result(EMPTY_STATE, 0)

    with pytest.raises(ValueError):
        game.result(after_x, 0)

    won_state = ("X", "X", "X", "O", "O", " ", " ", " ", " ")
    with pytest.raises(ValueError):
        game.result(won_state, 5)


def test_win_is_terminal_and_utility_depends_on_player() -> None:
    game = TicTacToeGame(EMPTY_STATE)
    won_state = ("X", "X", "X", "O", "O", " ", " ", " ", " ")

    assert game.is_terminal(won_state)
    assert tuple(game.actions(won_state)) == ()
    assert game.utility(won_state, 1) == 1.0
    assert game.utility(won_state, -1) == -1.0


def test_full_draw_is_terminal_with_zero_utility() -> None:
    game = TicTacToeGame(EMPTY_STATE)
    draw_state = ("X", "O", "X", "X", "O", "O", "O", "X", "X")

    assert game.is_terminal(draw_state)
    assert game.utility(draw_state, 1) == 0.0
    assert game.utility(draw_state, -1) == 0.0


def test_utility_rejects_nonterminal_states_and_invalid_players() -> None:
    game = TicTacToeGame(EMPTY_STATE)

    with pytest.raises(ValueError):
        game.utility(EMPTY_STATE, 1)
    with pytest.raises(ValueError):
        game.utility(EMPTY_STATE, 0)


def test_methods_reject_malformed_states() -> None:
    game = TicTacToeGame(EMPTY_STATE)

    with pytest.raises(ValueError):
        game.actions(("X",) * 8)
