from __future__ import annotations

from typing import Protocol


class Heuristic[S, P](Protocol):
    def __call__(self, state: S, problem: P) -> float: ...
