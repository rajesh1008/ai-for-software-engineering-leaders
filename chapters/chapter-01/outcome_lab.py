"""Synthetic Chapter 1 fixture; deterministic Python 3.11+; no network."""
from dataclasses import dataclass
from datetime import date, timedelta
from statistics import median
from collections import Counter
import json

@dataclass(frozen=True)
class Deployment:
    id: str
    period: str
    deployed: date
    cycle_hours: int
    failed: bool

@dataclass(frozen=True)
class Suggestion:
    id: str
    deployment: str
    accepted: bool
    retained: bool | None

# Deliberately tiny, hand-checkable data. Not observed client data.
D = [Deployment(f'b{i}', 'before', date(2026,9,1)+timedelta(days=i), h, f)
     for i,(h,f) in enumerate([(40,False),(48,False),(48,True),(56,False)],1)] + [
     Deployment(f'a{i}', 'after', date(2026,10,1)+timedelta(days=i), h, f)
     for i,(h,f) in enumerate([(36,False),(44,True),(44,True),(48,False)],1)]
S = [Suggestion('s1','a1',True,True), Suggestion('s2','a1',True,False),
     Suggestion('s3','a1',True,None), Suggestion('s4','a2',True,True),
     Suggestion('s5','a2',False,False), Suggestion('s6','a3',True,False),
     Suggestion('s7','a4',True,True)]

def outcome(deployments, as_of, horizon_days=7):
    ids = [x.id for x in deployments]
    if len(set(ids)) != len(ids):
        raise ValueError('duplicate deployment identity')
    if horizon_days < 0:
        raise ValueError('negative follow-up horizon')
    matured = [x for x in deployments if x.deployed + timedelta(days=horizon_days) <= as_of]
    result = {}
    for period in sorted({x.period for x in deployments}):
        rows=[x for x in matured if x.period == period]
        result[period] = {'matured_deployments': len(rows), 'excluded_immature': sum(x.period==period for x in deployments)-len(rows),
                          'median_cycle_hours': median(x.cycle_hours for x in rows) if rows else None,
                          'change_failure_rate': sum(x.failed for x in rows)/len(rows) if rows else None}
    return result

def telemetry(suggestions, deployments):
    ids={d.id for d in deployments}
    if len({s.id for s in suggestions}) != len(suggestions):
        raise ValueError('duplicate suggestion identity')
    if any(s.deployment not in ids for s in suggestions):
        raise ValueError('unmatched deployment')
    if any(s.retained is True and not s.accepted for s in suggestions):
        raise ValueError('retention without acceptance')
    accepted=[s for s in suggestions if s.accepted]
    counts=Counter('unknown' if s.retained is None else 'retained' if s.retained else 'removed' for s in accepted)
    return {'offered':len(suggestions), 'accepted':len(accepted), **{k:counts[k] for k in ('retained','removed','unknown')}}

def main():
    print(json.dumps({'source':'synthetic fixture','outcomes':outcome(D,date(2026,11,1)),'telemetry':telemetry(S,D)},indent=2))

if __name__=='__main__': main()
