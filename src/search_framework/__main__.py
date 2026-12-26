"""Run a small end-to-end search comparison demo."""

from collections.abc import Sequence
from pathlib import Path

from search_framework.algorithms.base import SearchAlgorithm
from search_framework.algorithms.graph import (
    AStarSearch,
    BFSSearch,
    DFSSearch,
    UCSSearch,
)
from search_framework.core.models import GridPosition, SearchResult
from search_framework.orchestration import SearchSolver
from search_framework.problems.eight_puzzle import EightPuzzleProblem
from search_framework.problems.heuristics.grid import (
    EuclideanGridHeuristic,
    ManhattanGridHeuristic,
)
from search_framework.problems.heuristics.puzzle import (
    ManhattanPuzzleHeuristic,
    MisplacedTilesHeuristic,
)
from search_framework.problems.maze import MazeProblem

_MAX_STEPS = 100_000


def _print_comparison[S, A, P](
    title: str,
    problem: P,
    algorithms: Sequence[tuple[str, SearchAlgorithm[P, SearchResult[S, A]]]],
) -> None:
    solver: SearchSolver[P, SearchResult[S, A]] = SearchSolver()
    for _, algorithm in algorithms:
        solver.add_algorithm(algorithm)

    print(f"\n{title}")
    print(f"{'Algorithm':<18} {'Success':<8} {'Nodes expanded':>15} {'Cost':>8}")
    for (label, _), result in zip(algorithms, solver.compare(problem), strict=True):
        cost = f"{result.total_cost:.1f}" if result.success else "-"
        print(
            f"{label:<18} {result.success!s:<8} "
            f"{result.nodes_expanded:>15} {cost:>8}"
        )


def main() -> None:
    """Compare BFS, DFS, UCS, and A* on the sample maze and 8-puzzle."""
    data_dir = Path(__file__).resolve().parents[2] / "data"
    maze = MazeProblem.from_file(data_dir / "maze_small.txt")
    maze_algorithms: list[
        tuple[str, SearchAlgorithm[MazeProblem, SearchResult[GridPosition, str]]]
    ] = [
        ("BFS", BFSSearch(max_steps=_MAX_STEPS)),
        ("DFS", DFSSearch(max_steps=_MAX_STEPS)),
        ("UCS", UCSSearch(max_steps=_MAX_STEPS)),
        (
            "A* (Manhattan)",
            AStarSearch[GridPosition, str, MazeProblem](
                ManhattanGridHeuristic(), max_steps=_MAX_STEPS
            ),
        ),
        (
            "A* (Euclidean)",
            AStarSearch[GridPosition, str, MazeProblem](
                EuclideanGridHeuristic(), max_steps=_MAX_STEPS
            ),
        ),
    ]
    _print_comparison(
        "Maze",
        maze,
        maze_algorithms,
    )
    puzzle = EightPuzzleProblem.from_file(data_dir / "eight_puzzle.txt")
    puzzle_algorithms: list[
        tuple[
            str,
            SearchAlgorithm[
                EightPuzzleProblem,
                SearchResult[tuple[int, ...], str],
            ],
        ]
    ] = [
        ("BFS", BFSSearch(max_steps=_MAX_STEPS)),
        ("DFS", DFSSearch(max_steps=_MAX_STEPS)),
        ("UCS", UCSSearch(max_steps=_MAX_STEPS)),
        (
            "A* (Misplaced)",
            AStarSearch[tuple[int, ...], str, EightPuzzleProblem](
                MisplacedTilesHeuristic(), max_steps=_MAX_STEPS
            ),
        ),
        (
            "A* (Manhattan)",
            AStarSearch[tuple[int, ...], str, EightPuzzleProblem](
                ManhattanPuzzleHeuristic(), max_steps=_MAX_STEPS
            ),
        ),
    ]
    _print_comparison(
        "8-puzzle",
        puzzle,
        puzzle_algorithms,
    )


if __name__ == "__main__":
    main()
