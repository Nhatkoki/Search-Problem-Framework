"""Manage and run registered search algorithms."""

from __future__ import annotations

import csv
from collections.abc import Sequence
from pathlib import Path
from time import perf_counter
from types import TracebackType

from search_framework.algorithms.base import SearchAlgorithm
from search_framework.core.models import BaseResult


class SearchTimer:
    """Measure elapsed time while a search algorithm is running."""

    def __init__(self) -> None:
        self._start = 0.0
        self._elapsed = 0.0

    @property
    def elapsed(self) -> float:
        """Return elapsed time in seconds."""
        return self._elapsed

    def __enter__(self) -> SearchTimer:
        self._start = perf_counter()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self._elapsed = perf_counter() - self._start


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
        with SearchTimer() as timer:
            result = algo.solve(problem)
        if isinstance(result, BaseResult):
            result.elapsed_time = timer.elapsed
        return result

    def compare(self, problem: P) -> list[R]:
        """Run all registered algorithms on the same problem.

        Args:
            problem: Problem instance passed to each registered algorithm.

        Returns:
            Results in the same order as the registered algorithms.
        """
        return [self.run(problem, algo) for algo in self._algorithms]

    @staticmethod
    def export_csv(filepath: Path, results: Sequence[BaseResult]) -> None:
        """Export result data to a CSV file."""
        rows = [result.to_dict() for result in results]
        fieldnames = list(dict.fromkeys(key for row in rows for key in row))
        if not fieldnames:
            fieldnames = [
                "algorithm_name",
                "success",
                "nodes_expanded",
                "elapsed_time",
            ]

        with filepath.open("w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
