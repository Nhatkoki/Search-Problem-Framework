"""Manage and run registered search algorithms."""

from search_framework.algorithms.base import SearchAlgorithm


class SearchSolver[P, R]:
    """Coordinate one or more search algorithms for a problem."""

    def __init__(self) -> None:
        """Initialize the solver with no registered algorithms."""
        self._algorithms: list[SearchAlgorithm[P, R]] = []

    @property
    def algorithms(self) -> list[SearchAlgorithm[P, R]]:
        """Return a copy of the registered algorithms.

        Returns:
            A new list containing the registered algorithm objects.
        """
        return self._algorithms.copy()

    def add_algorithm(self, algo: SearchAlgorithm[P, R]) -> None:
        """Register an algorithm for future comparisons.

        Args:
            algo: Search algorithm to register.
        """
        self._algorithms.append(algo)

    def run(self, problem: P, algo: SearchAlgorithm[P, R]) -> R:
        """Run one algorithm on a problem.

        Args:
            problem: Problem instance to solve.
            algo: Search algorithm to execute.

        Returns:
            The result produced by the algorithm.
        """
        return algo.solve(problem)

    def compare(self, problem: P) -> list[R]:
        """Run all registered algorithms on the same problem.

        Args:
            problem: Problem instance passed to each registered algorithm.

        Returns:
            Results in the same order as the registered algorithms.
        """
        return [self.run(problem, algo) for algo in self._algorithms]
