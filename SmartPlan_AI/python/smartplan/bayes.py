from __future__ import annotations

from dataclasses import dataclass


STRESS_CPT: dict[tuple[bool, bool], float] = {
    (False, False): 0.10,
    (False, True): 0.42,
    (True, False): 0.48,
    (True, True): 0.82,
}

RISK_CPT: dict[tuple[bool, bool, bool], float] = {
    (False, False, False): 0.04,
    (False, False, True): 0.52,
    (False, True, False): 0.45,
    (False, True, True): 0.82,
    (True, False, False): 0.32,
    (True, False, True): 0.72,
    (True, True, False): 0.70,
    (True, True, True): 0.93,
}


@dataclass(frozen=True, slots=True)
class RiskAssessment:
    probability: float
    level: str
    evidence: dict[str, bool]
    contributions: dict[str, float]
    recommendations: tuple[str, ...]


def _posterior(
    workload_high: bool, sleep_low: bool, attendance_low: bool, missed_high: bool
) -> float:
    """Exact inference by marginalizing the hidden Stress node."""
    p_stress = STRESS_CPT[(workload_high, sleep_low)]
    p_risk_if_stress = RISK_CPT[(True, attendance_low, missed_high)]
    p_risk_if_calm = RISK_CPT[(False, attendance_low, missed_high)]
    return p_stress * p_risk_if_stress + (1.0 - p_stress) * p_risk_if_calm


def assess_risk(
    *, attendance_rate: float, sleep_hours: float, missed_assignments: int, credits: int
) -> RiskAssessment:
    if not 0 <= attendance_rate <= 1:
        raise ValueError("attendance_rate must be between 0 and 1")
    if not 0 <= sleep_hours <= 24:
        raise ValueError("sleep_hours must be between 0 and 24")
    if missed_assignments < 0 or credits < 0:
        raise ValueError("missed_assignments and credits must be non-negative")

    evidence = {
        "workload_high": credits >= 20,
        "sleep_low": sleep_hours < 6.5,
        "attendance_low": attendance_rate < 0.80,
        "missed_high": missed_assignments >= 2,
    }
    probability = _posterior(**evidence)

    contributions: dict[str, float] = {}
    for cause, active in evidence.items():
        if not active:
            contributions[cause] = 0.0
            continue
        counterfactual = dict(evidence)
        counterfactual[cause] = False
        contributions[cause] = max(0.0, probability - _posterior(**counterfactual))

    if probability < 0.30:
        level = "Thấp"
    elif probability < 0.60:
        level = "Trung bình"
    else:
        level = "Cao"

    recommendation_map = {
        "attendance_low": "Nâng tỷ lệ chuyên cần lên tối thiểu 80% trong 2 tuần tới.",
        "missed_high": "Chia bài tập thành mốc nhỏ và chốt hai phiên xử lý bài tồn.",
        "workload_high": "Giảm tải hoặc trao đổi cố vấn khi học từ 20 tín chỉ trở lên.",
        "sleep_low": "Bảo vệ khung ngủ trung bình ít nhất 6,5 giờ mỗi đêm.",
    }
    ranked = sorted(contributions, key=contributions.get, reverse=True)
    recommendations = tuple(
        recommendation_map[key] for key in ranked if contributions[key] > 0
    )
    if not recommendations:
        recommendations = ("Duy trì nhịp học hiện tại và đánh giá lại mỗi tuần.",)

    return RiskAssessment(
        probability=probability,
        level=level,
        evidence=evidence,
        contributions=contributions,
        recommendations=recommendations,
    )
