from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class GridPosition:
    row: int = 0
    col: int = 0

    def __add__(self, other: GridPosition) -> GridPosition:
        return GridPosition(self.row + other.row, self.col + other.col)

    def __sub__(self, other: GridPosition) -> GridPosition:
        return GridPosition(self.row - other.row, self.col - other.col)

    def __str__(self) -> str:
        return f"({self.row}, {self.col})"


@dataclass(frozen=True)
class SearchStep[S, A]:
    state: S
    action: A | None
    step_cost: float

    def __post_init__(self) -> None:
        if self.step_cost < 0:
            raise ValueError("step_cost phải >= 0")


class SearchNode[S, A]:
    def __init__(
        self,
        state: S,
        parent: SearchNode[S, A] | None = None,
        action: A | None = None,
        path_cost: float = 0.0,
        depth: int = 0,
    ) -> None:
        if path_cost < 0:
            raise ValueError("path_cost phải >= 0")
        
        if depth < 0:
            raise ValueError("depth phải >= 0")
        
        self._state = state
        self._parent = parent
        self._action = action
        self._path_cost = path_cost
        self._depth = depth

    @property
    def state(self) -> S:
        return self._state

    @property
    def parent(self) -> SearchNode[S, A] | None:
        return self._parent

    @property
    def action(self) -> A | None:
        return self._action

    @property
    def path_cost(self) -> float:
        return self._path_cost

    @property
    def depth(self) -> int:
        return self._depth

    def reconstruct_steps(self) -> tuple[SearchStep[S, A], ...]:
        steps: list[SearchStep[S, A]] = []
        current: SearchNode[S, A] | None = self
        while current is not None:
            if current._parent is None:
                step_cost = 0.0
            else:
                step_cost = current._path_cost - current._parent._path_cost

            steps.append(SearchStep(current._state, current._action, step_cost))
            current = current._parent
        steps.reverse()

        return tuple(steps)

    def __lt__(self, other: SearchNode[S, A]) -> bool:
        return self._path_cost < other._path_cost

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, SearchNode):
            return NotImplemented
        
        return (
            self._state == other._state
            and self._path_cost == other._path_cost
            and self._depth == other._depth
        )

    def __hash__(self) -> int:
        return hash((self._state, self._path_cost, self._depth))

    def __repr__(self) -> str:
        return (
            f"SearchNode(state={self._state}, action={self._action}, "
            f"path_cost={self._path_cost}, depth={self._depth})"
        )

@dataclass
class BaseResult(ABC):
    algorithm_name: str
    success: bool
    nodes_expanded: int
    elapsed_time: float

    @abstractmethod
    def to_dict(self) -> dict[str, object]:
        return {
            "algorithm_name": self.algorithm_name,
            "success": self.success,
            "nodes_expanded": self.nodes_expanded,
            "elapsed_time": self.elapsed_time,
        }

@dataclass
class SearchResult[S, A](BaseResult):
    steps: tuple[SearchStep[S, A], ...]
    total_cost: float
    explored_trace: tuple[S, ...]

    def __len__(self) -> int:
        return len(self.steps)

    def __iter__(self) -> Iterator[SearchStep[S, A]]:
        return iter(self.steps)

    def __contains__(self, state: object) -> bool:
        return any(step.state == state for step in self.steps)

    def to_dict(self) -> dict[str, object]:
        return {
            "algorithm_name": self.algorithm_name,
            "success": self.success,
            "nodes_expanded": self.nodes_expanded,
            "elapsed_time": self.elapsed_time,
            "steps": [
                {
                    "state": step.state,
                    "action": step.action,
                    "step_cost": step.step_cost,
                }
                for step in self.steps
            ],
            "total_cost": self.total_cost,
            "explored_trace": list(self.explored_trace),
        }

@dataclass
class OptimizationResult[S](BaseResult):
    best_state: S
    best_cost: float
    cost_history: tuple[float, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "algorithm_name": self.algorithm_name,
            "success": self.success,
            "nodes_expanded": self.nodes_expanded,
            "elapsed_time": self.elapsed_time,
            "best_state": self.best_state,
            "best_cost": self.best_cost,
            "cost_history": list(self.cost_history),
        }

@dataclass
class GameSearchResult[A](BaseResult):
    best_action: A | None
    utility_value: float

    def to_dict(self) -> dict[str, object]:
        return {
            "algorithm_name": self.algorithm_name,
            "success": self.success,
            "nodes_expanded": self.nodes_expanded,
            "elapsed_time": self.elapsed_time,
            "best_action": self.best_action,
            "utility_value": self.utility_value,
        }
