"""Tests for search algorithm orchestration in SearchSolver."""

from search_framework.algorithms.base import SearchAlgorithm
from search_framework.orchestration import SearchSolver
from search_framework.problems.eight_puzzle import EightPuzzleProblem


class _NamedAlgorithm(SearchAlgorithm[EightPuzzleProblem, str]):
    """Fake algorithm that returns a label to test solver delegation."""

    def __init__(self, algorithm_name: str) -> None:
        """Initialize the fake algorithm with a distinguishing name.

        Args:
            algorithm_name: Label returned by this algorithm.
        """
        super().__init__(max_steps=1)
        self._algorithm_name = algorithm_name

    def name(self) -> str:
        """Return the configured algorithm name.

        Returns:
            The algorithm label.
        """
        return self._algorithm_name

    def _execute(self, problem: EightPuzzleProblem) -> str:
        """Return the label and initial state to verify the input problem.

        Args:
            problem: Puzzle instance passed to the algorithm.

        Returns:
            A string containing the algorithm label and initial state.
        """
        return f"{self._algorithm_name}:{problem.initial_state}"


def test_add_algorithm_run_and_compare() -> None:
    """Register algorithms, run one, and compare all in registration order."""
    problem = EightPuzzleProblem((0, 2, 3, 1, 4, 6, 7, 5, 8))
    first = _NamedAlgorithm("first")
    second = _NamedAlgorithm("second")
    solver = SearchSolver[EightPuzzleProblem, str]()

    solver.add_algorithm(first)
    solver.add_algorithm(second)

    assert solver.run(problem, first) == f"first:{problem.initial_state}"
    assert solver.compare(problem) == [
        f"first:{problem.initial_state}",
        f"second:{problem.initial_state}",
    ]


def test_algorithms_property_returns_a_defensive_copy() -> None:
    """Ensure mutations to the exposed list do not change registered algorithms."""
    solver = SearchSolver[EightPuzzleProblem, str]()
    algorithm = _NamedAlgorithm("first")
    solver.add_algorithm(algorithm)

    exposed_algorithms = solver.algorithms
    exposed_algorithms.clear()

    assert solver.algorithms == [algorithm]
