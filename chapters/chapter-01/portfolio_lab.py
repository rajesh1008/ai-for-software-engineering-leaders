"""Synthetic portfolio measurement; no model, network, or company data."""
from dataclasses import dataclass
from fractions import Fraction as F
import json

@dataclass(frozen=True)
class Cell:
    period: str
    stratum: str
    eligible: int
    good: int
    bad: int
    unknown: int
    hours: int

FIXTURE = [Cell('before','routine',20,18,2,0,40),
           Cell('before','complex',80,48,24,8,240),
           Cell('after','routine',80,68,8,4,120),
           Cell('after','complex',20,10,8,2,65)]

def evaluate(cells, weights):
    """Exact arithmetic; bounds conditional on complete eligible register."""
    index = {}
    if not weights or any(not isinstance(v,F) or v <= 0 for v in weights.values()) or sum(weights.values()) != 1:
        raise ValueError('positive exact weights must sum to one')
    for c in cells:
        if c.period not in ('before','after') or c.stratum not in weights:
            raise ValueError('unregistered period or stratum')
        key = c.period,c.stratum
        if key in index: raise ValueError('duplicate cell')
        nums = (c.eligible,c.good,c.bad,c.unknown,c.hours)
        if any(type(n) is not int or n < 0 for n in nums) or not c.eligible or not c.hours:
            raise ValueError('invalid counts or exposure')
        if c.good+c.bad+c.unknown != c.eligible:
            raise ValueError('incomplete reconciliation')
        index[key]=c
    if set(index) != {(p,s) for p in ('before','after') for s in weights}:
        raise ValueError('missing common support; cannot standardise')
    results={}
    for p in ('before','after'):
        cc=[index[p,s] for s in weights]
        n=sum(c.eligible for c in cc)
        good=sum(c.good for c in cc); unk=sum(c.unknown for c in cc)
        low=sum(weights[c.stratum]*F(c.good,c.eligible) for c in cc)
        high=sum(weights[c.stratum]*F(c.good+c.unknown,c.eligible) for c in cc)
        results[p]={'raw_lower':F(good,n),'raw_upper':F(good+unk,n),
                    'standard_lower':low,'standard_upper':high,
                    'good_per_hour':F(good,sum(c.hours for c in cc)),
                    'by_stratum':{c.stratum:[F(c.good,c.eligible),F(c.good+c.unknown,c.eligible)] for c in cc}}
    b,a=results['before'],results['after']
    return {'periods':results,'raw_confirmed_delta':a['raw_lower']-b['raw_lower'],
            'standard_confirmed_delta':a['standard_lower']-b['standard_lower'],
            'standard_delta_bounds':[a['standard_lower']-b['standard_upper'],a['standard_upper']-b['standard_lower']]}

def main():
    print(json.dumps(evaluate(FIXTURE,{'routine':F(1,2),'complex':F(1,2)}),default=str,indent=2))

if __name__=='__main__': main()
