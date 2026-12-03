"""Synthetic, single-period investment selection. Integer hours and monetary units.
Not a scheduler, production approval system, or estimator of realised benefits.
"""
from dataclasses import dataclass
from itertools import combinations
import json

@dataclass(frozen=True)
class Option:
    key: str
    build: int
    review: int
    cash: int
    value: int
    requires: tuple[str, ...] = ()
    mandatory: bool = False
    eligible: bool = True
    def __post_init__(self):
        if not self.key or any(type(v) is not int or v < 0 for v in (self.build,self.review,self.cash)) or type(self.value) is not int:
            raise ValueError('nonnegative integer resources and signed integer value required')
        if len(set(self.requires)) != len(self.requires) or self.key in self.requires:
            raise ValueError('invalid prerequisite list')

def optimise(options, build, review, cash):
    if any(type(v) is not int or v < 0 for v in (build,review,cash)):
        raise ValueError('invalid capacity')
    options=tuple(sorted(options,key=lambda x:x.key)); keys={o.key for o in options}
    if len(keys)!=len(options) or len(keys)>20 or any(set(o.requires)-keys for o in options):
        raise ValueError('duplicate, unknown dependency or excessive fixture size')
    graph={o.key:o.requires for o in options}
    def visit(k,path):
        if k in path: raise ValueError('cyclic prerequisites')
        for d in graph[k]: visit(d,path|{k})
    for k in graph: visit(k,set())
    required={o.key for o in options if o.mandatory}
    best=None
    for n in range(len(options)+1):
        for group in combinations(options,n):
            ids=tuple(o.key for o in group); selected=set(ids)
            if not required<=selected or any(not o.eligible or not set(o.requires)<=selected for o in group): continue
            b,r,c,v=(sum(getattr(o,f) for o in group) for f in ('build','review','cash','value'))
            if b>build or r>review or c>cash: continue
            # deterministic tie-break: least cash, review, build, then lexical IDs
            rank=(-v,c,r,b,ids)
            if best is None or rank<best[0]: best=(rank,dict(selected=list(ids),value=v,build=b,review=r,cash=c,unused=[build-b,review-r,cash-c]))
    return None if best is None else best[1]

def fixture():
    return (Option('control',10,4,1,0,mandatory=True),Option('test-foundation',20,8,2,-2),Option('agent-pilot',35,14,3,24,('test-foundation',)),Option('debt-repair',25,6,1,15),Option('customer-feature',30,12,2,20),Option('unsafe-autonomy',1,1,1,100,eligible=False))

def demo():
    return {str(r):optimise(fixture(),90,r,8) for r in (4,18,26,32,40)}
if __name__=='__main__': print(json.dumps(demo(),indent=2))
