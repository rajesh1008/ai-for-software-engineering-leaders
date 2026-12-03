"""Reconstructed synthetic C051-style quarterly illustration; not recovered historical bytes."""
from math import sqrt
from random import Random
from statistics import mean
import json


def fixture():
    rows=[]
    # The exact team distributions are newly stipulated, not previously observed.
    for q, cycle, review, rework, failures, suggestions in [
        (1,103,19,140,364,0),(2,102,20,154,350,0),
        (3,100,19.99,168,350,0),(4,91,23.99,210,497,52500)]:
        for i in range(14):
            def share(n): return n//14+(i<n%14)
            rows.append(dict(team=f'T{i+1:02}',quarter=q,merged=100,deployments=500,
                cycle_hours=100*(cycle+(i-6.5)*.4),review_hours=100*(review+(i-6.5)*.2),
                mature=100,reworked=share(rework),failed=share(failures),suggestions=share(suggestions)))
    return rows


def validate(rows):
    seen=set()
    for r in rows:
        key=(r['team'],r['quarter'])
        if key in seen: raise ValueError('duplicate team-period')
        seen.add(key)
        if r['quarter'] not in range(1,5): raise ValueError('quarter')
        for k in ('merged','deployments','mature','reworked','failed','suggestions'):
            if type(r[k]) is not int or r[k]<0: raise ValueError(k)
        if not 0<=r['reworked']<=r['mature']<=r['merged'] or r['failed']>r['deployments']: raise ValueError('denominator')
        if r['cycle_hours']<0 or not 0<=r['review_hours']<=r['cycle_hours']: raise ValueError('duration')
    if seen!={(f'T{i:02}',q) for i in range(1,15) for q in range(1,5)}: raise ValueError('inventory coverage')


def wilson(k,n,z=1.959963984540054):
    if not 0<=k<=n or n<=0: raise ValueError('invalid binomial count')
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d
    h=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return max(0,c-h),min(1,c+h)


def dashboard(rows):
    validate(rows); out={}
    for q in range(1,5):
        sub=[r for r in rows if r['quarter']==q]
        def total(k):return sum(r[k] for r in sub)
        out[q]=dict(merged=total('merged'),deployments=total('deployments'),accepted_suggestions=total('suggestions'),
             mean_cycle=round(total('cycle_hours')/total('merged'),6),mean_review=round(total('review_hours')/total('merged'),6),
             rework=total('reworked')/total('mature'),cfr=total('failed')/total('deployments'),
             cfr_wilson=wilson(total('failed'),total('deployments')))
    return out


def paired_bootstrap(rows, draws=4000, seed=53):
    validate(rows)
    if draws<100:raise ValueError('insufficient draws')
    lookup={(r['team'],r['quarter']):r for r in rows}; teams=sorted({r['team'] for r in rows}); rng=Random(seed)
    def difference(t):
        a,b=lookup[t,3],lookup[t,4]
        return b['failed']/b['deployments']-a['failed']/a['deployments']
    ds=[difference(t) for t in teams]
    sample=sorted(mean(rng.choices(ds,k=len(ds))) for _ in range(draws))
    return dict(equal_team_delta=mean(ds), lower=sample[int(.025*draws)],upper=sample[int(.975*draws)],draws=draws,seed=seed)


def rework_state(merged_day, cutoff, events, complete):
    if cutoff<merged_day:raise ValueError('cutoff precedes merge')
    if any(e<merged_day for e in events):raise ValueError('event precedes merge')
    if cutoff<merged_day+14:return 'immature'
    if any(merged_day<=e<=merged_day+14 and e<=cutoff for e in events):return 'reworked'
    return 'not_reworked' if complete else 'unknown'


def promotion(expected_head, proposed_head, checked_head, approved_head, *, checks_pass, authority_verified):
    return bool(expected_head==proposed_head==checked_head==approved_head and checks_pass and authority_verified and expected_head)

if __name__=='__main__':
    rows=fixture(); print(json.dumps({'provenance':'synthetic reconstruction; no real telemetry or model calls','quarters':dashboard(rows),'paired_team_bootstrap':paired_bootstrap(rows)},indent=2))
