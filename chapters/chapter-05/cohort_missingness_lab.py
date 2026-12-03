"""Synthetic companion: a fixed roster, informative missingness and lifecycle invalidation."""
from dataclasses import dataclass
from fractions import Fraction
import json

@dataclass(frozen=True)
class Cell:
    team: str
    eligible: int
    observed: int
    failures: int
    def __post_init__(self):
        if not self.team or any(type(x) is not int for x in (self.eligible,self.observed,self.failures)) or not 0 <= self.failures <= self.observed <= self.eligible or self.eligible == 0:
            raise ValueError('invalid cell')

def index(rows, roster):
    rows=list(rows); roster=list(roster)
    by={r.team:r for r in rows}
    if len(by)!=len(rows) or len(set(roster))!=len(roster) or set(by)!=set(roster) or not roster:
        raise ValueError('roster mismatch')
    return by

def estimate(rows, roster):
    by=index(rows,roster)
    n=sum(r.eligible for r in by.values()); o=sum(r.observed for r in by.values()); f=sum(r.failures for r in by.values())
    return {'coverage':Fraction(o,n),'observed_rate':Fraction(f,o) if o else None,
            'lower':Fraction(f,n),'upper':Fraction(f+n-o,n),'complete':o==n}

def compare(before,after,roster):
    roster=tuple(roster); a=index(before,roster); b=index(after,roster)
    x=estimate(a.values(),roster); y=estimate(b.values(),roster)
    return {'lower_change':y['lower']-x['upper'],'upper_change':y['upper']-x['lower'],
            'equal_team_change':sum((Fraction(b[k].failures,b[k].eligible)-Fraction(a[k].failures,a[k].eligible) for k in roster),Fraction(0))/len(roster) if x['complete'] and y['complete'] else None,
            'fixed_baseline_weight_change':sum((a[k].eligible*(Fraction(b[k].failures,b[k].eligible)-Fraction(a[k].failures,a[k].eligible)) for k in roster),Fraction(0))/sum(r.eligible for r in a.values()) if x['complete'] and y['complete'] else None}

def release_current(dependencies, current_generations, revoked):
    """A local eligibility predicate only. No storage, identity or transport claims."""
    return bool(dependencies) and all(k in current_generations and current_generations[k]==v and k not in revoked for k,v in dependencies.items())

def demo():
    roster=['A','B']; a=[Cell('A',900,900,90),Cell('B',100,100,30)]; b=[Cell('A',100,100,8),Cell('B',900,900,252)]
    missing=[Cell('A',100,100,8),Cell('B',900,300,84)]
    def norm(d): return {k:float(v) if isinstance(v,Fraction) else v for k,v in d.items()}
    return {'baseline':norm(estimate(a,roster)), 'complete_followup':norm(estimate(b,roster)), 'complete_change':norm(compare(a,b,roster)), 'incomplete_followup':norm(estimate(missing,roster)), 'incomplete_change':norm(compare(a,missing,roster)), 'stale_export_eligible':release_current({'source':1},{'source':2},set())}
if __name__=='__main__': print(json.dumps(demo(),indent=2))
