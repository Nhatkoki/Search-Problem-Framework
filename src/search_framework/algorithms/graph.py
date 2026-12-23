from search_framework.algorithms.base import GraphSearch
from search_framework.algorithms.frontier import (
    FIFOFrontier,
    Frontier,
    LIFOFrontier,
)
from search_framework.problems.base import SearchProblem


class BFSSearch[S, A](GraphSearch[S, A]):
    def __init__(self, max_steps: int) -> None:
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


class DFSSearch[S, A](GraphSearch[S, A]):
    def __init__(self, max_steps: int) -> None:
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