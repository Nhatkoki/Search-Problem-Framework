import heapq
from collections import deque
from collections.abc import Callable
from typing import Protocol

from search_framework.core.models import SearchNode


class Frontier[S, A](Protocol):
    """Protocol for Abstract Data Types frontiers."""

    def push(self, node: SearchNode[S, A]) -> None:
        """Method for pushing a SearchNode object into Frontier object."""
        ...

    def pop(self) -> SearchNode[S, A]:
        """Method for popping the next SearchNode object of the Frontier object."""
        ...

    def __len__(self) -> int:
        """Return how many elements are in the Frontier object."""
        ...

    def __bool__(self) -> bool:
        """Return True if Frontier object is not empty, False otherwise."""
        ...


class FIFOFrontier[S, A]:
    """Class for first-in-first-out data type similar to queues."""

    def __init__(self) -> None:
        self._queue: deque[SearchNode[S, A]] = deque()

    def push(self, node: SearchNode[S, A]) -> None:
        """
        Method for pushing a SearchNode object into FIFOFrontier object.
        
        Args:
            node (SearchNode): SearchNode object to go into the FIFOFrontier object

        Returns:
            None

        """
        self._queue.append(node)

    def pop(self) -> SearchNode[S, A]:
        """
        Method for popping the next SearchNode object of the FIFOFrontier object.

        Args:
            None

        Returns:
            node (SearchNode): the next SearchNode object in the FIFOFrontier object

        """
        node = self._queue.popleft()
        return node

    def __len__(self) -> int:
        """
        Return how many elements are in the FIFOFrontier object.
        
        Args:
            None

        Returns:
            count (int): number of elements in the object

        """
        return len(self._queue)

    def __bool__(self) -> bool:
        """
        Return True if FIFOFrontier object is not empty, False otherwise.

        Args:
            None

        Returns:
            containing (bool): whether the object is having element(s)

        """
        return len(self._queue) != 0


class LIFOFrontier[S, A]:
    """Class for last-in-first-out data type similar to stacks."""

    def __init__(self) -> None:
        self._stack: list[SearchNode[S, A]] = []

    def push(self, node: SearchNode[S, A]) -> None:
        """
        Method for pushing a SearchNode object into LIFOFrontier object.
        
        Args:
            node (SearchNode): SearchNode object to go into the LIFOFrontier object

        Returns:
            None

        """
        self._stack.append(node)

    def pop(self) -> SearchNode[S, A]:
        """
        Method for popping the next SearchNode object of the LIFOFrontier object.

        Args:
            None

        Returns:
            node (SearchNode): the next SearchNode object in the LIFOFrontier object

        """
        node = self._stack.pop()
        return node

    def __len__(self) -> int:
        """
        Return how many elements are in the LIFOFrontier object.
        
        Args:
            None

        Returns:
            count (int): number of elements in the object

        """
        return len(self._stack)

    def __bool__(self) -> bool:
        """
        Return True if LIFOFrontier object is not empty, False otherwise.

        Args:
            None

        Returns:
            containing (bool): whether the object is having element(s)

        """
        return len(self._stack) != 0


class PriorityFrontier[S, A]:
    """Class for data type similar to priority queues."""

    def __init__(self, key_fn: Callable[[SearchNode[S, A]], float]) -> None:
        self._heap: list[tuple[float, int, SearchNode[S, A]]] = []
        self._counter = 0
        self._key_fn = key_fn

    def push(self, node: SearchNode[S, A]) -> None:
        """
        Method for pushing a SearchNode object into PriorityFrontier object.
        
        Args:
            node (SearchNode): SearchNode object to go into the PriorityFrontier object

        Returns:
            None

        """
        priority = self._key_fn(node)
        heapq.heappush(self._heap, (priority, self._counter, node))
        self._counter += 1

    def pop(self) -> SearchNode[S, A]:
        """
        Method for popping the next SearchNode object of the PriorityFrontier object.

        Args:
            None

        Returns:
            node (SearchNode): the next SearchNode object in the PriorityFrontier object

        """
        node = heapq.heappop(self._heap)[2]
        return node

    def __len__(self) -> int:
        """
        Return how many elements are in the PriorityFrontier object.
        
        Args:
            None

        Returns:
            count (int): number of elements in the object

        """
        return len(self._heap)

    def __bool__(self) -> bool:
        """
        Return True if PriorityFrontier object is not empty, False otherwise.

        Args:
            None

        Returns:
            containing (bool): whether the object is having element(s)

        """
        return len(self._heap) != 0