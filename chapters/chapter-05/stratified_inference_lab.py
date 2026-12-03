"""Design-based parallel cluster experiment, synthetic fixed cohorts.
Exact sharp-null test; Neyman conservative variance estimate (not exact CI).
No interference, fixed baseline sizes, uniform independent within-stratum allocation.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, prod, sqrt
import json

@dataclass(frozen=True)
class Cluster:
    key: str
    stratum: str
    n: int
    assigned: int
    outcome: F  # cluster mean, larger is better
    def __post_init__(self):
        if not self.key or not self.stratum or type(self.n) is not int or self.n <= 0 or type(self.assigned) is not int or self.assigned not in (0,1):
            raise ValueError('invalid registered cluster')
        if not isinstance(self.outcome, (int,F)) or isinstance(self.outcome,bool):
            raise ValueError('complete exact numeric outcome required')

def mean(xs): return sum(xs,F(0))/len(xs)
def variance(xs):
    if len(xs)<2: raise ValueError('two clusters per arm required for variance')
    mu=mean(xs)
    return sum((x-mu)**2 for x in xs)/(len(xs)-1)

def prepare(rows, mode):
    rows=tuple(rows)
    if not rows or len({r.key for r in rows})!=len(rows): raise ValueError('empty or duplicate registry')
    if mode not in ('cluster','individual'): raise ValueError('unknown estimand')
    groups={}
    for r in rows: groups.setdefault(r.stratum,[]).append(r)
    total=len(rows) if mode=='cluster' else sum(r.n for r in rows)
    blocks=[]
    for k,rs in sorted(groups.items()):
        rs=sorted(rs,key=lambda r:r.key); g=len(rs); n=sum(r.n for r in rs)
        z=tuple(i for i,r in enumerate(rs) if r.assigned)
        if not 0<len(z)<g: raise ValueError('both arms required in every stratum')
        ys=tuple(F(r.outcome) if mode=='cluster' else F(g*r.n,n)*r.outcome for r in rs)
        blocks.append((F(g if mode=='cluster' else n,total),ys,z))
    return blocks

def split(ys,z):
    selected=set(z)
    return [y for i,y in enumerate(ys) if i in selected],[y for i,y in enumerate(ys) if i not in selected]

def contrast(ys,z):
    a,b=split(ys,z); return mean(a)-mean(b)

def inference(rows, mode='cluster'):
    blocks=prepare(rows,mode)
    effect=F(0); v=F(0); df_denom=F(0)
    for w,ys,z in blocks:
        a,b=split(ys,z);effect+=w*(mean(a)-mean(b))
        for arm in (a,b):
            component=w*w*variance(arm)/len(arm)
            v+=component;df_denom+=component**2/(len(arm)-1)
    return {'estimate':effect,'neyman_variance':v,'se':sqrt(v),'welch_df':float(v*v/df_denom) if df_denom else None}

def exact_test(rows,mode='cluster',max_allocations=100000):
    blocks=prepare(rows,mode)
    if type(max_allocations) is not int or max_allocations<1: raise ValueError('invalid enumeration cap')
    count=prod(comb(len(ys),len(z)) for _,ys,z in blocks)
    if count>max_allocations: raise ValueError('assignment space exceeds cap')
    observed=sum(w*contrast(ys,z) for w,ys,z in blocks)
    spaces=[[w*contrast(ys,a) for a in combinations(range(len(ys)),len(z))] for w,ys,z in blocks]
    extreme=sum(abs(sum(a))>=abs(observed) for a in product(*spaces))
    return {'observed':observed,'allocations':count,'extreme':extreme,'p':F(extreme,count)}

def fixture():
    # Each arm contains a small and a large team in each stratum.
    return [Cluster(f'{s}-{i}',s,n,z,F(y)) for s,ys in [('A',(9,3,5,5)),('B',(10,4,6,6))] for i,(n,z,y) in enumerate(zip((10,90,10,90),(1,1,0,0),ys))]

if __name__=='__main__':
    print(json.dumps({m:{**inference(fixture(),m),**exact_test(fixture(),m)} for m in ('cluster','individual')},default=str,indent=2))
