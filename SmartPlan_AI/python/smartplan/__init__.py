"""SmartPlan AI core algorithms.

The package intentionally keeps the search, CSP and Bayesian inference
implementations readable so they can be explained during a course defense.
"""

from .agent import AdvisorAgent
from .astar import PathPlan, astar_learning_path
from .bayes import RiskAssessment, assess_risk
from .catalog import Course, load_catalog
from .csp import ScheduleResult, build_study_schedule

__all__ = [
    "AdvisorAgent",
    "Course",
    "PathPlan",
    "RiskAssessment",
    "ScheduleResult",
    "assess_risk",
    "astar_learning_path",
    "build_study_schedule",
    "load_catalog",
]
