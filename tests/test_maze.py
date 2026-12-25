from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import pytest

from search_framework.core import GridPosition
from search_framework.problems.heuristics import (
    EuclideanGridHeuristic,
    ManhattanGridHeuristic,
)
from search_framework.problems.maze import MazeProblem


def test_maze_defensive_copy() -> None:
    raw = [["S", "."], [".", "G"]]
    maze = MazeProblem(raw, GridPosition(0, 0), GridPosition(1, 1))

    raw[0][1] = "#"

    assert maze.grid[0][1] == "."
    assert maze.grid == (("S", "."), (".", "G"))


def test_maze_3x3_properties_goal_and_repr(maze_3x3: tuple[str, ...]) -> None:
    start = GridPosition(0, 0)
    goal = GridPosition(2, 2)
    maze = MazeProblem(maze_3x3, start, goal)

    assert maze.initial_state == start
    assert maze.goal == goal
    assert maze.is_goal(goal) is True
    assert maze.is_goal(start) is False
    assert maze.step_cost(start, "RIGHT", GridPosition(0, 1)) == 1.0
    assert "MazeProblem(rows=3, cols=3" in repr(maze)


def test_maze_from_file_small() -> None:
    maze = MazeProblem.from_file(Path("data/maze_small.txt"))

    assert len(maze.grid) == 6
    assert len(maze.grid[0]) == 7
    assert maze.initial_state == GridPosition(1, 1)
    assert maze.goal == GridPosition(4, 5)
    assert tuple(maze.actions(maze.initial_state)) == ("DOWN", "RIGHT")


@pytest.mark.parametrize(
    "content",
    [
        "",
        "   \n\n",
        "###\n#.#\n#G#\n",
        "###\n#S#\n#.#\n",
        "###\n#SS\n#G#\n",
        "###\n#SG\n#G#\n",
        "###\n#S\n#G#\n",
        "###\n#SX\n#G#\n",
    ],
)
def test_maze_from_file_invalid(tmp_path: Path, content: str) -> None:
    bad_file = tmp_path / "invalid_maze.txt"
    bad_file.write_text(content, encoding="utf-8")

    with pytest.raises(ValueError):
        MazeProblem.from_file(bad_file)


@pytest.mark.parametrize(
    ("grid", "start", "goal"),
    [
        ((), GridPosition(0, 0), GridPosition(0, 0)),
        (((),), GridPosition(0, 0), GridPosition(0, 0)),
        ((("S", "."), ("G",)), GridPosition(0, 0), GridPosition(1, 0)),
        ((("S", "X"), (".", "G")), GridPosition(0, 0), GridPosition(1, 1)),
        ((("S", "."), (".", "G")), GridPosition(-1, 0), GridPosition(1, 1)),
        ((("S", "."), (".", "G")), GridPosition(0, 0), GridPosition(2, 1)),
        ((("#", "."), (".", "G")), GridPosition(0, 0), GridPosition(1, 1)),
        ((("S", "."), (".", "#")), GridPosition(0, 0), GridPosition(1, 1)),
    ],
)
def test_maze_init_invalid(
    grid: Sequence[Sequence[str]],
    start: GridPosition,
    goal: GridPosition,
) -> None:
    with pytest.raises(ValueError):
        MazeProblem(grid, start, goal)


def test_maze_actions_deterministic_order() -> None:
    grid = (
        ("S", ".", "."),
        (".", ".", "."),
        (".", ".", "G"),
    )
    maze = MazeProblem(grid, GridPosition(0, 0), GridPosition(2, 2))

    assert tuple(maze.actions(GridPosition(1, 1))) == (
        "UP",
        "DOWN",
        "LEFT",
        "RIGHT",
    )
    assert tuple(maze.actions(GridPosition(0, 0))) == ("DOWN", "RIGHT")


def test_maze_result_valid_and_invalid(maze_3x3: tuple[str, ...]) -> None:
    maze = MazeProblem(maze_3x3, GridPosition(0, 0), GridPosition(2, 2))

    assert maze.result(GridPosition(0, 0), "RIGHT") == GridPosition(0, 1)
    assert maze.result(GridPosition(0, 0), "DOWN") == GridPosition(1, 0)

    with pytest.raises(ValueError):
        maze.result(GridPosition(0, 0), "DIAGONAL")
    with pytest.raises(ValueError):
        maze.result(GridPosition(0, 1), "DOWN")  # into wall '#'
    with pytest.raises(ValueError):
        maze.result(GridPosition(0, 0), "UP")  # out of bounds


@pytest.mark.parametrize(
    ("pos", "expected_manhattan", "expected_euclidean"),
    [
        (GridPosition(1, 1), 7.0, 5.0),
        (GridPosition(4, 5), 0.0, 0.0),
        (GridPosition(4, 1), 4.0, 4.0),
    ],
)
def test_grid_heuristics_values(
    pos: GridPosition,
    expected_manhattan: float,
    expected_euclidean: float,
) -> None:
    maze = MazeProblem.from_file(Path("data/maze_small.txt"))
    manhattan = ManhattanGridHeuristic()
    euclidean = EuclideanGridHeuristic()

    assert manhattan(pos, maze) == expected_manhattan
    assert euclidean(pos, maze) == pytest.approx(expected_euclidean)


def test_grid_heuristics_stateless_across_mazes(maze_3x3: tuple[str, ...]) -> None:
    small_maze = MazeProblem.from_file(Path("data/maze_small.txt"))
    tiny_maze = MazeProblem(maze_3x3, GridPosition(0, 0), GridPosition(2, 2))
    manhattan = ManhattanGridHeuristic()
    euclidean = EuclideanGridHeuristic()

    assert manhattan(GridPosition(1, 1), small_maze) == 7.0
    assert manhattan(GridPosition(0, 0), tiny_maze) == 4.0
    assert euclidean(GridPosition(1, 1), small_maze) == pytest.approx(5.0)
    assert euclidean(GridPosition(0, 0), tiny_maze) == pytest.approx(8**0.5)
