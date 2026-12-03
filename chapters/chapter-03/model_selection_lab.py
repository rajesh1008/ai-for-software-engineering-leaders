"""Synthetic paired benchmark. No model calls, tools or runtime authority."""
from dataclasses import dataclass
from fractions import Fraction as F
import json

@dataclass(frozen=True)
class Trial:
    task: str
    stratum: str
    config: str
    outcome: str  # accepted, failed, unresolved
    cost: int  # settled illustrative resource units


def instrument(kind, authoritative, authorised, budget):
    """Return proposal instrument, never an execution permission."""
    if not authorised or budget < 0:
        return 'blocked'
    if kind == 'record':
        return 'exact_lookup' if authoritative else 'unresolved'
    if kind == 'calculation':
        return 'deterministic' if authoritative else 'unresolved'
    if kind == 'hypothesis':
        return 'candidate_only' if budget > 0 else 'unresolved'
    return 'unresolved'


def evaluate(trials, tasks, weights, config):
    """Finite fixture bounds: unresolved is not a failure or success."""
    if set(tasks.values()) != set(weights) or any(w < 0 for w in weights.values()) or sum(weights.values()) != 1:
        raise ValueError('invalid target mix')
    by = {}
    for t in trials:
        if t.config != config:
            continue
        if t.task not in tasks or tasks[t.task] != t.stratum or t.task in by:
            raise ValueError('unexpected, mismatched or duplicate trial')
        if t.outcome not in {'accepted','failed','unresolved'} or type(t.cost) != int or t.cost < 0:
            raise ValueError('invalid trial')
        by[t.task] = t
    if set(by) != set(tasks):
        raise ValueError('missing trial; use explicit unresolved with settled cost')
    lo = hi = F(0)
    strata = {}
    for s,w in weights.items():
        rows = [t for t in by.values() if t.stratum == s]
        n = len(rows)
        a = sum(t.outcome == 'accepted' for t in rows)
        u = sum(t.outcome == 'unresolved' for t in rows)
        lo += w*F(a,n)
        hi += w*F(a+u,n)
        strata[s] = {'n':n,'accepted':a,'unresolved':u}
    total_cost = sum(t.cost for t in by.values())
    accepted = sum(t.outcome == 'accepted' for t in by.values())
    return {'lower':lo,'upper':hi,'cost':total_cost,'accepted':accepted,
            'cost_per_verified':F(total_cost,accepted) if accepted else None,'strata':strata}


def admit_cascade(remaining, settled, reserved, next_cap, clean, authorised):
    """Only prospective reservation check; not atomic distributed admission."""
    if any(type(v) != int or v < 0 for v in (remaining,settled,reserved,next_cap)):
        raise ValueError('invalid resource units')
    return bool(clean and authorised and next_cap > 0 and settled+reserved+next_cap <= remaining)


def fixture():
    tasks={**{f'R{i}':'routine' for i in range(1,7)},**{f'H{i}':'hard' for i in range(1,3)}}
    fast=['accepted']*6+['failed','unresolved']
    deep=['accepted']*4+['failed']*2+['accepted']*2
    rows=[Trial(k,s,c,o,cost) for c,oo,cost in [('fast',fast,2),('deep',deep,5)] for (k,s),o in zip(tasks.items(),oo)]
    return rows,tasks


def example():
    rows,tasks=fixture()
    mixes={'benchmark':{'routine':F(3,4),'hard':F(1,4)},'local':{'routine':F(1,4),'hard':F(3,4)}}
    return {m:{c:evaluate(rows,tasks,w,c) for c in ('fast','deep')} for m,w in mixes.items()}

if __name__=='__main__':
    print(json.dumps(example(),default=str,indent=2))
