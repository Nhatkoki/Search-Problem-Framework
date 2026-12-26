from collections.abc import Iterable
from pathlib import Path

import pytest

from search_framework.algorithms import (
    AdversarialSearch,
    AStarSearch,
    BFSSearch,
    DFSSearch,
    GraphSearch,
    LocalSearch,
    SearchAlgorithm,
    UCSSearch,
)
from search_framework.core.models import (
    GameSearchResult,
    GridPosition,
    OptimizationResult,
    SearchNode,
    SearchResult,
)
from search_framework.problems.base import (
    AdversarialGame,
    OptimizationProblem,
    SearchProblem,
)
from search_framework.problems.eight_puzzle import EightPuzzleProblem
from search_framework.problems.heuristics import (
    EuclideanGridHeuristic,
    ManhattanGridHeuristic,
)
from search_framework.problems.heuristics.puzzle import (
    ManhattanPuzzleHeuristic,
    MisplacedTilesHeuristic,
)
from search_framework.problems.maze import MazeProblem


class WeightedGraphProblem(SearchProblem[str, str]):
    """Small weighted graph where shortest path by edges differs from lowest cost."""

    def __init__(self) -> None:
        super().__init__(initial_state="S")
        self._edges: dict[str, dict[str, tuple[str, float]]] = {
            "S": {"direct": ("G", 10.0), "to_a": ("A", 1.0)},
            "A": {"to_b": ("B", 1.0)},
            "B": {"to_g": ("G", 1.0)},
            "G": {},
        }

    def actions(self, state: str) -> Iterable[str]:
        """
        Return available actions from the given node state.

        Args:
            state (str): current graph node name

        Returns:
            actions (Iterable[str]): valid outgoing edge labels

        """
        return tuple(self._edges[state].keys())

    def result(self, state: str, action: str) -> str:
        """
        Return the next state after taking the given action.

        Args:
            state (str): current graph node name
            action (str): edge label to follow

        Returns:
            next_state (str): destination node name

        """
        return self._edges[state][action][0]

    def is_goal(self, state: str) -> bool:
        """
        Check whether the current state is the goal node.

        Args:
            state (str): current graph node name

        Returns:
            reached (bool): True if state equals "G", False otherwise

        """
        return state == "G"

    def step_cost(self, state: str, action: str, next_state: str) -> float:
        """
        Return the edge weight for the transition.

        Args:
            state (str): current graph node name
            action (str): edge label taken
            next_state (str): destination node name

        Returns:
            cost (float): non-negative weight of the edge

        """
        return self._edges[state][action][1]


class CyclicUnreachableProblem(SearchProblem[int, str]):
    """Small cyclic graph whose goal state cannot be reached."""

    def __init__(self) -> None:
        super().__init__(initial_state=0)

    def actions(self, state: int) -> Iterable[str]:
        """
        Return the single toggle action creating a 0 <-> 1 cycle.

        Args:
            state (int): current integer state

        Returns:
            actions (Iterable[str]): tuple containing "toggle"

        """
        return ("toggle",)

    def result(self, state: int, action: str) -> int:
        """
        Switch between state 0 and state 1.

        Args:
            state (int): current integer state
            action (str): transition label

        Returns:
            next_state (int): 1 if state is 0, else 0

        """
        return 1 if state == 0 else 0

    def is_goal(self, state: int) -> bool:
        """
        Check whether the unreachable goal state 99 is reached.

        Args:
            state (int): current integer state

        Returns:
            reached (bool): True if state is 99, False otherwise

        """
        return state == 99


class ZeroGraphHeuristic:
    """Admissible zero heuristic for testing AStarSearch on WeightedGraphProblem."""

    def __call__(self, state: str, problem: WeightedGraphProblem) -> float:
        """
        Return 0.0 for every state.

        Args:
            state (str): current graph node name
            problem (WeightedGraphProblem): weighted graph problem instance

        Returns:
            estimate (float): always 0.0

        """
        return 0.0


