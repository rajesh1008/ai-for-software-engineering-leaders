"""Chapter 10 Lab: Shadow-mode weekly drift detection, evaluator calibration (ECE) and Production gate exit criteria."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class ShadowWeekRecord:
    week: int
    total_cases: int
    human_agree_count: int
    false_pass_count: int
    abstained_count: int
    p95_latency_ms: int


@dataclass(frozen=True)
class CalibrationBin:
    mean_confidence: float
    empirical_accuracy: float
    count: int


@dataclass(frozen=True)
class ExitCriteria:
    min_weeks: int = 8
    min_agreement_rate: float = 0.88
    max_false_pass_rate: float = 0.02
    max_ece: float = 0.05
    max_p95_latency_ms: int = 2500


def expected_calibration_error(bins: Iterable[CalibrationBin]) -> float | None:
    """Compute weighted Expected Calibration Error (ECE); return None on empty input."""
    blist = [b for b in bins if b.count > 0]
    total = sum(b.count for b in blist)
    if total == 0:
        return None
    ece = sum((b.count / total) * abs(b.mean_confidence - b.empirical_accuracy) for b in blist)
    return round(ece, 4)


def evaluate_shadow_exit(
    weeks: list[ShadowWeekRecord],
    calibration_bins: list[CalibrationBin],
    criteria: ExitCriteria = ExitCriteria(),
) -> dict[str, object]:
    """Audit weekly shadow trajectory; refuse Production gate if drift occurs in late weeks."""
    if len(weeks) < criteria.min_weeks:
        return {"admitted": False, "reasons": [f"INSUFFICIENT_WEEKS:{len(weeks)}<{criteria.min_weeks}"], "drift_weeks": []}

    drift_weeks: list[int] = []
    reasons: list[str] = []
    for w in weeks:
        if w.total_cases <= 0:
            drift_weeks.append(w.week)
            continue
        agree = w.human_agree_count / w.total_cases
        fp = w.false_pass_count / w.total_cases
        if agree < criteria.min_agreement_rate or fp > criteria.max_false_pass_rate or w.p95_latency_ms > criteria.max_p95_latency_ms:
            drift_weeks.append(w.week)

    ece = expected_calibration_error(calibration_bins)
    if ece is None or ece > criteria.max_ece:
        reasons.append(f"CALIBRATION_ECE_EXCEEDED:{ece}")
    if drift_weeks:
        reasons.append(f"SHADOW_DRIFT_IN_WEEKS:{drift_weeks}")

    return {
        "admitted": len(reasons) == 0,
        "reasons": reasons,
        "drift_weeks": drift_weeks,
        "ece": ece,
        "weeks_evaluated": len(weeks),
    }


def run_reference_scenario() -> dict[str, object]:
    # Harrowgate 12-week shadow fixture: weeks 1-9 pass cleanly; week 10 schema shift causes silent drift!
    weeks = [
        ShadowWeekRecord(w, 100, 92 if w < 10 else 81, 1 if w < 10 else 5, 6, 1450 if w < 10 else 2800)
        for w in range(1, 13)
    ]
    bins = [
        CalibrationBin(0.95, 0.84, 50),
        CalibrationBin(0.80, 0.78, 30),
        CalibrationBin(0.60, 0.58, 20),
    ]
    return evaluate_shadow_exit(weeks, bins)


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
