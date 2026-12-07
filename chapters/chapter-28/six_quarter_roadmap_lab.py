"""Chapter 28 Lab: Six-quarter Harrowgate Scoreboard trajectory and staged tranche release gate."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class QuarterSnapshot:
    quarter: str
    median_lead_time_h: float
    cfr_pct: float
    review_queue_h: float
    realised_net_usd_k: float
    open_gate_refusals: int


def evaluate_tranche_release(history: list[QuarterSnapshot], max_cfr_pct: float = 12.0) -> dict[str, object]:
    """Release next multiyear capital tranche only if reliability stays bounded and value is realised."""
    latest = history[-1]
    admitted = (latest.cfr_pct <= max_cfr_pct) and (latest.realised_net_usd_k > 0) and (latest.open_gate_refusals == 0)
    return {
        "quarters_tracked": len(history),
        "latest_quarter": latest.quarter,
        "lead_time_delta_h": round(latest.median_lead_time_h - history[0].median_lead_time_h, 1),
        "cfr_delta_pp": round(latest.cfr_pct - history[0].cfr_pct, 1),
        "next_tranche_admitted": admitted,
    }


def run_reference_scenario() -> dict[str, object]:
    series = [
        QuarterSnapshot("Q1", 48.0, 22.0, 19.5, -240.0, 2),
        QuarterSnapshot("Q2", 45.0, 18.0, 14.0, -160.0, 1),
        QuarterSnapshot("Q3", 41.0, 15.5, 11.5, -45.0, 1),  # Month-7 & Month-9 autopsies
        QuarterSnapshot("Q4", 36.0, 11.2, 9.0, 95.0, 0),
        QuarterSnapshot("Q5", 33.5, 9.8, 8.2, 210.0, 0),
        QuarterSnapshot("Q6", 31.0, 8.9, 7.5, 340.0, 0),
    ]
    return evaluate_tranche_release(series)


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
