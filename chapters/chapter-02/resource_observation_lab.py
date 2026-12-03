"""Synthetic resource observation ledger; no external calls or production evidence."""
from dataclasses import dataclass
from decimal import Decimal as D
from collections import defaultdict
from datetime import datetime, timezone
import json

@dataclass(frozen=True)
class Observation:
    event: str
    version: int
    task: str
    kind: str
    occurred: int  # days from synthetic study start
    recorded: int
    lower: int
    upper: int
    evidence: str

KINDS = {'implement': D(100), 'review': D(150), 'cash': D(1)}

def snapshot(events, forecasts, outcomes, cutoff):
    """Amounts in integer hours or USD. All requested tasks require all three kinds.
    outcomes maps each task to (state, recorded_day); unknown states stay unknown.
    forecast maps task to (implementation hours, reviewer hours, cash dollars).
    Latest recorded revision at cutoff wins. Immutable identity across revisions.
    """
    if type(cutoff) is not int or cutoff < 0: raise ValueError('cutoff')
    if not forecasts or set(outcomes) != set(forecasts): raise ValueError('cohort mismatch')
    for task, values in forecasts.items():
        if len(values)!=3 or any(type(v) is not int or v<0 for v in values): raise ValueError('forecast')
        state, day=outcomes[task]
        if state not in ('verified','failed','pending') or type(day) is not int or day<0: raise ValueError('outcome')
    groups=defaultdict(dict)
    for e in events:
        if (e.task not in forecasts or e.kind not in KINDS or not e.event or not e.evidence or
            any(type(v) is not int for v in (e.version,e.occurred,e.recorded,e.lower,e.upper)) or
            e.version<1 or e.occurred<0 or e.recorded<e.occurred or not 0<=e.lower<=e.upper):
            raise ValueError('invalid event')
        old=groups[e.event].get(e.version)
        if old is not None and old!=e: raise ValueError('conflicting revision')
        groups[e.event][e.version]=e
    totals={k:[0,0] for k in KINDS}; covered=set()
    for revisions in groups.values():
        seq=sorted(revisions.values(),key=lambda e:e.version)
        if [e.version for e in seq]!=list(range(1,len(seq)+1)): raise ValueError('revision gap')
        if len({(e.task,e.kind,e.occurred) for e in seq})!=1: raise ValueError('identity change')
        if any(a.recorded>=b.recorded for a,b in zip(seq,seq[1:])): raise ValueError('revision time')
        visible=[e for e in seq if e.recorded<=cutoff]
        if visible:
            e=visible[-1]; covered.add((e.task,e.kind))
            totals[e.kind][0]+=e.lower; totals[e.kind][1]+=e.upper
    missing=sorted(set((t,k) for t in forecasts for k in KINDS)-covered)
    forecast=sum(sum(D(v)*rate for v,rate in zip(values,KINDS.values())) for values in forecasts.values())
    lo,hi=(sum(D(totals[k][i])*r for k,r in KINDS.items()) for i in (0,1))
    verified=sum(s=='verified' and d<=cutoff for s,d in outcomes.values())
    failed=sum(s=='failed' and d<=cutoff for s,d in outcomes.values())
    pending=len(forecasts)-verified-failed
    # The numeric range is conditional on registered event bounds. Missing categories
    # invalidate the upper bound; a zero-row is not evidence of zero consumption.
    upper=None if missing else hi
    # Unit cost is accrued resource per observed verified outcome, not ultimate cost.
    return {'cutoff':cutoff,'cohort':len(forecasts),'verified':verified,'failed':failed,'pending':pending,
            'forecast':forecast,'resource_lower':lo,'resource_upper':upper,'cash_lower':D(totals['cash'][0]),
            'cash_upper':None if any(k=='cash' for _,k in missing) else D(totals['cash'][1]),
            'variance_lower':lo-forecast,'variance_upper':None if upper is None else upper-forecast,
            'per_verified_lower':None if not verified else lo/verified,
            'per_verified_upper':None if not verified or upper is None else upper/verified,
            'missing':missing}

def fixture():
    forecasts={'A':(8,3,50),'B':(8,3,50),'C':(8,3,50)}
    outcomes={'A':('verified',2),'B':('failed',4),'C':('verified',8)}
    e=[]
    def add(t,k,l,u,d): e.append(Observation(t+k,1,t,k,d,d,l,u,'synthetic:'+t+k))
    for t,impl,review,cash,d in [('A',5,4,80,2),('B',7,5,120,4),('C',6,0,90,5)]:
        add(t,'implement',impl,impl,d); add(t,'cash',cash,cash,d)
        if t!='C': add(t,'review',review,review,d)
    add('C','review',2,6,7)
    e.append(Observation('Creview',2,'C','review',7,9,4,4,'synthetic:settlement'))
    return e,forecasts,outcomes

if __name__=='__main__':
    e,f,o=fixture()
    print(json.dumps([snapshot(e,f,o,d) for d in (5,8,9)],default=str,indent=2))
