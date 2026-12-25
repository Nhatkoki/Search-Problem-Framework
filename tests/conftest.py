from __future__ import annotations

from collections.abc import Iterable

import pytest

from search_framework.problems.base import SearchProblem


@pytest.fixture
def maze_3x3() -> tuple[str, ...]:
    """Provide a 3-by-3 maze fixture with a four-step optimal solution."""
    return ("S..", ".#.", "..G")


class FakeProblem(SearchProblem[int, str]):
    """Provide a small deterministic graph for search algorithm tests."""

    def __init__(self) -> None:
        """Initialize the fake problem at state zero."""
        super().__init__(initial_state=0)

    def actions(self, state: int) -> Iterable[str]:
        """Return available actions from a state.

        Args:
            state: Current integer state.

        Returns:
            Available action names.
        """
        if state == 0:
            return ("left", "right")
        if state in (1, 2):
            return ("finish",)
        return ()

    def result(self, state: int, action: str) -> int:
        """Apply an action and return the next state.

        Args:
            state: Current integer state.
            action: Action to apply.

        Returns:
            The resulting integer state.

        Raises:
            ValueError: If the action is not valid for the given state.
        """
        if state == 0 and action == "left":
            return 1
        if state == 0 and action == "right":
            return 2
        if state in (1, 2) and action == "finish":
            return 3
        raise ValueError("Action is invalid for the given state")

    def is_goal(self, state: int) -> bool:
        """Check whether the state is the terminal goal.

        Args:
            state: Integer state to check.

        Returns:
            True if state is the goal state.
        """
        return state == 3


@pytest.fixture
def fake_problem() -> FakeProblem:
    """Provide a fresh fake search problem."""
    return FakeProblem()


# TODO(TV3): Add FakeAlgorithm after TV2 merges algorithms/base.py.
