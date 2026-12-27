"""Tests for the 8-puzzle problem and its heuristics."""

from pathlib import Path

import pytest

from search_framework.problems.eight_puzzle import EightPuzzleProblem
from search_framework.problems.heuristics.puzzle import (
    ManhattanPuzzleHeuristic,
    MisplacedTilesHeuristic,
)


def test_from_file_loads_valid_board(tmp_path: Path) -> None:
    """Load a valid 3-by-3 board as a tuple state.

    Args:
        tmp_path: Temporary directory supplied by pytest.
    """
    puzzle_file = tmp_path / "eight_puzzle.txt"
    puzzle_file.write_text("0 2 3\n1 4 6\n7 5 8\n", encoding="utf-8")

    problem = EightPuzzleProblem.from_file(puzzle_file)

    assert problem.initial_state == (0, 2, 3, 1, 4, 6, 7, 5, 8)


@pytest.mark.parametrize(
    "content",
    [
        "1 2 3\n4 5 6\n7 8\n",
        "1 2 3\n4 5 6\n7 8 9\n",
        "1 2 3\n4 5 6\n7 7 0\n",
        "1 2 3\n4 5 6\n8 7 0\n",
        "1 2 x\n4 5 6\n7 8 0\n",
    ],
)
def test_from_file_rejects_invalid_or_unsolvable_board(
    tmp_path: Path, content: str
) -> None:
    """Reject malformed input and boards that cannot be solved.

    Args:
        tmp_path: Temporary directory supplied by pytest.
        content: Invalid board text to write and load.
    """
    puzzle_file = tmp_path / "invalid_puzzle.txt"
    puzzle_file.write_text(content, encoding="utf-8")

    with pytest.raises(ValueError):
        EightPuzzleProblem.from_file(puzzle_file)


def test_actions_and_result_move_the_blank_in_bounds() -> None:
    """Generate legal moves and apply them to the blank tile."""
    problem = EightPuzzleProblem((0, 2, 3, 1, 4, 6, 7, 5, 8))
    state = problem.initial_state

    assert tuple(problem.actions(state)) == ("DOWN", "RIGHT")
    assert problem.result(state, "DOWN") == (1, 2, 3, 0, 4, 6, 7, 5, 8)
    assert problem.result(state, "RIGHT") == (2, 0, 3, 1, 4, 6, 7, 5, 8)


@pytest.mark.parametrize("action", ["UP", "LEFT", "INVALID"])
def test_result_rejects_invalid_blank_moves(action: str) -> None:
    """Reject moves outside the board and unknown action names.

    Args:
        action: Move to attempt from the top-left corner.
    """
    problem = EightPuzzleProblem((0, 2, 3, 1, 4, 6, 7, 5, 8))

    with pytest.raises(ValueError):
        problem.result(problem.initial_state, action)


def test_is_goal_checks_the_configured_goal_board() -> None:
    """Recognize the default goal state."""
    problem = EightPuzzleProblem((0, 2, 3, 1, 4, 6, 7, 5, 8))

    assert problem.is_goal((1, 2, 3, 4, 5, 6, 7, 8, 0))
    assert not problem.is_goal(problem.initial_state)


def test_puzzle_heuristics_return_expected_distances() -> None:
    """Calculate misplaced-tile and Manhattan distances correctly."""
    problem = EightPuzzleProblem((0, 2, 3, 1, 4, 6, 7, 5, 8))

    assert MisplacedTilesHeuristic()(problem.initial_state, problem) == 4.0
    assert ManhattanPuzzleHeuristic()(problem.initial_state, problem) == 4.0
    assert MisplacedTilesHeuristic()(problem.goal_board, problem) == 0.0
    assert ManhattanPuzzleHeuristic()(problem.goal_board, problem) == 0.0


def test_puzzle_heuristics_use_the_problem_goal_board() -> None:
    """Evaluate distances relative to a non-default puzzle goal."""
    goal_board = (1, 2, 3, 4, 5, 6, 8, 7, 0)
    problem = EightPuzzleProblem(
        (1, 2, 3, 4, 5, 0, 8, 7, 6),
        goal_board=goal_board,
    )

    assert MisplacedTilesHeuristic()(goal_board, problem) == 0.0
    assert ManhattanPuzzleHeuristic()(goal_board, problem) == 0.0
    assert MisplacedTilesHeuristic()(problem.initial_state, problem) == 1.0
    assert ManhattanPuzzleHeuristic()(problem.initial_state, problem) == 1.0
