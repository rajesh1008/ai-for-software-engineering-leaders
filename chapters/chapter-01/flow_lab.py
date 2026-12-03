"""Synthetic deterministic single-reviewer and capacity accounting exercises."""
from dataclasses import dataclass
from math import isfinite
from statistics import mean
import json

@dataclass(frozen=True)
class Review:
    key: str
    arrival: float
    effort: float

def queue(reviews, horizon):
    if not isfinite(horizon) or horizon <= 0:
        raise ValueError('invalid horizon')
    keys = set()
    for r in reviews:
        if not r.key or r.key in keys or not all(map(isfinite,(r.arrival,r.effort))) or not 0 <= r.arrival < horizon or r.effort <= 0:
            raise ValueError('invalid or duplicate review')
        keys.add(r.key)
    end = 0.0
    records = []
    busy = 0.0
    for r in sorted(reviews,key=lambda x:(x.arrival,x.key)):
        start = max(end,r.arrival)
        end = start+r.effort
        busy += max(0,min(end,horizon)-start)
        records.append(dict(key=r.key,arrival=r.arrival,start=start,finish=end,wait=start-r.arrival))
    # Event sequence projected to eventual drain; horizon is an administrative cut.
    finished = [x for x in records if x['finish'] <= horizon]
    return dict(arrivals=len(records),completed=len(finished),open_at_cut=len(records)-len(finished),
                busy_fraction=busy/horizon,mean_projected_wait=mean(x['wait'] for x in records) if records else None,
                mean_completed_wait=mean(x['wait'] for x in finished) if finished else None,
                drain_at=end,records=records)

def capacity(before,after,realisation,rate,incremental_cost):
    required={'creation','verification','coordination','other'}
    if set(before)!=required or set(after)!=required:
        raise ValueError('categories must match contract')
    vals=[*before.values(),*after.values(),realisation,rate,incremental_cost]
    if any(not isfinite(x) or x<0 for x in vals) or realisation>1:
        raise ValueError('invalid capacity inputs')
    hours=sum(before.values())-sum(after.values())
    # Value positive freed capacity only; additional labour is an opportunity cost.
    value=(max(hours,0)*realisation+min(hours,0))*rate
    return dict(net_hours=hours,realised_capacity_value=value,net_economic_value=value-incremental_cost)

def fixture():
    smooth=[Review(str(i),i*2,1.5) for i in range(10)]
    burst=[Review(str(i),0,1.5) for i in range(10)]
    overload=[Review(str(i),i,1.5) for i in range(20)]
    before=dict(creation=60,verification=20,coordination=10,other=10)
    after=dict(creation=35,verification=32,coordination=13,other=10)
    return {**{k:queue(v,20) for k,v in [('smooth',smooth),('burst',burst),('overload',overload)]},
            'capacity':{str(f):capacity(before,after,f,100,600) for f in [0,.25,.6,1]}}

if __name__=='__main__': print(json.dumps(fixture(),indent=2,allow_nan=False))
