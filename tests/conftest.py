from __future__ import annotations

from collections.abc import Iterable

import pytest

from search_framework.problems.base import SearchProblem


@pytest.fixture
def maze_3x3() -> tuple[str, ...]:
    # Đáp án tối ưu: 4 bước từ S đến G.
    return ("S..", ".#.", "..G")


class FakeProblem(SearchProblem[int, str]):
    def __init__(self) -> None:
        super().__init__(initial_state=0)

    def actions(self, state: int) -> Iterable[str]:
        if state == 0:
            return ("left", "right")
        if state in (1, 2):
            return ("finish",)
        return ()

    def result(self, state: int, action: str) -> int:
        if state == 0 and action == "left":
            return 1
        if state == 0 and action == "right":
            return 2
        if state in (1, 2) and action == "finish":
            return 3
        raise ValueError("Hành động không hợp lệ cho trạng thái")

    def is_goal(self, state: int) -> bool:
        return state == 3


@pytest.fixture
def fake_problem() -> FakeProblem:
    return FakeProblem()


# TODO(TV3): thêm FakeAlgorithm sau khi TV2 merge algorithms/base.py
