"""Synthetic diagnostic gate. No external access or authorisation of effects."""
from copy import deepcopy
import json

ARCS = {"intelligence", "review", "modernisation", "assistant"}
CONDITIONS = {
    "intelligence": {"inventory", "revisions", "scope"},
    "review": {"ownership", "run_link"},
    "modernisation": {"reference_input", "configuration"},
    "assistant": {"permissions", "freshness"},
}
STATUSES = {"checked", "unverified", "conflict", "missing"}


def evaluate(pack, evidence):
    if pack.get("production_authority") is not False:
        raise ValueError("diagnostic cannot grant production authority")
    rows = pack["arcs"]
    if len(rows) != len(ARCS) or {r["arc"] for r in rows} != ARCS:
        raise ValueError("invalid arc inventory")
    output = {}
    for row in rows:
        arc = row["arc"]
        for field in ("unit", "denominator", "comparator", "mechanism", "owner"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f"missing contract: {field}")
        conditions = row["conditions"]
        if len(conditions) != len(CONDITIONS[arc]) or {c["name"] for c in conditions} != CONDITIONS[arc]:
            raise ValueError("invalid condition inventory")
        blockers = []
        for c in conditions:
            if c["status"] not in STATUSES:
                raise ValueError("unknown status")
            if c["status"] == "checked":
                ref = evidence.get(c.get("evidence_id"))
                if not ref or ref != (arc, c["name"], c.get("revision")):
                    raise ValueError("wrong or missing evidence binding")
            else:
                blockers.append({"name": c["name"], "status": c["status"]})
        output[arc] = {"disposition": "restricted-investigation-ready" if not blockers else "defer-or-restrict", "blockers": blockers, "production_authority": False}
    return output


def fixture():
    evidence = {}
    rows = []
    for arc, names in CONDITIONS.items():
        conditions = []
        for name in sorted(names):
            key = f"{arc}:{name}"
            evidence[key] = (arc, name, 2)
            status = "checked" if arc == "intelligence" else "conflict" if name == "ownership" else "missing" if name == "reference_input" else "unverified"
            conditions.append(dict(name=name, status=status, evidence_id=key, revision=2))
        rows.append(dict(arc=arc, unit={"intelligence":"change chain","review":"pinned proposal","modernisation":"reference scenario","assistant":"question-identity-time"}[arc], denominator="declared eligible inventory", comparator="existing authorised manual process", mechanism="reduce constrained verification effort", owner=f"{arc} decision owner", conditions=conditions))
    return {"production_authority": False, "arcs": rows}, evidence


if __name__ == "__main__":
    p, e = fixture()
    print(json.dumps(evaluate(p, e), indent=2))
