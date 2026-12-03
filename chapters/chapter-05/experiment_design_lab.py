"""Synthetic planning and finite-cohort ITT; not production causal inference."""
from dataclasses import dataclass
from itertools import combinations
from fractions import Fraction
from math import ceil, sqrt, isfinite, comb
from statistics import NormalDist
import json

N = NormalDist()

def _positive(x):
    if isinstance(x, bool) or not isinstance(x,(int,float)) or not isfinite(x) or x <= 0:
        raise ValueError('positive finite number required')
    return x

def _prob(x):
    if not 0 < _positive(x) < 1: raise ValueError('probability outside (0,1)')
    return x

def _n(x):
    if type(x) is not int or x < 1: raise ValueError('positive integer required')
    return x

def design_effect(m=1, rho=0):
    _n(m)
    if isinstance(rho,bool) or not isinstance(rho,(int,float)) or not isfinite(rho) or not 0 <= rho < 1:
        raise ValueError('ICC outside [0,1)')
    return 1+(m-1)*rho

def se(sigma,n_per_arm,m=1,rho=0):
    _positive(sigma); _n(n_per_arm); d=design_effect(m,rho)
    if n_per_arm % m: raise ValueError('whole equal-size clusters required')
    return sigma*sqrt(2*d/n_per_arm)

def power(delta,sigma,n_per_arm,alpha=.05,m=1,rho=0):
    _positive(delta); _prob(alpha)
    lam=delta/se(sigma,n_per_arm,m,rho); z=N.inv_cdf(1-alpha/2)
    return N.cdf(lam-z)+N.cdf(-lam-z)

def planning(delta,sigma,alpha=.05,target=.8,m=1,rho=0):
    _positive(delta); _positive(sigma); _prob(alpha); _prob(target)
    if target <= alpha: raise ValueError('target power must exceed alpha')
    d=design_effect(m,rho)
    # Conventional normal approximation ignoring the remote rejection tail.
    raw=2*(sigma/delta)**2*(N.inv_cdf(1-alpha/2)+N.inv_cdf(target))**2*d
    n=max(m,ceil(raw/m)*m)
    return {'n_per_arm':n,'clusters_per_arm':n//m,'design_effect':d,
            'normal_power':power(delta,sigma,n,alpha,m,rho)}

def mde(sigma,n_per_arm,alpha=.05,target=.8,m=1,rho=0):
    _prob(alpha); _prob(target)
    if target <= alpha: raise ValueError('target power must exceed alpha')
    return (N.inv_cdf(1-alpha/2)+N.inv_cdf(target))*se(sigma,n_per_arm,m,rho)

@dataclass(frozen=True)
class Unit:
    id: str
    assigned: str
    used: bool
    accepted: bool|None

def itt(units):
    rows=list(units)
    if not rows or len({r.id for r in rows}) != len(rows): raise ValueError('empty or duplicate registry')
    if any(not r.id or r.assigned not in ('offer','control') or type(r.used) is not bool or (r.accepted is not None and type(r.accepted) is not bool) for r in rows):
        raise ValueError('invalid registry')
    result={}
    for a in ('offer','control'):
        arm=[r for r in rows if r.assigned==a]; n=len(arm)
        if not n: raise ValueError('both assigned arms required')
        y=sum(r.accepted is True for r in arm); u=sum(r.accepted is None for r in arm)
        result[a]={'n':n,'used':sum(r.used for r in arm),'unknown':u,'bounds':(Fraction(y,n),Fraction(y+u,n))}
    l,h=result['offer']['bounds']; c,d=result['control']['bounds']
    return {'arms':result,'difference_bounds':(l-d,h-c)}

def randomisation_p(units):
    """Two-sided sharp-null test, complete binary outcomes, unrestricted complete assignment only."""
    rows=list(units); result=itt(rows)
    if any(r.accepted is None for r in rows): raise ValueError('unresolved outcomes')
    n=len(rows); k=result['arms']['offer']['n']; total=comb(n,k)
    if total>100000: raise ValueError('enumeration budget exceeded')
    y=[int(r.accepted) for r in rows]; s=sum(y)
    def statistic(t): return abs(Fraction(t,k)-Fraction(s-t,n-k))
    observed=statistic(sum(v for r,v in zip(rows,y) if r.assigned=='offer'))
    extreme=sum(statistic(sum(y[i] for i in ix))>=observed for ix in combinations(range(n),k))
    return Fraction(extreme,total)

def fixture():
    return [Unit(str(i),'offer' if i<6 else 'control', i in (0,1,2,3,6), v)
            for i,v in enumerate([True,True,True,True,False,None,True,True,False,False,False,None])]

def demo():
    return {'individual':planning(1,4),'cluster':planning(1,4,m=20,rho=.1),
            'mde_100_individual':mde(4,100),'mde_100_cluster':mde(4,100,m=20,rho=.1),
            'itt':itt(fixture()),'hypothetical_both_unknown_fail_sharp_null_p':randomisation_p([Unit(r.id,r.assigned,r.used,False if r.accepted is None else r.accepted) for r in fixture()])}

if __name__=='__main__': print(json.dumps(demo(),indent=2,default=str))