def test_abstract_base_classes_cannot_be_instantiated() -> None:
    """
    Verify abstract algorithm base classes cannot be instantiated directly.

    Args:
        None

    Returns:
        None

    """
    with pytest.raises(TypeError):
        SearchAlgorithm(100)  # type: ignore[abstract]

    with pytest.raises(TypeError):
        GraphSearch(100)  # type: ignore[abstract]

    with pytest.raises(TypeError):
        LocalSearch(100)  # type: ignore[abstract]

    with pytest.raises(TypeError):
        AdversarialSearch(4)  # type: ignore[abstract]


def test_local_and_adversarial_search_skeleton_attributes() -> None:
    """
    Verify LocalSearch seed and AdversarialSearch max_depth property and validation.

    Args:
        None

    Returns:
        None

    """

    class DummyLocalSearch(LocalSearch[int]):
        """Minimal concrete LocalSearch subclass for testing base skeleton."""

        def name(self) -> str:
            return "DummyLocal"

        def _execute(
            self, problem: OptimizationProblem[int]
        ) -> OptimizationResult[int]:
            state = problem.initial_state
            return OptimizationResult(
                algorithm_name=self.name(),
                success=True,
                nodes_expanded=0,
                elapsed_time=0.0,
                best_state=state,
                best_cost=problem.evaluate(state),
                cost_history=(problem.evaluate(state),),
            )

    class DummyAdversarialSearch(AdversarialSearch[int, int]):
        """Minimal concrete AdversarialSearch subclass for testing base skeleton."""

        def name(self) -> str:
            return "DummyAdversarial"

        def _execute(
            self, problem: AdversarialGame[int, int]
        ) -> GameSearchResult[int]:
            return GameSearchResult(
                algorithm_name=self.name(),
                success=True,
                nodes_expanded=0,
                elapsed_time=0.0,
                best_action=None,
                utility_value=0.0,
            )

    local_algo = DummyLocalSearch(max_steps=500, seed=42)
    assert local_algo.max_steps == 500
    assert local_algo._seed == 42

    adv_algo = DummyAdversarialSearch(max_depth=5, max_steps=300)
    assert adv_algo.max_depth == 5
    assert adv_algo.max_steps == 300

    with pytest.raises(ValueError):
        DummyAdversarialSearch(max_depth=0)

    with pytest.raises(ValueError):
        DummyAdversarialSearch(max_depth=-3)


@pytest.mark.parametrize("invalid_steps", [0, -1, -50])
def test_invalid_max_steps_raises_value_error(invalid_steps: int) -> None:
    """
    Verify creating a search algorithm with non-positive max_steps raises ValueError.

    Args:
        invalid_steps (int): invalid max_steps value (<= 0)

    Returns:
        None

    """
    with pytest.raises(ValueError):
        BFSSearch(max_steps=invalid_steps)


def test_max_steps_property_returns_configured_value() -> None:
    """
    Verify max_steps property returns the configured step limit.

    Args:
        None

    Returns:
        None

    """
    algo: BFSSearch[int, str] = BFSSearch(max_steps=250)
    assert algo.max_steps == 250


@pytest.mark.parametrize(
    ("algo", "expected_name"),
    [
        (BFSSearch[int, str](), "BFS"),
        (DFSSearch[int, str](), "DFS"),
        (UCSSearch[int, str](), "UCS"),
    ],
)
def test_uninformed_algorithms_solve_fake_problem(
    algo: GraphSearch[int, str, SearchProblem[int, str]],
    expected_name: str,
    fake_problem: SearchProblem[int, str],
) -> None:
    """
    Verify BFS, DFS, and UCS solve the shared fake_problem fixture.

    Args:
        algo (GraphSearch[int, str, SearchProblem[int, str]]): algorithm instance
        expected_name (str): expected algorithm name string
        fake_problem (SearchProblem[int, str]): fixture from conftest.py

    Returns:
        None

    """
    result = algo.solve(fake_problem)

    assert algo.name() == expected_name
    assert result.algorithm_name == expected_name
    assert result.success is True
    assert result.total_cost == 2.0
    assert result.nodes_expanded >= 1
    assert result.elapsed_time >= 0.0
    assert len(result) == 3
    assert result.steps[0].state == 0
    assert result.steps[-1].state == 3
    assert 3 in result


