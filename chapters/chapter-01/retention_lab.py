"""Independent synthetic first-removal fixture. No model or external data."""
from dataclasses import dataclass
from fractions import Fraction
import json

@dataclass(frozen=True)
class Accepted:
    id: str
    accepted: int
    first_removed: int | None
    complete_through: int

ROWS = [Accepted('r1', 0, 15, 90), Accepted('r2', 0, 60, 90),
        Accepted('r3', 0, None, 60), Accepted('r4', 0, 75, 90),
        Accepted('r5', 0, None, 20), Accepted('r6', 10, None, 65)]

def classify(rows, horizon):
    if type(horizon) is not int or horizon <= 0:
        raise ValueError('positive integer horizon required')
    if len({r.id for r in rows}) != len(rows):
        raise ValueError('duplicate acceptance')
    counts = dict(removed=0, survived=0, unknown=0)
    for r in rows:
        if r.complete_through < r.accepted or (r.first_removed is not None and not r.accepted <= r.first_removed <= r.complete_through):
            raise ValueError('inconsistent event chronology')
        end = r.accepted + horizon
        if r.first_removed is not None and r.first_removed <= end:
            state = 'removed'
        elif r.complete_through >= end:
            state = 'survived'
        else:
            state = 'unknown'
        counts[state] += 1
    n = len(rows)
    return {'horizon_seconds':horizon, 'accepted':n, **counts,
            'survival_bounds':[str(Fraction(counts['survived'],n)), str(Fraction(counts['survived']+counts['unknown'],n))] if n else None}

if __name__ == '__main__':
    print(json.dumps({'source':'synthetic first-removal fixture','60_seconds':classify(ROWS,60),'30_seconds':classify(ROWS,30)},indent=2))
