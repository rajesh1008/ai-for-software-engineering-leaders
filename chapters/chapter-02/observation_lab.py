"""Fictional five-minute person-slot ledger; no employee data or model calls."""
from dataclasses import dataclass, asdict
from fractions import Fraction as F
import json

LABELS = {'understand','implement','verify','coordinate','wait','unknown'}
PERIODS = {'ordinary','release'}
ROLES = {'developer','reviewer','maintainer'}
@dataclass(frozen=True)
class Slot:
    person: str
    day: int
    tick: int
    role: str
    period: str
    activity: str
    agent_running: bool = False
    @property
    def key(self): return (self.person,self.day,self.tick)

# Each slot is one scheduled observation, not a completed work item.
FIXTURE = tuple(Slot(f'P{i%3}',1 if i<12 else 8,i//3,
    ('developer','reviewer','maintainer')[i%3],
    'ordinary' if i<12 else 'release',a,i in (0,5,13,18))
    for i,a in enumerate(['understand']*4+['implement']*3+['verify']*2+
        ['coordinate']*2+['wait']+['implement']*2+['verify']*5+['unknown']))
FRAME = frozenset(s.key for s in FIXTURE)
WEIGHTS={'ordinary':F(4,5),'release':F(1,5)}

def assess(slots, frame, weights=WEIGHTS, target='verify'):
    slots=tuple(slots)
    if target not in LABELS-{'unknown'}: raise ValueError('invalid target')
    if set(weights)!=PERIODS or any(v<=0 for v in weights.values()) or sum(weights.values())!=1:
        raise ValueError('invalid calendar weights')
    keys=[s.key for s in slots]
    if len(keys)!=len(set(keys)) or set(keys)!=set(frame):
        raise ValueError('slot identity or frame mismatch')
    if any(s.role not in ROLES or s.period not in PERIODS or s.activity not in LABELS for s in slots):
        raise ValueError('invalid code')
    roles={}
    for s in slots:
        if s.person in roles and roles[s.person]!=s.role: raise ValueError('role mismatch')
        roles[s.person]=s.role
    rows={}
    for p in sorted(PERIODS):
        group=[s for s in slots if s.period==p]; n=len(group)
        if not n: raise ValueError('empty stratum')
        missing=sum(s.activity=='unknown' for s in group); k=sum(s.activity==target for s in group)
        rows[p]={'scheduled':n,'known':n-missing,'target':k,'missing':missing,
          'complete_case':F(k,n-missing) if n>missing else None,'lower':F(k,n),'upper':F(k+missing,n),
          'mix':{a:sum(s.activity==a for s in group) for a in sorted(LABELS)}}
    known=sum(r['known'] for r in rows.values()); k=sum(r['target'] for r in rows.values())
    return {'periods':rows,'scheduled':len(slots),'known':known,'observed_person_minutes':known*5,
      'agent_running_slots':sum(s.agent_running for s in slots if s.activity!='unknown'),
      'naive':F(k,known) if known else None,
      'standardised':sum(weights[p]*rows[p]['complete_case'] for p in rows) if all(r['complete_case'] is not None for r in rows.values()) else None,
      'lower':sum(weights[p]*rows[p]['lower'] for p in rows),'upper':sum(weights[p]*rows[p]['upper'] for p in rows),
      'causal_estimate':False,'population_inference':False}

if __name__=='__main__':
    print(json.dumps({'fixture':'synthetic','slots':[asdict(s) for s in FIXTURE], 'result':assess(FIXTURE,FRAME)},default=str,indent=2))
