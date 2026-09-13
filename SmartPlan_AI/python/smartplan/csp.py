from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Iterable


DAY_ORDER = {day: index for index, day in enumerate(("T2", "T3", "T4", "T5", "T6", "T7"))}
TIME_ORDER = {time: index for index, time in enumerate(("07:30", "09:30", "14:00", "16:00", "19:00"))}


@dataclass(frozen=True, slots=True)
class StudyRequest:
    course_code: str
    sessions: int
    difficulty: int = 3


@dataclass(frozen=True, slots=True)
class ScheduleItem:
    course_code: str
    session_number: int
    day: str
    time: str


@dataclass(frozen=True, slots=True)
class ScheduleResult:
    items: tuple[ScheduleItem, ...]
    preference_score: int
    explored_nodes: int


def _parse_slot(slot: str) -> tuple[str, str]:
    try:
        day, time = slot.split("@", maxsplit=1)
    except ValueError as exc:
        raise ValueError(f"Invalid slot format: {slot!r}; expected DAY@HH:MM") from exc
    if day not in DAY_ORDER or time not in TIME_ORDER:
        raise ValueError(f"Unsupported slot: {slot}")
    return day, time


def build_study_schedule(
    requests: Iterable[StudyRequest],
    available_slots: Iterable[str],
    *,
    preferred_period: str = "evening",
    max_sessions_per_day: int = 2,
) -> ScheduleResult:
    """Solve a weekly self-study timetable as a CSP with forward checking."""
    request_list = [request for request in requests if request.sessions > 0]
    if not request_list:
        return ScheduleResult((), 0, 0)
    if len({request.course_code for request in request_list}) != len(request_list):
        raise ValueError("Each course may appear only once in requests")
    if max_sessions_per_day < 1:
        raise ValueError("max_sessions_per_day must be positive")

    parsed_slots = sorted(
        {_parse_slot(slot) for slot in available_slots},
        key=lambda slot: (DAY_ORDER[slot[0]], TIME_ORDER[slot[1]]),
    )
    required_count = sum(request.sessions for request in request_list)
    if len(parsed_slots) < required_count:
        raise ValueError("Not enough available slots for all requested sessions")

    slots_per_day = Counter(day for day, _ in parsed_slots)
    capacity = sum(min(count, max_sessions_per_day) for count in slots_per_day.values())
    if required_count > capacity:
        raise ValueError("Available days cannot hold all sessions under the daily limit")
    if any(request.sessions > len(slots_per_day) for request in request_list):
        raise ValueError("A course needs more distinct days than are available")

    variables: list[tuple[str, int, int]] = []
    for request in sorted(request_list, key=lambda item: (-item.difficulty, -item.sessions, item.course_code)):
        for session_number in range(1, request.sessions + 1):
            variables.append((request.course_code, session_number, request.difficulty))

    def slot_score(slot: tuple[str, str], difficulty: int) -> int:
        _, time = slot
        period_bonus = {
            "morning": time in {"07:30", "09:30"},
            "afternoon": time in {"14:00", "16:00"},
            "evening": time == "19:00",
        }.get(preferred_period, False)
        early_bonus = difficulty >= 4 and time in {"07:30", "09:30"}
        return (4 if period_bonus else 0) + (2 if early_bonus else 0)

    domains = {
        (code, number): sorted(
            parsed_slots,
            key=lambda slot: (
                -slot_score(slot, difficulty),
                DAY_ORDER[slot[0]],
                TIME_ORDER[slot[1]],
            ),
        )
        for code, number, difficulty in variables
    }
    difficulty_lookup = {(code, number): difficulty for code, number, difficulty in variables}

    assignments: dict[tuple[str, int], tuple[str, str]] = {}
    used_slots: set[tuple[str, str]] = set()
    day_counts: Counter[str] = Counter()
    course_days: defaultdict[str, set[str]] = defaultdict(set)
    explored = 0

    def allowed(variable: tuple[str, int], slot: tuple[str, str]) -> bool:
        code, _ = variable
        day, _ = slot
        return (
            slot not in used_slots
            and day_counts[day] < max_sessions_per_day
            and day not in course_days[code]
        )

    def remaining_domain(variable: tuple[str, int]) -> list[tuple[str, str]]:
        return [slot for slot in domains[variable] if allowed(variable, slot)]

    def search() -> bool:
        nonlocal explored
        explored += 1
        if len(assignments) == len(variables):
            return True

        unassigned = [(code, number) for code, number, _ in variables if (code, number) not in assignments]
        domain_pairs = [(remaining_domain(variable), variable) for variable in unassigned]
        if any(not domain for domain, _ in domain_pairs):
            return False
        # MRV, then prioritize difficult courses.
        domain, variable = min(
            domain_pairs,
            key=lambda pair: (len(pair[0]), -difficulty_lookup[pair[1]], pair[1]),
        )

        code, _ = variable
        for slot in domain:
            day, _ = slot
            assignments[variable] = slot
            used_slots.add(slot)
            day_counts[day] += 1
            course_days[code].add(day)

            if search():
                return True

            del assignments[variable]
            used_slots.remove(slot)
            day_counts[day] -= 1
            course_days[code].remove(day)
        return False

    if not search():
        raise ValueError("No feasible schedule satisfies all hard constraints")

    items = tuple(
        sorted(
            (
                ScheduleItem(code, number, assignments[(code, number)][0], assignments[(code, number)][1])
                for code, number, _ in variables
            ),
            key=lambda item: (DAY_ORDER[item.day], TIME_ORDER[item.time], item.course_code),
        )
    )
    score = sum(
        slot_score((item.day, item.time), difficulty_lookup[(item.course_code, item.session_number)])
        for item in items
    )
    return ScheduleResult(items, score, explored)
