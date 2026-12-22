from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from random import Random
from typing import Protocol


class SearchProblem[S, A](ABC):
    def __init__(self, initial_state: S) -> None:
        self._initial_state = initial_state

    @property
    def initial_state(self) -> S:
        return self._initial_state

    @abstractmethod
    def actions(self, state: S) -> Iterable[A]:
        pass

    @abstractmethod
    def result(self, state: S, action: A) -> S:
        pass

    @abstractmethod
    def is_goal(self, state: S) -> bool:
        pass

    def step_cost(self, state: S, action: A, next_state: S) -> float:
        return 1.0


class OptimizationProblem[S](Protocol):
    @property
    def initial_state(self) -> S: ...

    def neighbors(self, state: S) -> Iterable[S]: ...

    def evaluate(self, state: S) -> float: ...

    def random_state(self, rng: Random) -> S: ...


class AdversarialGame[S, A](ABC):
    def __init__(self, initial_state: S) -> None:
        self._initial_state = initial_state

    @property
    def initial_state(self) -> S:
        return self._initial_state

    @abstractmethod
    def current_player(self, state: S) -> int:
        pass

    @abstractmethod
    def actions(self, state: S) -> Iterable[A]:
        pass

    @abstractmethod
    def result(self, state: S, action: A) -> S:
        pass

    @abstractmethod
    def is_terminal(self, state: S) -> bool:
        pass

    @abstractmethod
    def utility(self, state: S, player: int) -> float:
        pass
