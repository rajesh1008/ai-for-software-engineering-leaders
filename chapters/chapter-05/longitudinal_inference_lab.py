"""Synthetic, bounded teaching calculations; no production causal certification."""
from dataclasses import dataclass
from fractions import Fraction as F
from math import comb, isfinite
import json

@dataclass(frozen=True)
class Unit:
    name: str
    adoption: int | None
    outcomes: tuple[int, ...]


def validate_panel(units):
    if not units or len({u.name for u in units}) != len(units):
        raise ValueError('nonempty panel with unique units required')
    n = len(units[0].outcomes)
    if n < 2 or any(len(u.outcomes) != n or not u.name or
                    any(type(y) is not int for y in u.outcomes) or
                    (u.adoption is not None and (type(u.adoption) is not int or not 1 <= u.adoption < n))
                    for u in units):
        raise ValueError('complete integer panel; adoption after baseline and within panel')
    return n


def group_time(units, g, t, *, anticipation=0, never_only=False):
    n = validate_panel(units)
    if any(type(x) is not int for x in (g,t,anticipation)) or not (0 <= anticipation < g <= t < n):
        raise ValueError('invalid cohort, time or anticipation window')
    base = g-1-anticipation
    treated = [u for u in units if u.adoption == g]
    controls = [u for u in units if u.adoption is None or
                (not never_only and u.adoption > t+anticipation)]
    if not treated or not controls:
        raise ValueError('missing cohort or clean comparison support')
    def change(group):
        return F(sum(u.outcomes[t]-u.outcomes[base] for u in group),len(group))
    return {'cohort':g,'period':t,'base':base,'treated':len(treated),'controls':len(controls),
            'contrast':change(treated)-change(controls)}


def aggregate(cells):
    if not cells or len({(c['cohort'],c['period']) for c in cells})!=len(cells):
        raise ValueError('unique nonempty cells required')
    if any(type(c['treated']) is not int or c['treated']<=0 for c in cells):
        raise ValueError('positive treated weights required')
    return sum(F(c['contrast'])*c['treated'] for c in cells)/sum(c['treated'] for c in cells)


def drift_bounds(contrast, horizon, max_per_period):
    if type(horizon) is not int or horizon<1 or F(max_per_period)<0:
        raise ValueError('invalid sensitivity parameters')
    radius=horizon*F(max_per_period)
    return F(contrast)-radius,F(contrast)+radius


def beta_tail(success, failure, a, b, threshold):
    """P(p > threshold | data) for positive integer Beta prior shapes."""
    if any(type(x) is not int for x in (success,failure,a,b)) or min(success,failure)<0 or min(a,b)<1:
        raise ValueError('invalid counts or prior')
    q=F(threshold)
    if not 0<=q<=1: raise ValueError('threshold out of range')
    A,B=a+success,b+failure
    n=A+B-1
    if n>500: raise ValueError('bounded exact arithmetic teaching example')
    return sum(F(comb(n,j))*q**j*(1-q)**(n-j) for j in range(A))


def e_path(observations,p0,p1):
    """Likelihood-ratio e-process for conditional Bernoulli mean <= p0."""
    p0,p1=F(p0),F(p1)
    if not 0<p0<p1<1: raise ValueError('require 0 < p0 < p1 < 1')
    wealth=F(1); path=[]
    for y in observations:
        if type(y) is not int or y not in (0,1): raise ValueError('complete binary observations required')
        wealth*=p1/p0 if y else (1-p1)/(1-p0)
        path.append(wealth)
    return path


def crossing(path,alpha):
    alpha=F(alpha)
    if not 0<alpha<1: raise ValueError('invalid alpha')
    return next((i for i,e in enumerate(path,1) if e>=1/alpha),None)


def fixture():
    units=[Unit('early',1,(20,25,30,35)),Unit('late',2,(30,33,38,41)),Unit('never',None,(40,43,46,49))]
    cells=[group_time(units,g,t) for g,t in [(1,1),(1,2),(1,3),(2,2),(2,3)]]
    posterior={str((a,b)):float(beta_tail(16,4,a,b,F(7,10))) for a,b in [(1,1),(7,3),(10,10)]}
    path=e_path([1]*8+[0]*8,F(1,2),F(4,5))
    return {'cells':cells,'treated_cell_weighted_contrast':aggregate(cells),
            'drift_bound_early_period3':drift_bounds(cells[2]['contrast'],3,F(1,2)),
            'posterior_probability_above_70_percent':posterior,
            'e_after_8':float(path[7]),'e_after_16':float(path[-1]),
            'first_crossing_alpha_05':crossing(path,F(1,20))}

if __name__=='__main__':
    print(json.dumps(fixture(),default=str,indent=2))
