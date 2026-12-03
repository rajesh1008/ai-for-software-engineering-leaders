"""Synthetic Chapter 2 preparation: prevent overlapping valuations and false attribution."""
from dataclasses import dataclass
from fractions import Fraction as F
import json

CATEGORIES = {'cash', 'avoidance', 'capacity', 'risk'}
@dataclass(frozen=True)
class Entry:
    key: str
    resources: tuple[str, ...]
    category: str
    period: str
    currency: str
    bounds: tuple[F, F] | None
    attribution: str  # isolated, scenario, unknown; not inferred by this program


def evaluate(entries, costs, period='Q1', currency='USD'):
    """Each entry is nonnegative gross benefit; costs are nonnegative incremental expenses.
    Separate value perspectives; do not invent a blended return or causal identification.
    """
    seen, used = set(), set()
    totals = {c: [F(0), F(0)] for c in sorted(CATEGORIES)}
    unknown, scenario = [], []
    for e in entries:
        if not e.key or e.key in seen or not e.resources or any(not x for x in e.resources):
            raise ValueError('missing or duplicate identity')
        if len(set(e.resources)) != len(e.resources) or used.intersection(e.resources):
            raise ValueError('overlapping benefit resource')
        if e.category not in CATEGORIES or (e.period,e.currency)!=(period,currency):
            raise ValueError('incompatible value basis')
        if e.attribution not in {'isolated','scenario','unknown'}:
            raise ValueError('invalid attribution')
        seen.add(e.key); used.update(e.resources)
        if e.bounds is not None:
            lo,hi=map(F,e.bounds)
            if lo<0 or hi<lo: raise ValueError('invalid benefit bounds')
        if e.bounds is None or e.attribution=='unknown':
            unknown.append(e.key); continue
        if e.attribution=='scenario':
            scenario.append(e.key); continue
        totals[e.category][0]+=lo; totals[e.category][1]+=hi
    cost=F(0)
    for key,amount,p,c in costs:
        if not key or key in seen or (p,c)!=(period,currency) or F(amount)<0:
            raise ValueError('invalid cost identity, amount or basis')
        seen.add(key);cost+=F(amount)
    return {'isolated_gross_bounds':{k:list(map(str,v)) for k,v in totals.items()},
            'incremental_cost':str(cost),'cash_net_identified_bounds':[str(x-cost) for x in totals['cash']],
            'unknown_benefit_ids':unknown,'scenario_only_ids':scenario,
            'cash_net_is_partial':bool(unknown or scenario),
            'blended_net':None}


def fixture():
    return evaluate([
        Entry('contract-credit',('credit-A',),'cash','Q1','USD',(F(300),F(300)),'isolated'),
        Entry('review-capacity',('review-hours-B',),'capacity','Q1','USD',(F(200),F(500)),'isolated'),
        Entry('incident-risk',('loss-C',),'risk','Q1','USD',(F(0),F(900)),'scenario'),
        Entry('legacy-option',('migration-D',),'avoidance','Q1','USD',None,'unknown')],
        [('tool',200,'Q1','USD'),('verification',150,'Q1','USD')])

if __name__=='__main__': print(json.dumps(fixture(),indent=2))