@pytest.mark.parametrize(
    ("algo", "check_optimal"),
    [
        (BFSSearch[GridPosition, str](), True),
        (DFSSearch[GridPosition, str](), False),
        (UCSSearch[GridPosition, str](), True),
        (AStarSearch[GridPosition, str, MazeProblem](ManhattanGridHeuristic()), True),
        (AStarSearch[GridPosition, str, MazeProblem](EuclideanGridHeuristic()), True),
    ],
)
def test_graph_algorithms_solve_maze_small(
    algo: SearchAlgorithm[MazeProblem, SearchResult[GridPosition, str]],
    check_optimal: bool,
) -> None:
    """
    Verify BFS, DFS, UCS, and A* (with 2 heuristics) solve data/maze_small.txt.

    Args:
        algo (SearchAlgorithm[MazeProblem, SearchResult[GridPosition, str]]):
            graph search algorithm
        check_optimal (bool): whether optimal cost 7.0 is guaranteed

    Returns:
        None

    """
    maze = MazeProblem.from_file(Path("data/maze_small.txt"))
    result = algo.solve(maze)

    assert result.success is True
    assert result.steps[0].state == maze.initial_state
    assert result.steps[-1].state == maze.goal
    assert result.nodes_expanded == len(result.explored_trace)

    if check_optimal:
        assert result.total_cost == 7.0
        assert len(result.steps) == 8
    else:
        assert result.total_cost >= 7.0


@pytest.mark.parametrize(
    "algo",
    [
        BFSSearch[tuple[int, ...], str](),
        UCSSearch[tuple[int, ...], str](),
        AStarSearch[tuple[int, ...], str, EightPuzzleProblem](
            ManhattanPuzzleHeuristic()
        ),
        AStarSearch[tuple[int, ...], str, EightPuzzleProblem](
            MisplacedTilesHeuristic()
        ),
    ],
)
def test_graph_algorithms_solve_eight_puzzle(
    algo: SearchAlgorithm[EightPuzzleProblem, SearchResult[tuple[int, ...], str]],
) -> None:
    """
    Verify BFS, UCS, and A* (with 2 puzzle heuristics) solve EightPuzzleProblem.

    Args:
        algo (SearchAlgorithm[EightPuzzleProblem, SearchResult[tuple[int, ...], str]]):
            graph search algorithm

    Returns:
        None

    """
    problem = EightPuzzleProblem((0, 2, 3, 1, 4, 6, 7, 5, 8))
    result = algo.solve(problem)

    assert result.success is True
    assert result.total_cost == 4.0
    assert result.steps[0].state == problem.initial_state
    assert result.steps[-1].state == problem.goal_board


def test_ucs_and_astar_find_lowest_cost_on_weighted_graph() -> None:
    """
    Verify UCS and A* find lower total_cost than BFS on a weighted graph.

    Args:
        None

    Returns:
        None

    """
    problem = WeightedGraphProblem()

    bfs_result = BFSSearch[str, str]().solve(problem)
    ucs_result = UCSSearch[str, str]().solve(problem)
    astar_result = AStarSearch[str, str, WeightedGraphProblem](
        ZeroGraphHeuristic()
    ).solve(problem)

    assert bfs_result.success is True
    assert bfs_result.total_cost == 10.0
    assert [step.state for step in bfs_result] == ["S", "G"]

    assert ucs_result.success is True
    assert ucs_result.total_cost == 3.0
    assert [step.state for step in ucs_result] == ["S", "A", "B", "G"]

    assert astar_result.success is True
    assert astar_result.total_cost == 3.0
    assert [step.state for step in astar_result] == ["S", "A", "B", "G"]


