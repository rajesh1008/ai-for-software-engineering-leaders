"""Fictional portfolio cohort; no empirical inference or model calls."""
from dataclasses import dataclass
from collections import Counter
import json

@dataclass(frozen=True)
class Project:
    key: str
    started: int
    event: str
    day: int | None = None


def cohort(projects, cutoff, horizon):
    if horizon <= 0 or cutoff < 0:
        raise ValueError('invalid window')
    seen = set()
    out = Counter({k: 0 for k in ('value','cancelled','open_at_horizon','immature')})
    for p in projects:
        if not p.key or p.key in seen or not 0 <= p.started <= cutoff:
            raise ValueError('invalid project identity/start')
        seen.add(p.key)
        if p.event not in ('value','cancelled','open'):
            raise ValueError('invalid event')
        if p.event == 'open':
            if p.day is not None:
                raise ValueError('open with event day')
        elif p.day is None or not p.started <= p.day <= cutoff:
            raise ValueError('invalid event day')
        if cutoff - p.started < horizon:
            out['immature'] += 1
        elif p.day is not None and p.day - p.started <= horizon:
            out[p.event] += 1
        else:
            out['open_at_horizon'] += 1
    n = len(seen) - out['immature']
    return {'counts':dict(out),'mature':n,'value_share':out['value']/n if n else None,
            'cancel_share':out['cancelled']/n if n else None}


def fixture():
    return [Project('A',0,'value',20), Project('B',0,'value',45),
            Project('C',0,'cancelled',30),Project('D',0,'open'),
            Project('E',0,'value',75),Project('F',0,'cancelled',80),
            Project('G',20,'value',40),Project('H',20,'open'),
            Project('I',70,'value',80),Project('J',70,'open')]

if __name__ == '__main__':
    print(json.dumps(cohort(fixture(),90,60),indent=2))
