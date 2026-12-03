"""Join the original synthetic deployment fixture with illustrative review records.
No real employee, client, model or deployment data. Python standard library only.
"""
from dataclasses import dataclass
from datetime import date,timedelta
from outcome_lab import D,S,outcome,telemetry
import json

@dataclass(frozen=True)
class Review:
    id: str
    deployment: str
    minutes: int

REVIEWS=[Review('r'+str(i), d.id, m) for i,(d,m) in enumerate(zip(D,[45,60,45,90,90,120,90,180]),1)]
# Second review on one release, to exercise a one-to-many relationship.
REVIEWS.append(Review('r9','a2',30))

def scoreboard(deployments,suggestions,reviews,as_of,telemetry_complete,review_complete):
    out=outcome(deployments,as_of)
    telemetry(suggestions,deployments)  # validate even outside report scope
    dep={d.id:d for d in deployments}
    if len({r.id for r in reviews})!=len(reviews): raise ValueError('duplicate review')
    if any(r.deployment not in dep or type(r.minutes) is not int or r.minutes<0 for r in reviews): raise ValueError('invalid review')
    if any(type(v) is not bool for v in [*telemetry_complete.values(),*review_complete.values()]): raise ValueError('invalid coverage flag')
    result={}
    for period,metrics in out.items():
        ids={d.id for d in deployments if d.period==period and d.deployed+timedelta(days=7)<=as_of}
        observed=[r for r in reviews if r.deployment in ids]
        t=telemetry([x for x in suggestions if x.deployment in ids],deployments) if telemetry_complete.get(period,False) and ids else None
        # No eligible deployments or incomplete capture is unknown, not zero.
        review_minutes=sum(r.minutes for r in observed) if review_complete.get(period,False) and ids else None
        result[period]={**metrics,'suggestion_telemetry':t,'review_minutes':review_minutes}
    return result

def main():
    print(json.dumps({'source':'synthetic extension of outcome fixture','periods':scoreboard(D,S,REVIEWS,date(2026,11,1),{'before':False,'after':True},{'before':True,'after':True})},indent=2))

if __name__=='__main__':main()
