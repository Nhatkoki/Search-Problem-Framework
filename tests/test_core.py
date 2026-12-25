from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from search_framework.core import (
    BaseResult,
    GameSearchResult,
    GridPosition,
    OptimizationResult,
    SearchNode,
    SearchResult,
    SearchStep,
)


def test_grid_position_operations_and_str() -> None:
    a = GridPosition(1, 2)
    b = GridPosition()
    c = GridPosition(3, 1)

    assert b == GridPosition(0, 0)
    assert a + c == GridPosition(4, 3)
    assert c - a == GridPosition(2, -1)
    assert str(a) == "(1, 2)"


def test_grid_position_frozen_and_hash() -> None:
    a = GridPosition(1, 2)
    with pytest.raises(FrozenInstanceError):
        a.row = 5  # type: ignore[misc]

    positions = {GridPosition(1, 2), GridPosition(1, 2)}
    assert len(positions) == 1


@pytest.mark.parametrize(
    ("action", "step_cost"),
    [(None, 0.0), ("RIGHT", 1.5)],
)
def test_search_step_valid(action: str | None, step_cost: float) -> None:
    step = SearchStep(GridPosition(0, 0), action, step_cost)
    assert step.state == GridPosition(0, 0)
    assert step.action == action
    assert step.step_cost == step_cost


def test_search_step_negative_cost_and_frozen() -> None:
    with pytest.raises(ValueError):
        SearchStep(GridPosition(0, 0), "RIGHT", -1.5)

    step = SearchStep(GridPosition(0, 0), "UP", 1.0)
    with pytest.raises(FrozenInstanceError):
        step.step_cost = 2.0  # type: ignore[misc]


@pytest.mark.parametrize(
    ("path_cost", "depth"),
    [(-0.1, 0), (0.0, -1), (-2.0, -3)],
)
def test_search_node_invalid_values(path_cost: float, depth: int) -> None:
    with pytest.raises(ValueError):
        SearchNode(GridPosition(0, 0), path_cost=path_cost, depth=depth)


def test_search_node_properties_and_reconstruct_steps() -> None:
    n0: SearchNode[GridPosition, str] = SearchNode(GridPosition(0, 0))
    n1 = SearchNode(
        GridPosition(0, 1), parent=n0, action="RIGHT", path_cost=1.5, depth=1
    )
    n2 = SearchNode(
        GridPosition(1, 1), parent=n1, action="DOWN", path_cost=4.0, depth=2
    )

    assert n2.state == GridPosition(1, 1)
    assert n2.parent is n1
    assert n2.action == "DOWN"
    assert n2.path_cost == 4.0
    assert n2.depth == 2

    steps = n2.reconstruct_steps()
    assert steps == (
        SearchStep(GridPosition(0, 0), None, 0.0),
        SearchStep(GridPosition(0, 1), "RIGHT", 1.5),
        SearchStep(GridPosition(1, 1), "DOWN", 2.5),
    )


def test_search_node_comparison_hash_and_repr() -> None:
    a: SearchNode[GridPosition, str] = SearchNode(
        GridPosition(1, 1), path_cost=2.0, depth=2
    )
    b: SearchNode[GridPosition, str] = SearchNode(
        GridPosition(1, 1), path_cost=2.0, depth=2
    )
    c: SearchNode[GridPosition, str] = SearchNode(
        GridPosition(2, 2), path_cost=5.0, depth=3
    )

    assert a == b
    assert hash(a) == hash(b)
    assert a < c
    assert a != "not-a-node"
    assert "SearchNode(" in repr(a)


def test_base_result_cannot_instantiate_directly() -> None:
    with pytest.raises(TypeError):
        BaseResult("BFS", True, 1, 0.01)  # type: ignore[abstract]


def test_search_result_container_and_to_dict() -> None:
    steps = (
        SearchStep(GridPosition(0, 0), None, 0.0),
        SearchStep(GridPosition(0, 1), "RIGHT", 1.0),
    )
    res = SearchResult(
        algorithm_name="BFS",
        success=True,
        nodes_expanded=5,
        elapsed_time=0.002,
        steps=steps,
        total_cost=1.0,
        explored_trace=(GridPosition(0, 0), GridPosition(0, 1)),
    )

    assert len(res) == 2
    assert list(res) == list(steps)
    assert GridPosition(0, 1) in res
    assert GridPosition(9, 9) not in res

    data = res.to_dict()
    assert data["algorithm_name"] == "BFS"
    assert data["total_cost"] == 1.0
    assert len(data["steps"]) == 2  # type: ignore[arg-type]


def test_optimization_and_game_results_to_dict() -> None:
    opt = OptimizationResult(
        algorithm_name="HillClimbing",
        success=True,
        nodes_expanded=20,
        elapsed_time=0.01,
        best_state=(0, 1, 2),
        best_cost=12.5,
        cost_history=(20.0, 15.0, 12.5),
    )
    game = GameSearchResult(
        algorithm_name="AlphaBeta",
        success=True,
        nodes_expanded=14,
        elapsed_time=0.003,
        best_action=4,
        utility_value=1.0,
    )

    assert opt.to_dict()["best_cost"] == 12.5
    assert opt.to_dict()["cost_history"] == [20.0, 15.0, 12.5]
    assert game.to_dict()["best_action"] == 4
    assert game.to_dict()["utility_value"] == 1.0