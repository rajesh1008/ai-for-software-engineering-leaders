"""Synthetic Chapter 5 cost allocation worksheet; no external services."""
from dataclasses import dataclass, replace
from decimal import Decimal as D
import json
@dataclass(frozen=True)
class Allocation:
    id: str
    category: str
    hours: int
    status: str

def worksheet(baseline, assisted, allocations, rate=D('100'), realisation=D('.5'), tooling=D('2500')):
    if any(type(x) is not int or x < 0 for x in (baseline, assisted)):
        raise ValueError('invalid effort')
    if not all(isinstance(x,D) and x.is_finite() for x in (rate,realisation,tooling)) or rate < 0 or tooling < 0 or not 0 <= realisation <= 1:
        raise ValueError('invalid financial assumptions')
    ids=set(); confirmed=unknown=0
    for a in allocations:
        if not a.id or a.id in ids or a.category not in {'review','rework','incident'} or type(a.hours) is not int or a.hours < 0 or a.status not in {'confirmed','unresolved','excluded'}:
            raise ValueError('invalid or duplicate allocation')
        ids.add(a.id)
        if a.status=='confirmed': confirmed+=a.hours
        if a.status=='unresolved': unknown+=a.hours
    gross=baseline-assisted; hi=gross-confirmed; lo=hi-unknown
    def value(h): return str((D(max(h,0))*rate*realisation+D(min(h,0))*rate-tooling).quantize(D('.01')))
    return dict(gross_hours=gross,confirmed_incremental_hours=confirmed,unresolved_hours=unknown,net_hours_lower=lo,net_hours_upper=hi,opportunity_gbp_lower=value(lo),opportunity_gbp_upper=value(hi),scope='synthetic conditional accounting bounds; no causal inference or cash-saving claim')
FIXTURE=[Allocation('a1','review',65,'confirmed'),Allocation('a2','rework',35,'confirmed'),Allocation('a3','incident',20,'confirmed'),Allocation('a4','incident',40,'unresolved')]
if __name__=='__main__':
    print(json.dumps({'initial':worksheet(1000,820,FIXTURE),'resolved':worksheet(1000,820,[*FIXTURE[:3],replace(FIXTURE[3],status='confirmed')])},indent=2))
