"""Synthetic fixed-cohort binary outcome bounds and target standardisation.
No inference from missing-at-random assumptions or population confidence claims.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import json

@dataclass(frozen=True)
class Cell:
    assigned: int
    success: int
    failure: int
    def __post_init__(self):
        if any(type(x) is not int or x < 0 for x in (self.assigned,self.success,self.failure)) or not self.assigned or self.success+self.failure>self.assigned:
            raise ValueError('invalid fixed cohort counts')
    @property
    def missing(self): return self.assigned-self.success-self.failure
    def bounds(self): return F(self.success,self.assigned), F(self.success+self.missing,self.assigned)
    def resolved_rate(self):
        if not self.success+self.failure: raise ValueError('no resolved outcomes')
        return F(self.success,self.success+self.failure)
    def sensitivity(self,q):
        q=F(q)
        if not 0<=q<=1: raise ValueError('missing success fraction outside [0,1]')
        return (self.success+self.missing*q)/self.assigned

@dataclass(frozen=True)
class Segment:
    control: Cell
    treatment: Cell
    def bounds(self):
        c0,c1=self.control.bounds(); t0,t1=self.treatment.bounds()
        return t0-c1,t1-c0
    def sensitivity(self,q_control,q_treatment):
        return self.treatment.sensitivity(q_treatment)-self.control.sensitivity(q_control)

def standardise(segments,weights):
    if not weights or any(k not in segments for k in weights): raise ValueError('target support missing')
    w={k:F(v) for k,v in weights.items()}
    if any(v<0 for v in w.values()) or sum(w.values())!=1: raise ValueError('invalid target weights')
    return tuple(sum(w[k]*segments[k].bounds()[i] for k in w) for i in (0,1))

def interaction_bounds(a,b):
    a0,a1=a.bounds(); b0,b1=b.bounds(); return a0-b1,a1-b0

def fixture():
    s={'routine':Segment(Cell(50,25,20),Cell(50,40,8)), 'consequential':Segment(Cell(50,30,18),Cell(50,20,20))}
    return {'segments':{k:{'bounds':v.bounds(),'resolved_difference':v.treatment.resolved_rate()-v.control.resolved_rate()} for k,v in s.items()},'pilot':standardise(s,{'routine':F(4,5),'consequential':F(1,5)}),'target':standardise(s,{'routine':F(1,5),'consequential':F(4,5)}),'interaction':interaction_bounds(s['routine'],s['consequential']),'consequential_sensitivity':[(str(q),s['consequential'].sensitivity(F(1,2),q)) for q in (F(0),F(1,2),F(1))]}

if __name__=='__main__': print(json.dumps(fixture(),default=str,indent=2))
