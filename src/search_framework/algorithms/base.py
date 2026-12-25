import time
from abc import ABC, abstractmethod
from collections.abc import Iterator
from typing import cast

from search_framework.algorithms.frontier import Frontier
from search_framework.core.models import (
    GameSearchResult,
    OptimizationResult,
    SearchNode,
    SearchResult,
)
from search_framework.problems.base import (
    AdversarialGame,
    OptimizationProblem,
    SearchProblem,
)


class SearchAlgorithm[P, R](ABC):
    total_runs: int = 0

    def __init__(self, max_steps: int = 10_000) -> None:
        if max_steps <= 0:
            raise ValueError("max_steps must be positive.")
        self._max_steps = max_steps

    @property
    def max_steps(self) -> int:
        """
        Property - getter method for max_steps attribute.

        Args:
            None

        Returns:
            max_steps (int): maximum number of steps

        """
        return self._max_steps

    @abstractmethod
    def name(self) -> str:
        """Returns the name of the search algorithm."""
        pass

    def solve(self, problem: P) -> R:
        """
        Executes the search algorithm and tracks the number of problems solved.

        Args:
            problem (P): the problem needs to be solved

        Returns:
            solution (R): the solution

        """
        SearchAlgorithm.total_runs += 1
        return self._execute(problem)

    @abstractmethod
    def _execute(self, problem: P) -> R:
        """Solves the problem using search algorithm."""
        pass


class GraphSearch[S, A, P](SearchAlgorithm[P, SearchResult[S, A]]):
    @abstractmethod
    def _create_frontier(self, problem: P) -> Frontier[S, A]:
        """Create the frontier to solve the problem."""
        pass

    def step_solve(self, problem: P) -> Iterator[SearchNode[S, A]]:
        """
        Method for finding a solution from the initial state to the goal state.

        Args:
            problem (P): the problem

        Returns:
            solution (iterator(SearchNode)): steps to reach the goal

        """
        search_problem = cast(SearchProblem[S, A], problem)
        frontier = self._create_frontier(problem)
        start_node: SearchNode[S, A] = SearchNode(state=search_problem.initial_state)
        frontier.push(start_node)

        explored: set[S] = set()
        steps = 0

        while frontier and steps < self._max_steps:
            node = frontier.pop()

            if node.state in explored:
                continue

            explored.add(node.state)
            steps += 1
            yield node

            if search_problem.is_goal(node.state):
                break

            for action in search_problem.actions(node.state):
                next_state = search_problem.result(node.state, action)
                if next_state not in explored:
                    new_cost = node.path_cost + search_problem.step_cost(
                        node.state, action, next_state
                    )
                    child = SearchNode(
                        state=next_state,
                        parent=node,
                        action=action,
                        path_cost=new_cost,
                        depth=node.depth + 1,
                    )
                    frontier.push(child)

    def _execute(self, problem: P) -> SearchResult[S, A]:
        """
        Method producing the SearchResult object of the problem.

        Args:
            problem (P): the problem

        Returns:
            result (SearchResult): result & statistics of the solution

        """
        search_problem = cast(SearchProblem[S, A], problem)
        start_time = time.perf_counter()

        explored_trace: list[S] = []
        goal_node: SearchNode[S, A] | None = None

        for node in self.step_solve(problem):
            explored_trace.append(node.state)
            if search_problem.is_goal(node.state):
                goal_node = node
                break

        elapsed_time = time.perf_counter() - start_time

        if goal_node is not None:
            return SearchResult(
                algorithm_name=self.name(),
                success=True,
                nodes_expanded=len(explored_trace),
                elapsed_time=elapsed_time,
                steps=goal_node.reconstruct_steps(),
                total_cost=goal_node.path_cost,
                explored_trace=tuple(explored_trace),
            )

        return SearchResult(
            algorithm_name=self.name(),
            success=False,
            nodes_expanded=len(explored_trace),
            elapsed_time=elapsed_time,
            steps=(),
            total_cost=0.0,
            explored_trace=tuple(explored_trace),
        )


class LocalSearch[S](
    SearchAlgorithm[OptimizationProblem[S], OptimizationResult[S]]
):
    """Abstract base class for local search optimization algorithms."""

    def __init__(
        self, max_steps: int = 10_000, seed: int | None = None
    ) -> None:
        super().__init__(max_steps)
        self._seed: int | None = seed

    @abstractmethod
    def _execute(
        self, problem: OptimizationProblem[S]
    ) -> OptimizationResult[S]:
        """Run local search on the given optimization problem."""
        pass


class AdversarialSearch[S, A](
    SearchAlgorithm[AdversarialGame[S, A], GameSearchResult[A]]
):
    """Abstract base class for adversarial game search algorithms."""

    def __init__(self, max_depth: int = 9, max_steps: int = 10_000) -> None:
        super().__init__(max_steps)
        if max_depth <= 0:
            raise ValueError("max_depth must be positive.")
        self._max_depth = max_depth

    @property
    def max_depth(self) -> int:
        """
        Property - getter method for max_depth attribute.

        Args:
            None

        Returns:
            max_depth (int): maximum search depth in the game tree

        """
        return self._max_depth

    @abstractmethod
    def _execute(
        self, problem: AdversarialGame[S, A]
    ) -> GameSearchResult[A]:
        """Run adversarial search on the given game."""
        pass