def test_astar_expands_fewer_or_equal_nodes_than_ucs() -> None:
    """
    Verify A* with informative heuristics expands no more nodes than UCS.

    Args:
        None

    Returns:
        None

    """
    maze = MazeProblem.from_file(Path("data/maze_small.txt"))
    ucs_maze = UCSSearch[GridPosition, str]().solve(maze)
    astar_maze = AStarSearch[GridPosition, str, MazeProblem](
        ManhattanGridHeuristic()
    ).solve(maze)

    assert astar_maze.total_cost == ucs_maze.total_cost == 7.0
    assert astar_maze.nodes_expanded <= ucs_maze.nodes_expanded

    puzzle = EightPuzzleProblem((0, 2, 3, 1, 4, 6, 7, 5, 8))
    ucs_puzzle = UCSSearch[tuple[int, ...], str]().solve(puzzle)
    astar_puzzle = AStarSearch[tuple[int, ...], str, EightPuzzleProblem](
        ManhattanPuzzleHeuristic()
    ).solve(puzzle)

    assert astar_puzzle.total_cost == ucs_puzzle.total_cost == 4.0
    assert astar_puzzle.nodes_expanded < ucs_puzzle.nodes_expanded


@pytest.mark.parametrize(
    "algo",
    [
        BFSSearch[GridPosition, str](),
        DFSSearch[GridPosition, str](),
        UCSSearch[GridPosition, str](),
        AStarSearch[GridPosition, str, MazeProblem](ManhattanGridHeuristic()),
    ],
)
def test_step_solve_traces_expanded_nodes_to_goal(
    algo: GraphSearch[GridPosition, str, MazeProblem],
    maze_3x3: tuple[str, ...],
) -> None:
    """
    Verify step_solve yields SearchNode objects from start to goal without repeats.

    Args:
        algo (GraphSearch[GridPosition, str, MazeProblem]): graph search algorithm
        maze_3x3 (tuple[str, ...]): 3x3 maze fixture from conftest.py

    Returns:
        None

    """
    maze = MazeProblem(maze_3x3, GridPosition(0, 0), GridPosition(2, 2))
    step_generator = algo.step_solve(maze)
    first_node = next(step_generator)
    nodes: list[SearchNode[GridPosition, str]] = [first_node, *step_generator]
    states = [node.state for node in nodes]

    assert len(nodes) >= 1
    assert nodes[0].state == maze.initial_state
    assert nodes[-1].state == maze.goal
    assert len(states) == len(set(states))

    result = algo.solve(maze)
    assert tuple(states) == result.explored_trace


def test_unreachable_goal_and_max_steps_limit(maze_3x3: tuple[str, ...]) -> None:
    """
    Verify algorithms terminate safely on cyclic unreachable goals and max_steps.

    Args:
        maze_3x3 (tuple[str, ...]): 3x3 maze fixture from conftest.py

    Returns:
        None

    """
    unreachable = CyclicUnreachableProblem()
    unreachable_result = BFSSearch[int, str](max_steps=100).solve(unreachable)

    assert unreachable_result.success is False
    assert unreachable_result.steps == ()
    assert unreachable_result.total_cost == 0.0
    assert unreachable_result.nodes_expanded == 2

    maze = MazeProblem(maze_3x3, GridPosition(0, 0), GridPosition(2, 2))
    limited_result = BFSSearch[GridPosition, str](max_steps=2).solve(maze)

    assert limited_result.success is False
    assert limited_result.steps == ()
    assert limited_result.total_cost == 0.0
    assert limited_result.nodes_expanded == 2


def test_graph_search_is_stateless_and_tracks_total_runs(
    fake_problem: SearchProblem[int, str],
) -> None:
    """
    Verify repeated solve calls are stateless and increment SearchAlgorithm.total_runs.

    Args:
        fake_problem (SearchProblem[int, str]): fixture from conftest.py

    Returns:
        None

    """
    algo: BFSSearch[int, str] = BFSSearch()
    before_runs = SearchAlgorithm.total_runs

    first_result = algo.solve(fake_problem)
    second_result = algo.solve(fake_problem)

    assert SearchAlgorithm.total_runs == before_runs + 2
    assert first_result.success is True
    assert second_result.success is True
    assert first_result.steps == second_result.steps
    assert first_result.explored_trace == second_result.explored_trace
    assert first_result.total_cost == second_result.total_cost
