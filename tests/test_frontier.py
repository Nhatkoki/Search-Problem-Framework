import pytest

from search_framework.algorithms.frontier import (
    FIFOFrontier,
    Frontier,
    LIFOFrontier,
    PriorityFrontier,
)
from search_framework.core.models import SearchNode


def _push_and_pop_through_protocol(
    frontier: Frontier[str, str], node: SearchNode[str, str]
) -> SearchNode[str, str]:
    """
    Helper function using the Frontier protocol without checking concrete types.

    Args:
        frontier (Frontier[str, str]): any object implementing Frontier protocol
        node (SearchNode[str, str]): search node to push and pop

    Returns:
        popped_node (SearchNode[str, str]): node popped from the frontier

    """
    frontier.push(node)
    popped_node = frontier.pop()
    return popped_node


def test_fifo_frontier_order_len_and_bool() -> None:
    """
    Verify FIFOFrontier pops nodes in First-In, First-Out order and tracks size.

    Args:
        None

    Returns:
        None

    """
    frontier: FIFOFrontier[str, str] = FIFOFrontier()

    assert len(frontier) == 0
    assert bool(frontier) is False

    node_a: SearchNode[str, str] = SearchNode(state="A", path_cost=1.0, depth=0)
    node_b: SearchNode[str, str] = SearchNode(state="B", path_cost=2.0, depth=1)
    node_c: SearchNode[str, str] = SearchNode(state="C", path_cost=3.0, depth=2)

    frontier.push(node_a)
    frontier.push(node_b)
    frontier.push(node_c)

    assert len(frontier) == 3
    assert bool(frontier) is True

    assert frontier.pop() == node_a
    assert frontier.pop() == node_b
    assert frontier.pop() == node_c

    assert len(frontier) == 0
    assert bool(frontier) is False


def test_lifo_frontier_order_len_and_bool() -> None:
    """
    Verify LIFOFrontier pops nodes in Last-In, First-Out order and tracks size.

    Args:
        None

    Returns:
        None

    """
    frontier: LIFOFrontier[str, str] = LIFOFrontier()

    assert len(frontier) == 0
    assert bool(frontier) is False

    node_a: SearchNode[str, str] = SearchNode(state="A", path_cost=1.0, depth=0)
    node_b: SearchNode[str, str] = SearchNode(state="B", path_cost=2.0, depth=1)
    node_c: SearchNode[str, str] = SearchNode(state="C", path_cost=3.0, depth=2)

    frontier.push(node_a)
    frontier.push(node_b)
    frontier.push(node_c)

    assert len(frontier) == 3
    assert bool(frontier) is True

    assert frontier.pop() == node_c
    assert frontier.pop() == node_b
    assert frontier.pop() == node_a

    assert len(frontier) == 0
    assert bool(frontier) is False


def test_priority_frontier_orders_by_key_fn() -> None:
    """
    Verify PriorityFrontier pops nodes ordered by the provided key_fn.

    Args:
        None

    Returns:
        None

    """
    cost_frontier: PriorityFrontier[str, str] = PriorityFrontier(
        key_fn=lambda node: node.path_cost
    )

    assert len(cost_frontier) == 0
    assert bool(cost_frontier) is False

    node_high: SearchNode[str, str] = SearchNode(state="H", path_cost=5.0, depth=1)
    node_low: SearchNode[str, str] = SearchNode(state="L", path_cost=1.5, depth=3)
    node_mid: SearchNode[str, str] = SearchNode(state="M", path_cost=3.0, depth=2)

    cost_frontier.push(node_high)
    cost_frontier.push(node_low)
    cost_frontier.push(node_mid)

    assert len(cost_frontier) == 3
    assert bool(cost_frontier) is True

    assert cost_frontier.pop() == node_low
    assert cost_frontier.pop() == node_mid
    assert cost_frontier.pop() == node_high

    assert len(cost_frontier) == 0
    assert bool(cost_frontier) is False

    depth_frontier: PriorityFrontier[str, str] = PriorityFrontier(
        key_fn=lambda node: float(node.depth)
    )
    depth_frontier.push(node_low)
    depth_frontier.push(node_mid)
    depth_frontier.push(node_high)

    assert depth_frontier.pop() == node_high
    assert depth_frontier.pop() == node_mid
    assert depth_frontier.pop() == node_low


def test_priority_frontier_tie_break_preserves_insertion_order() -> None:
    """
    Verify PriorityFrontier breaks equal-priority ties using FIFO insertion order.

    Args:
        None

    Returns:
        None

    """
    frontier: PriorityFrontier[str, str] = PriorityFrontier(
        key_fn=lambda node: node.path_cost
    )

    node_first: SearchNode[str, str] = SearchNode(state="first", path_cost=2.0, depth=1)
    node_second: SearchNode[str, str] = SearchNode(
        state="second", path_cost=2.0, depth=1
    )
    node_third: SearchNode[str, str] = SearchNode(state="third", path_cost=2.0, depth=1)
    node_urgent: SearchNode[str, str] = SearchNode(
        state="urgent", path_cost=1.0, depth=2
    )

    frontier.push(node_first)
    frontier.push(node_second)
    frontier.push(node_urgent)
    frontier.push(node_third)

    assert frontier.pop() == node_urgent
    assert frontier.pop() == node_first
    assert frontier.pop() == node_second
    assert frontier.pop() == node_third


@pytest.mark.parametrize(
    "frontier",
    [
        FIFOFrontier[str, str](),
        LIFOFrontier[str, str](),
        PriorityFrontier[str, str](key_fn=lambda node: node.path_cost),
    ],
)
def test_pop_empty_frontier_raises_index_error(frontier: Frontier[str, str]) -> None:
    """
    Verify popping from any empty frontier raises IndexError.

    Args:
        frontier (Frontier[str, str]): empty frontier implementation to test

    Returns:
        None

    """
    with pytest.raises(IndexError):
        frontier.pop()


def test_concrete_frontiers_satisfy_frontier_protocol() -> None:
    """
    Verify FIFO, LIFO, and PriorityFrontier satisfy the Frontier protocol.

    Args:
        None

    Returns:
        None

    """
    node: SearchNode[str, str] = SearchNode(state="S", path_cost=0.0, depth=0)
    frontiers: list[Frontier[str, str]] = [
        FIFOFrontier(),
        LIFOFrontier(),
        PriorityFrontier(key_fn=lambda item: item.path_cost),
    ]

    for frontier in frontiers:
        result = _push_and_pop_through_protocol(frontier, node)
        assert result == node
        assert len(frontier) == 0
        assert bool(frontier) is False
