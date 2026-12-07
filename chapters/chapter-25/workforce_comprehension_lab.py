"""Chapter 25 Lab: Engineering comprehension auditing, apprentice rotation balance and bus-factor succession risk."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class ModuleSuccession:
    module: str
    senior_keepers: int
    apprentices_in_rotation: int
    unassisted_comprehension_pass_rate: float


def assess_succession_health(modules: list[ModuleSuccession]) -> dict[str, object]:
    """Detect bus-factor concentration and hollow comprehension when AI writes code juniors cannot explain."""
    at_risk = []
    for m in modules:
        flags = []
        if m.senior_keepers < 2:
            flags.append("SINGLE_POINT_BUS_FACTOR")
        if m.apprentices_in_rotation < 1:
            flags.append("NO_APPRENTICE_SUCCESSION")
        if m.unassisted_comprehension_pass_rate < 0.75:
            flags.append("COMPREHENSION_EROSION")
        if flags:
            at_risk.append({"module": m.module, "flags": flags})
    return {"modules_checked": len(modules), "at_risk": at_risk, "healthy": len(at_risk) == 0}


def run_reference_scenario() -> dict[str, object]:
    mods = [
        ModuleSuccession("payments-rounding", senior_keepers=1, apprentices_in_rotation=0, unassisted_comprehension_pass_rate=0.55),
        ModuleSuccession("checkout-api", senior_keepers=3, apprentices_in_rotation=2, unassisted_comprehension_pass_rate=0.88),
    ]
    return assess_succession_health(mods)


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
