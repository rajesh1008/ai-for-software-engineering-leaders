"""Synthetic, risk-specific expansion screen. No causal or production authority."""
from dataclasses import dataclass, asdict, replace
from fractions import Fraction as F
import json

@dataclass(frozen=True)
class Evidence:
    scope: str = 'routine'
    complete: bool = True
    severe: int = 0
    eligible: int = 100
    good: int = 93
    unknown: int = 2
    baseline_good: F = F(9,10)
    review_p90_minutes: int = 240
    released_hours: int = 12
    hourly_value: int = 100
    realisation_low: F = F(1,2)
    realisation_high: F = F(4,5)
    incremental_cost: int = 500
    owner_approved: bool = False

POLICY = {'routine': (F(1,50), 360, F(1,20)), 'consequential': (F(0), 180, F(1,100))}

def screen(e: Evidence):
    if e.scope not in POLICY:
        raise ValueError('unrecognised risk class')
    ints = (e.severe,e.eligible,e.good,e.unknown,e.review_p90_minutes,e.released_hours,e.hourly_value,e.incremental_cost)
    if any(type(x) is not int for x in ints) or min(ints)<0 or e.eligible==0 or e.good+e.unknown>e.eligible:
        raise ValueError('invalid counts or amounts')
    if not (0<=e.baseline_good<=1 and 0<=e.realisation_low<=e.realisation_high<=1):
        raise ValueError('invalid bounds')
    if type(e.complete) is not bool or type(e.owner_approved) is not bool:
        raise ValueError('invalid flags')
    tolerance, wait_limit, unknown_limit = POLICY[e.scope]
    low, high = F(e.good,e.eligible), F(e.good+e.unknown,e.eligible)
    net_low = e.released_hours*e.hourly_value*e.realisation_low-e.incremental_cost
    net_high = e.released_hours*e.hourly_value*e.realisation_high-e.incremental_cost
    reasons = []
    if e.severe: reasons.append('confirmed_severe_event')
    if not e.complete: reasons.append('incomplete_evidence')
    if F(e.unknown,e.eligible)>unknown_limit: reasons.append('unknown_rate_exceeds_limit')
    if low<e.baseline_good-tolerance: reasons.append('quality_lower_bound_below_floor')
    if e.review_p90_minutes>wait_limit: reasons.append('review_tail_exceeds_limit')
    if net_low<=0: reasons.append('nonpositive_downside_value')
    if e.severe: action='PAUSE_AND_ESCALATE'
    elif not e.complete or F(e.unknown,e.eligible)>unknown_limit: action='HOLD_FOR_EVIDENCE'
    elif reasons: action='REDESIGN_OR_REMEASURE'
    elif not e.owner_approved: action='ELIGIBLE_FOR_HUMAN_REVIEW'
    else: action='APPROVED_FOR_BOUNDED_EXPANSION'
    return {'action':action,'reasons':reasons,'good_bounds':[str(low),str(high)],'net_value_bounds':[str(net_low),str(net_high)]}

def fixtures():
    e=Evidence()
    return {k:screen(v) for k,v in {
        'routine_candidate':e, 'routine_approved':replace(e,owner_approved=True),
        'unknown_telemetry':replace(e,complete=False,owner_approved=True),
        'severe_event':replace(e,severe=1,complete=False,owner_approved=True),
        'queue_and_cost':replace(e,review_p90_minutes=480,incremental_cost=750),
        'consequential_same_records':replace(e,scope='consequential'),
        'quality_floor_missed':replace(e,good=85,unknown=2),
    }.items()}
if __name__=='__main__': print(json.dumps(fixtures(),indent=2))
