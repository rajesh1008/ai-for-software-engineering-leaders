"""Chapter 20 Lab: Idempotency keys, compare-and-swap (CAS) fencing tokens, stale-approval rejection and saga compensation."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class EffectRecord:
    effect_id: str
    version: int
    status: str  # "PROPOSED", "APPROVED", "EXECUTED", "COMPENSATED"
    idempotency_key: str


class DurableEffectStore:
    def __init__(self) -> None:
        self._records: dict[str, EffectRecord] = {}
        self._seen_keys: set[str] = set()

    def register(self, effect_id: str, key: str) -> EffectRecord:
        if key in self._seen_keys:
            return self._records[effect_id]
        rec = EffectRecord(effect_id, version=1, status="PROPOSED", idempotency_key=key)
        self._records[effect_id] = rec
        self._seen_keys.add(key)
        return rec

    def transition_cas(self, effect_id: str, expected_version: int, new_status: str) -> tuple[bool, str]:
        """Optimistic concurrency control via compare-and-swap fencing version."""
        rec = self._records.get(effect_id)
        if not rec:
            return False, "NOT_FOUND"
        if rec.version != expected_version:
            return False, f"STALE_FENCING_TOKEN:{expected_version}!={rec.version}"
        rec.version += 1
        rec.status = new_status
        return True, f"TRANSITIONED:{new_status}@v{rec.version}"


def run_reference_scenario() -> dict[str, object]:
    st = DurableEffectStore()
    r = st.register("EFF-42", "idem-42")
    ok1, m1 = st.transition_cas("EFF-42", expected_version=1, new_status="APPROVED")
    stale_ok, stale_msg = st.transition_cas("EFF-42", expected_version=1, new_status="EXECUTED")
    ok2, m2 = st.transition_cas("EFF-42", expected_version=2, new_status="COMPENSATED")
    return {"initial_v": r.version, "approve": (ok1, m1), "stale_rejected": (stale_ok, stale_msg), "compensated": (ok2, m2)}


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
