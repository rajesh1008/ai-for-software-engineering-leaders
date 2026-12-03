"""Independent fictional quarterly fixture; exact arithmetic, not causal estimates.
All monetary inputs are stipulated USD (whole-dollar units in the example).
"""
from fractions import Fraction as F
import json


def incident_scenario(rows):
    seen = set()
    cash, capacity, expected = F(0), F(0), F(0)
    for row in rows:
        ident, kind, amount, probability = row
        if not ident or ident in seen:
            raise ValueError('duplicate or absent economic event identity')
        seen.add(ident)
        amount, probability = F(amount), F(probability)
        if amount < 0 or not 0 <= probability <= 1:
            raise ValueError('invalid loss or probability')
        if kind == 'cash':
            if probability != 1: raise ValueError('actual cash must not be probability weighted')
            cash += amount
        elif kind == 'capacity':
            if probability != 1: raise ValueError('actual capacity must not be probability weighted')
            capacity += amount
        elif kind == 'risk':
            expected += amount * probability
        else:
            raise ValueError('unrecognised perspective')
    return {'cash_loss': str(cash), 'capacity_valuation': str(capacity),
            'expected_future_loss_separate': str(expected)}


def migration(old_cost, new_cost, verification, transition, benefit, required_checks):
    old_cost, new_cost, verification, transition, benefit = map(F, (old_cost,new_cost,verification,transition,benefit))
    if min(old_cost,new_cost,verification,transition,benefit) < 0:
        raise ValueError('negative cost or benefit')
    if not required_checks or any(x not in ('pass','fail','unknown') for x in required_checks):
        raise ValueError('required checks must have explicit dispositions')
    total = new_cost + verification + transition
    return {'baseline_cost': str(old_cost), 'new_total_cost': str(total),
            'baseline_surplus': str(benefit-old_cost), 'conditional_new_surplus': str(benefit-total),
            'economically_plausible': benefit >= total,
            'required_checks_all_pass': all(x == 'pass' for x in required_checks),
            'release_authorised': False, 'realised_benefit': None}


def run_cost(attempts, fixed_cost):
    fixed_cost = F(fixed_cost)
    if fixed_cost < 0: raise ValueError('negative fixed cost')
    seen = set(); outcomes = {}; total = fixed_cost
    for attempt, work, status, cost in attempts:
        if not attempt or not work or attempt in seen:
            raise ValueError('missing or duplicate attempt identity')
        if status not in ('failed','unknown','accepted') or F(cost) < 0:
            raise ValueError('invalid attempt disposition or cost')
        seen.add(attempt); total += F(cost)
        if work in outcomes and outcomes[work] == 'accepted':
            raise ValueError('attempt after final acceptance; reconcile work lifecycle')
        outcomes[work] = status
    accepted = sum(s == 'accepted' for s in outcomes.values())
    return {'total_cost':str(total), 'attempts':len(seen), 'unique_work':len(outcomes),
            'accepted_work':accepted, 'unknown_work':sum(s=='unknown' for s in outcomes.values()),
            'cost_per_accepted_work':str(total/accepted) if accepted else None,
            'cost_per_attempt':str(total/len(seen)) if seen else None}


def fixture():
    return {'synthetic':True,
        'incident':incident_scenario([('credit-1','cash',6000,1),('contractor-1','cash',2000,1),
            ('staff-time-1','capacity',1800,1),('future-event-1','risk',40000,'0.15')]),
        'migration':migration(45000,12000,9000,4000,30000,['pass','unknown']),
        'run':run_cost([('a1','w1','failed',20),('a2','w1','accepted',30),
                        ('a3','w2','accepted',10),('a4','w3','unknown',40)],100)}

if __name__=='__main__': print(json.dumps(fixture(),indent=2))
