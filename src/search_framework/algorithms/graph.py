from search_framework.algorithms.base import GraphSearch
from search_framework.algorithms.frontier import (
    FIFOFrontier,
    Frontier,
    LIFOFrontier,
    PriorityFrontier,
)
from search_framework.problems.base import SearchProblem
from search_framework.problems.heuristics import Heuristic


class BFSSearch[S, A](GraphSearch[S, A, SearchProblem[S, A]]):
    def __init__(self, max_steps: int = 10_000) -> None:
        super().__init__(max_steps)

    def name(self) -> str:
        """
        Returns the name of the search algorithm.

        Args:
            None

        Returns:
            name (str): name of the algorithm

        """
        return "BFS"

    def _create_frontier(self, problem: SearchProblem[S, A]) -> Frontier[S, A]:
        """
        Creates the appropriate frontier for the search algorithm

        Args:
            problem (P): the problem

        Returns:
            frontier (Frontier): the appropriate frontier

        """
        return FIFOFrontier()


class DFSSearch[S, A](GraphSearch[S, A, SearchProblem[S, A]]):
    def __init__(self, max_steps: int = 10_000) -> None:
        super().__init__(max_steps)

    def name(self) -> str:
        """
        Returns the name of the search algorithm.

        Args:
            None

        Returns:
            name (str): name of the algorithm

        """
        return "DFS"

    def _create_frontier(self, problem: SearchProblem[S, A]) -> Frontier[S, A]:
        """
        Creates the appropriate frontier for the search algorithm

        Args:
            problem (P): the problem

        Returns:
            frontier (Frontier): the appropriate frontier

        """
        return LIFOFrontier()


class UCSSearch[S, A](GraphSearch[S, A, SearchProblem[S, A]]):
    def __init__(self, max_steps: int = 10_000) -> None:
        super().__init__(max_steps)

    def name(self) -> str:
        """
        Returns the name of the search algorithm.

        Args:
            None

        Returns:
            name (str): name of the algorithm

        """
        return "UCS"

    def _create_frontier(self, problem: SearchProblem[S, A]) -> Frontier[S, A]:
        """
        Creates the appropriate frontier for the search algorithm.

        Args:
            problem (SearchProblem[S, A]): the problem

        Returns:
            frontier (Frontier[S, A]): the appropriate frontier

        """
        return PriorityFrontier(key_fn=lambda node: node.path_cost)


class AStarSearch[S, A, P](GraphSearch[S, A, P]):
    def __init__(
        self,
        heuristic: Heuristic[S, P],
        max_steps: int = 10_000,
    ) -> None:
        super().__init__(max_steps)
        self._heuristic: Heuristic[S, P] = heuristic

    def name(self) -> str:
        """
        Returns the name of the search algorithm.

        Args:
            None

        Returns:
            name (str): name of the algorithm

        """
        return "A*"

    def _create_frontier(self, problem: P) -> Frontier[S, A]:
        """
        Creates the appropriate frontier for the search algorithm.

        Args:
            problem (P): the problem

        Returns:
            frontier (Frontier[S, A]): the appropriate frontier

        """
        return PriorityFrontier(
            key_fn=lambda node: node.path_cost + self._heuristic(node.state, problem)
        )