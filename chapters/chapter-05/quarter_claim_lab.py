"""Fictional teaching fixtures only; no model calls or enterprise observations."""
from dataclasses import dataclass, replace
from fractions import Fraction
import json

@dataclass(frozen=True)
class Row:
    team: str
    period: str
    prs: int
    duration_hours: int
    deployments: int
    failures: int

TEAMS = tuple(f'T{i:02}' for i in range(1,15))
ROWS = tuple(Row(t,p,100,10000 if p=='baseline' else 9100,500,25 if p=='baseline' else 35+(i<7)) for i,t in enumerate(TEAMS) for p in ('baseline','followup'))

def compare(rows):
    rows=list(rows)
    expected={(t,p) for t in TEAMS for p in ('baseline','followup')}
    keys=[(r.team,r.period) for r in rows]
    if len(keys)!=len(set(keys)) or set(keys)!=expected: raise ValueError('incomplete or duplicate matched inventory')
    for r in rows:
        if not all(type(v) is int for v in (r.prs,r.duration_hours,r.deployments,r.failures)): raise ValueError('non-integer count')
        if r.prs<=0 or r.deployments<=0 or r.duration_hours<0 or not 0<=r.failures<=r.deployments: raise ValueError('invalid denominators or counts')
    def totals(p):
        a=[r for r in rows if r.period==p]
        return {k:sum(getattr(r,k) for r in a) for k in ('prs','duration_hours','deployments','failures')}
    b,f=totals('baseline'),totals('followup')
    mean=lambda x: Fraction(x['duration_hours'],x['prs'])
    cfr=lambda x: Fraction(x['failures'],x['deployments'])
    if mean(b)==0: raise ValueError('relative change undefined')
    return {'baseline':b,'followup':f,'mean_hours_baseline':mean(b),'mean_hours_followup':mean(f),'cycle_reduction':1-mean(f)/mean(b),'cfr_baseline':cfr(b),'cfr_followup':cfr(f),'cfr_delta':cfr(f)-cfr(b),'throughput_effect':None,'causal_effect':None}

def local_stamp(scope,proposed):
    if proposed not in ('claimed','vendor','local_test','shadow','production'): raise ValueError('unknown stage')
    if scope!='Harrowgate' and proposed in ('local_test','shadow','production'): return 'claimed'
    return proposed

if __name__=='__main__':
    print(json.dumps(compare(ROWS),default=str,indent=2))
