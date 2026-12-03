"""Synthetic exact additive query portfolio audit; no DP or release authorisation.
Fixed universe, snapshot, measure and audience. Production must establish scope,
complete history and authorisation externally. No model calls or real staff data.
"""
from fractions import Fraction
import json


def rank(rows, n):
    a = [[Fraction(x) for x in r] for r in rows]
    k = 0
    for j in range(n):
        pivot = next((i for i in range(k, len(a)) if a[i][j]), None)
        if pivot is None:
            continue
        a[k], a[pivot] = a[pivot], a[k]
        v = a[k][j]
        a[k] = [x / v for x in a[k]]
        for i in range(k+1, len(a)):
            v = a[i][j]
            a[i] = [x-v*y for x,y in zip(a[i],a[k])]
        k += 1
    return k


def audit(universe, prior, candidate, *, history_complete, minimum=5):
    """Detect exact singleton reconstruction from linear sums over fixed unknowns.
    Return only counts and reasons (not contributor IDs); not a general privacy test.
    Prior and candidate are membership lists for the SAME immutable snapshot/measure.
    """
    if not universe or len(set(universe)) != len(universe) or any(not isinstance(x,str) or not x for x in universe):
        raise ValueError('invalid universe')
    if type(minimum) is not int or minimum < 5:
        raise ValueError('invalid minimum')
    n = len(universe)
    def row(group):
        s = set(group)
        if not s or len(s) != len(group) or not s <= set(universe):
            raise ValueError('invalid membership')
        return [int(x in s) for x in universe]
    old = [row(g) for g in prior]
    new = row(candidate)
    matrix = old + [new]
    r = rank(matrix,n)
    def singletons(rows):
        base = rank(rows,n)
        return sum(rank(rows+[[int(i==j) for i in range(n)]],n)==base for j in range(n))
    before, after = singletons(old), singletons(matrix)
    reasons=[]
    if history_complete is not True:
        reasons.append('history_unverified')
    if any(sum(x)<minimum for x in matrix):
        reasons.append('small_cohort')
    if after:
        reasons.append('singleton_in_span')
    return {'prior_rank':rank(old,n),'combined_rank':r,'prior_isolatable':before,
            'combined_isolatable':after,'reasons':reasons,
            'status':'withhold' if reasons else 'eligible_for_review',
            'release_authority':False}


def run():
    u = tuple('abcdefghijk')
    # All three groups contain at least five members. None differs from another by one.
    a = tuple('abcde'); b = tuple('fghij'); c = tuple('abcdefghijk')
    return {'synthetic':True,'model_calls':0,'first':audit(u,[],a,history_complete=True),
            'second':audit(u,[a],b,history_complete=True),
            'third':audit(u,[a,b],c,history_complete=True),
            'missing_history':audit(u,[],c,history_complete=False)}

if __name__=='__main__':
    print(json.dumps(run(),indent=2))
