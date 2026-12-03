"""Exact arithmetic under stipulated assumptions; no real study estimates."""
from dataclasses import dataclass, replace
from fractions import Fraction
import json

@dataclass(frozen=True)
class Contract:
    source: str
    output: str
    quality: str
    exposure: str
    population: str
    period: str
    comparator: str
    constant_quality: bool = True
    divisible_work: bool = True

FIELDS = ('output','quality','exposure','population','period','comparator')

def rejection_reasons(a,b):
    reasons=[]
    if not a.source.strip() or not b.source.strip(): reasons.append('missing source')
    elif a.source==b.source: reasons.append('shared source')
    for field in FIELDS:
        x,y=getattr(a,field),getattr(b,field)
        if not x.strip() or not y.strip(): reasons.append('missing '+field)
        elif x!=y: reasons.append('different '+field)
    for field in ('constant_quality','divisible_work'):
        if getattr(a,field) is not True or getattr(b,field) is not True:
            reasons.append('unestablished '+field)
    return reasons

def effort_to_output(reduction):
    if not isinstance(reduction,Fraction) or reduction>=1: raise ValueError('invalid reduction')
    return 1/(1-reduction)-1

def output_to_effort(uplift):
    if not isinstance(uplift,Fraction) or uplift<=-1: raise ValueError('invalid uplift')
    return 1-1/(1+uplift)

A=Contract('fictional-a','accepted task','same acceptance suite','active human effort','mixed team','fortnight','same task specification')
B=replace(A,source='fictional-b')

def run():
    return {'synthetic':True,'effort_reduction':str(Fraction(1,5)),
      'ideal_output_uplift':str(effort_to_output(Fraction(1,5))),
      'round_trip':str(output_to_effort(Fraction(1,4))),
      'additional_review_effort_reduction':str(Fraction(100-105,100)),
      'matched_contract_rejections':rejection_reasons(A,B),
      'missing_quality':rejection_reasons(A,replace(B,quality='')),
      'different_output':rejection_reasons(A,replace(B,output='deployments')),
      'different_population':rejection_reasons(A,replace(B,population='novices')),
      'shared_source':rejection_reasons(A,replace(B,source=A.source)),
      'causal_or_pooling_approval':False}

if __name__=='__main__': print(json.dumps(run(),indent=2))
