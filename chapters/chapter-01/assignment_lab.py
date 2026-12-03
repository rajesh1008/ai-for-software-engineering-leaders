"""Synthetic assignment-policy estimands, not a causal estimator for field data."""
from dataclasses import dataclass
from fractions import Fraction as F
import json

@dataclass(frozen=True)
class Arm:
    assigned: int
    used: int
    good: int
    unknown: int = 0
    def __post_init__(self):
        if any(type(x) is not int or x < 0 for x in (self.assigned,self.used,self.good,self.unknown)) or not self.assigned or self.used > self.assigned or self.good+self.unknown > self.assigned:
            raise ValueError('invalid assignment counts')

def contrast(access, comparison, *, assume_iv=False):
    a,b=access,comparison
    uptake=F(a.used,a.assigned)-F(b.used,b.assigned)
    low=F(a.good,a.assigned)-F(b.good+b.unknown,b.assigned)
    high=F(a.good+a.unknown,a.assigned)-F(b.good,b.assigned)
    # Complete outcome contrast is only identified when no outcomes are unknown.
    itt=low if low==high else None
    # A Wald ratio is meaningful only under externally justified assumptions.
    wald=itt/uptake if assume_iv and itt is not None and uptake>0 else None
    return {'uptake_difference':uptake,'assignment_difference':itt,'lower':low,'upper':high,'conditional_wald_ratio':wald}

def examples():
    a=Arm(100,60,72); b=Arm(100,10,62)
    return {'complete':contrast(a,b),'assumptions_explicit':contrast(a,b,assume_iv=True),'unknown_outcomes':contrast(Arm(100,60,72,5),Arm(100,10,62,8),assume_iv=True),'no_first_stage':contrast(a,Arm(100,60,62),assume_iv=True)}

if __name__=='__main__':
    print(json.dumps(examples(),default=str,indent=2))
