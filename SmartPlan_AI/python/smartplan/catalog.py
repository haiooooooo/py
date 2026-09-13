from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True, slots=True)
class Course:
    code: str
    name: str
    credits: int
    difficulty: int
    weekly_sessions: int
    prerequisites: tuple[str, ...] = ()


def load_catalog(path: str | Path) -> dict[str, Course]:
    """Load the demonstrator curriculum from a UTF-8 CSV file."""
    catalog: dict[str, Course] = {}
    with Path(path).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            prereqs = tuple(
                item.strip()
                for item in row["prerequisites"].split("|")
                if item.strip()
            )
            course = Course(
                code=row["code"].strip(),
                name=row["name"].strip(),
                credits=int(row["credits"]),
                difficulty=int(row["difficulty"]),
                weekly_sessions=int(row["weekly_sessions"]),
                prerequisites=prereqs,
            )
            if course.code in catalog:
                raise ValueError(f"Duplicate course code: {course.code}")
            catalog[course.code] = course

    unknown = {
        prereq
        for course in catalog.values()
        for prereq in course.prerequisites
        if prereq not in catalog
    }
    if unknown:
        raise ValueError(f"Unknown prerequisite codes: {sorted(unknown)}")
    return catalog


def validate_completed(catalog: dict[str, Course], completed: Iterable[str]) -> set[str]:
    completed_set = set(completed)
    unknown = completed_set.difference(catalog)
    if unknown:
        raise ValueError(f"Unknown completed course codes: {sorted(unknown)}")
    return completed_set
