"""Synthetic team-period health; no individual identifiers or composite rankings."""
from dataclasses import dataclass, asdict, replace
from fractions import Fraction as F
import json

@dataclass(frozen=True)
class Period:
    team: str
    period: str
    revision: str
    eligible: int
    delivered: int
    customer_success: int
    customer_observed: int
    changed: int
    failed: int
    active_hours: int
    elapsed_hours: int
    review_hours: int
    invited: int
    responded: int
    favourable: int
    cost: int


def validate(p):
    if not all(isinstance(s,str) and s.strip() for s in (p.team,p.period,p.revision)):
        raise ValueError('missing identity')
    for k,v in asdict(p).items():
        if k not in ('team','period','revision') and (type(v) is not int or v<0):
            raise ValueError('counts must be nonnegative integers')
    for a,b in [(p.delivered,p.eligible),(p.customer_success,p.customer_observed),
                (p.customer_observed,p.delivered),(p.failed,p.changed),
                (p.active_hours,p.elapsed_hours),(p.review_hours,p.active_hours),
                (p.favourable,p.responded),(p.responded,p.invited)]:
        if a>b: raise ValueError('inconsistent denominator')
    return p


def bounds(success,observed,eligible):
    if any(type(v) is not int for v in (success,observed,eligible)) or not 0<=success<=observed<=eligible:
        raise ValueError('invalid counts')
    return (F(success,eligible),F(success+eligible-observed,eligible)) if eligible else None


def ratio(a,b): return F(a,b) if b else None


def health(p,min_invited=10,min_responded=8):
    validate(p)
    if any(type(n) is not int or n<1 for n in (min_invited,min_responded)):
        raise ValueError('invalid suppression thresholds')
    return {'delivery':ratio(p.delivered,p.eligible),
            'customer':bounds(p.customer_success,p.customer_observed,p.eligible),
            'failure':ratio(p.failed,p.changed),
            'flow':ratio(p.active_hours,p.elapsed_hours),
            'review_share':ratio(p.review_hours,p.active_hours),
            'experience':bounds(p.favourable,p.responded,p.invited) if p.invited>=min_invited and p.responded>=min_responded else None,
            'cost_per_verified_customer_success':ratio(p.cost,p.customer_success)}


def compare(before,after):
    if before.team!=after.team or before.revision!=after.revision or before.period==after.period:
        raise ValueError('incomparable cohorts/contracts')
    a,b=health(before),health(after)
    reasons=[]
    if b['customer'] is None or a['customer'] is None: reasons.append('customer unknown')
    elif b['customer'][0]<=a['customer'][1]: reasons.append('customer improvement not established by bounds')
    if b['failure'] is None or a['failure'] is None: reasons.append('stability unknown')
    elif b['failure']>a['failure']: reasons.append('stability deterioration')
    if a['experience'] is None or b['experience'] is None: reasons.append('experience withheld or unknown')
    elif b['experience'][0]<a['experience'][1]: reasons.append('experience non-deterioration not established by bounds')
    return {'before':a,'after':b,'review_status':'INVESTIGATE' if reasons else 'ELIGIBLE_FOR_REVIEW','reasons':reasons}


def fixture():
    return (Period('service-team','before','v1',100,60,48,55,50,2,300,600,60,20,16,14,12000),
            Period('service-team','after','v1',100,80,51,60,70,7,280,700,100,20,12,8,14000))

if __name__=='__main__':
    print(json.dumps(compare(*fixture()),default=str,indent=2))
