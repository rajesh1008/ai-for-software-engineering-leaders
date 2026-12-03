"""Synthetic capacity valuation only; not cash ROI or a causal estimate."""
from fractions import Fraction as F
import json


def threshold(released, review, supervision, rate, cost, realisation):
    released, review, supervision, rate, cost = map(F, (released, review, supervision, rate, cost))
    lo, hi = map(F, realisation)
    if min(released, review, supervision, rate, cost) < 0 or not 0 <= lo <= hi <= 1:
        raise ValueError('invalid capacity, cost or realisation bounds')
    net = released - review - supervision
    # A capacity deficit is reported separately; never imply a realisation fraction repairs it.
    gross = max(net, F(0)) * rate
    boundary = cost / gross if gross else (F(0) if cost == 0 else None)
    return {'synthetic': True, 'net_hours': str(net), 'gross_opportunity_at_full_use': str(gross),
            'break_even_realisation': str(boundary) if boundary is not None else None,
            'feasible_from_capacity_alone': boundary is not None and boundary <= 1 and net >= 0,
            'net_positive_capacity_opportunity_less_outlay': [str(gross*x-cost) for x in (lo,hi)],
            'capacity_deficit_hours_excluded_from_valuation': str(max(-net,F(0))),
            'cash_roi': None}


def fixture():
    return {'ordinary': threshold(80,20,10,100,3000,('0.4','0.8')),
            'review_constrained': threshold(80,50,10,100,3000,('0.4','0.8'))}

if __name__ == '__main__':
    print(json.dumps(fixture(), indent=2))
