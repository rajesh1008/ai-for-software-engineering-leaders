"""Synthetic Chapter 2: manifest reconciliation and comparable renewal bounds.
No model calls, real finance records, or procurement authorisation.
"""
from fractions import Fraction as F
import json


def reconcile(expected, observed, links):
    """Expected keys from independent source inventory; links allocate activity to work."""
    if len(expected)!=len(set(expected)) or any(not k for k in expected):
        raise ValueError('invalid expected manifest')
    originals={}
    for key, hours in observed:
        if not key or key in originals or (hours is not None and F(hours)<0):
            raise ValueError('invalid observation')
        originals[key]=None if hours is None else F(hours)
    allocations={}; pairs=set(); by_work={}
    for key, work, hours in links:
        if key not in originals or originals[key] is None or not work or (key,work) in pairs or F(hours)<=0:
            raise ValueError('invalid activity link')
        pairs.add((key,work)); h=F(hours)
        allocations[key]=allocations.get(key,F(0))+h
        if allocations[key]>originals[key]: raise ValueError('overallocated activity')
        by_work[work]=by_work.get(work,F(0))+h
    missing=sorted(set(expected)-originals.keys()); unexpected=sorted(originals.keys()-set(expected))
    unknown=sorted(k for k,h in originals.items() if h is None)
    residual={k:str(h-allocations.get(k,0)) for k,h in originals.items() if h is not None and h!=allocations.get(k,0)}
    return {'missing':missing,'unexpected':unexpected,'unknown':unknown,'unassigned_hours':residual,
            'identified_hours_by_work':{k:str(v) for k,v in sorted(by_work.items())},
            'complete':not (missing or unexpected or unknown or residual)}


def compare(options, basis):
    """Each cost interval is an undiscounted cash total over the same one-quarter basis.
    All amounts nonnegative; unknown upper bounds remain unbounded. Gate independent.
    """
    categories={'commitment','usage','verification','transition','residual'}
    result={}
    for name, option_basis, gate, costs in options:
        if not name or name in result or option_basis!=basis or gate not in ('pass','fail','unknown') or set(costs)!=categories:
            raise ValueError('incomparable option')
        low=F(0); high=F(0)
        for lo,hi in costs.values():
            lo=F(lo); hi=None if hi is None else F(hi)
            if lo<0 or (hi is not None and hi<lo): raise ValueError('invalid interval')
            low+=lo; high=None if high is None or hi is None else high+hi
        result[name]=(gate,low,high)
    if 'retain' not in result: raise ValueError('missing comparator')
    _,bl,bh=result['retain']; rows={}
    for name,(gate,lo,hi) in result.items():
        delta_low=None if hi is None else bl-hi; delta_high=None if bh is None else bh-lo
        rows[name]={'gate':gate,'cost_low':str(lo),'cost_high':None if hi is None else str(hi),
                    'saving_low':None if delta_low is None else str(delta_low),
                    'saving_high':None if delta_high is None else str(delta_high),
                    'strictly_cheaper_under_bounds':name!='retain' and gate=='pass' and delta_low is not None and delta_low>0}
        if name=='retain': rows[name].update(saving_low='0',saving_high='0')
    return {'basis':basis,'options':rows,'renewal_authorised':False}


def transition_threshold(baseline, other_costs):
    if F(baseline)<0 or F(other_costs)<0: raise ValueError('negative costs')
    return F(baseline)-F(other_costs)


def fixture():
    basis='USD|2026-08-01/2026-11-01|cash|undiscounted'
    return {'synthetic':True,'activity':reconcile(['act-C','act-E'],[('act-C',12)], [('act-C','w1',3),('act-C','w2',3),('act-C','incident-i1',6)]),
      'renewal':compare([('retain',basis,'pass',{'commitment':(3000,3000),'usage':(200,200),'verification':(400,400),'transition':(0,0),'residual':(100,100)}),
                         ('switch',basis,'unknown',{'commitment':(2400,2400),'usage':(150,350),'verification':(400,600),'transition':(100,500),'residual':(100,100)}),
                         ('unbounded',basis,'unknown',{'commitment':(2400,2400),'usage':(150,None),'verification':(400,600),'transition':(100,500),'residual':(100,100)})],basis),
      'transition_switching_value_at_other_costs_3250':str(transition_threshold(3700,3250))}

if __name__=='__main__': print(json.dumps(fixture(),indent=2))
