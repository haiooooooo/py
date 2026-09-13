from __future__ import annotations

from dataclasses import dataclass

from .astar import PathPlan, astar_learning_path
from .bayes import RiskAssessment, assess_risk
from .catalog import Course


@dataclass(frozen=True, slots=True)
class AgentDecision:
    risk: RiskAssessment
    learning_path: PathPlan | None
    next_action: str


class AdvisorAgent:
    """Model-based advisor using explicit action-priority rules."""

    def __init__(self, catalog: dict[str, Course]) -> None:
        self.catalog = catalog

    def decide(
        self,
        *,
        attendance_rate: float,
        sleep_hours: float,
        missed_assignments: int,
        credits: int,
        completed: set[str] | None = None,
        target: str | None = None,
    ) -> AgentDecision:
        risk = assess_risk(
            attendance_rate=attendance_rate,
            sleep_hours=sleep_hours,
            missed_assignments=missed_assignments,
            credits=credits,
        )
        path = None
        if target:
            path = astar_learning_path(self.catalog, completed or set(), target)

        if risk.level == "Cao":
            next_action = risk.recommendations[0]
        elif path and path.ordered_courses:
            first = self.catalog[path.ordered_courses[0]]
            next_action = f"Ưu tiên học {first.code} - {first.name}."
        else:
            next_action = "Duy trì kế hoạch và đánh giá lại sau một tuần."
        return AgentDecision(risk=risk, learning_path=path, next_action=next_action)
