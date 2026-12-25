"""Run a small end-to-end search comparison demo."""

from pathlib import Path

from search_framework.algorithms.graph import BFSSearch, DFSSearch
from search_framework.core.models import SearchResult
from search_framework.orchestration import SearchSolver
from search_framework.problems.base import SearchProblem
from search_framework.problems.eight_puzzle import EightPuzzleProblem
from search_framework.problems.maze import MazeProblem

def _print_comparison[S, A](
    title: str,
    problem: SearchProblem[S, A],
) -> None:
    solver: SearchSolver[SearchProblem[S, A], SearchResult[S, A]] = SearchSolver()
    solver.add_algorithm(BFSSearch(max_steps=100_000))
    solver.add_algorithm(DFSSearch(max_steps=100_000))

    print(f"\n{title}")
    print(f"{'Algorithm':<10} {'Success':<8} {'Nodes expanded':>15} {'Cost':>8}")
    for result in solver.compare(problem):
        cost = f"{result.total_cost:.1f}" if result.success else "-"
        print(
            f"{result.algorithm_name:<10} {result.success!s:<8} "
            f"{result.nodes_expanded:>15} {cost:>8}"
        )


def main() -> None:
    """Run BFS and DFS on the sample maze and 8-puzzle."""
    data_dir = Path(__file__).resolve().parents[2] / "data"
    _print_comparison("Maze", MazeProblem.from_file(data_dir / "maze_small.txt"))
    _print_comparison(
        "8-puzzle",
        EightPuzzleProblem.from_file(data_dir / "eight_puzzle.txt"),
    )


if __name__ == "__main__":
    main()
