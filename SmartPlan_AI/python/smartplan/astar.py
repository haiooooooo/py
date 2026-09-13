from __future__ import annotations

import heapq
from dataclasses import dataclass
from itertools import count

from .catalog import Course, validate_completed


@dataclass(frozen=True, slots=True)
class PathPlan:
    target: str
    ordered_courses: tuple[str, ...]
    total_cost: int
    expanded_states: int
    required_courses: tuple[str, ...]


def _required_closure(catalog: dict[str, Course], target: str, completed: set[str] | None = None) -> set[str]:
    completed = completed or set()
    required: set[str] = set()
    visiting: set[str] = set()

    def visit(code: str) -> None:
        if code in completed:
            return
        if code in visiting:
            raise ValueError(f"Prerequisite cycle detected at {code}")
        if code in required:
            return
        visiting.add(code)
        for prereq in catalog[code].prerequisites:
            visit(prereq)
        visiting.remove(code)
        required.add(code)

    visit(target)
    return required


def astar_learning_path(
    catalog: dict[str, Course], completed: set[str] | list[str] | tuple[str, ...], target: str
) -> PathPlan:
    """Find a valid minimum-course learning path with A*.

    State: the set of completed courses. Action: complete one currently
    eligible course. Each action costs one. The heuristic counts remaining
    required courses, which is admissible and consistent for this formulation.
    """
    if target not in catalog:
        raise ValueError(f"Unknown target course: {target}")
    completed_set = validate_completed(catalog, completed)
    required = _required_closure(catalog, target, completed_set)

    if target in completed_set:
        return PathPlan(target, (), 0, 0, tuple(sorted(required)))

    start = frozenset(completed_set)
    serial = count()
    frontier: list[tuple[int, int, int, frozenset[str], tuple[str, ...]]] = []

    def heuristic(state: frozenset[str]) -> int:
        return len(required.difference(state))

    heapq.heappush(frontier, (heuristic(start), 0, next(serial), start, ()))
    best_cost: dict[frozenset[str], int] = {start: 0}
    expanded = 0

    while frontier:
        _, cost_so_far, _, state, path = heapq.heappop(frontier)
        if cost_so_far != best_cost.get(state):
            continue
        if target in state:
            return PathPlan(
                target=target,
                ordered_courses=path,
                total_cost=cost_so_far,
                expanded_states=expanded,
                required_courses=tuple(sorted(required)),
            )

        expanded += 1
        eligible = [
            code
            for code in required.difference(state)
            if set(catalog[code].prerequisites).issubset(state)
        ]
        eligible.sort(key=lambda code: (catalog[code].difficulty, code))

        for code in eligible:
            next_state = frozenset((*state, code))
            next_cost = cost_so_far + 1
            if next_cost >= best_cost.get(next_state, 10**9):
                continue
            best_cost[next_state] = next_cost
            heapq.heappush(
                frontier,
                (
                    next_cost + heuristic(next_state),
                    next_cost,
                    next(serial),
                    next_state,
                    (*path, code),
                ),
            )

    raise ValueError(f"No prerequisite-respecting path reaches {target}")
