"""Synthetic design exercises; not a production experiment allocator."""
from itertools import product
from fractions import Fraction as F
from statistics import mean
import json


def paired_randomisation(pairs):
    """Pairs (treated outcome, control outcome), equal pair weights, fair independent swaps."""
    if not pairs or len(pairs)>20: raise ValueError('require 1–20 complete pairs')
    d=[F(a)-F(b) for a,b in pairs]
    observed=mean(d)
    null=[mean([s*x for s,x in zip(signs,d)]) for signs in product((-1,1),repeat=len(d))]
    return observed,F(sum(abs(x)>=abs(observed) for x in null),len(null))


def wedge_contrasts(rows):
    """Balanced complete rectangular cluster-period observations. Descriptive contrasts only."""
    if not rows: raise ValueError('empty panel')
    cells={}
    for c,t,z,y in rows:
        if (c,t) in cells or z not in (0,1): raise ValueError('duplicate or invalid assignment')
        cells[c,t]=(z,F(y))
    cs=sorted({c for c,t in cells}); ts=sorted({t for c,t in cells})
    if len(cells)!=len(cs)*len(ts): raise ValueError('incomplete panel')
    for c in cs:
        seq=[cells[c,t][0] for t in ts]
        if seq!=sorted(seq) or seq[0]!=0 or seq[-1]!=1: raise ValueError('not a complete wedge')
    contrasts={}
    for t in ts:
        a=[cells[c,t][1] for c in cs if cells[c,t][0]]
        b=[cells[c,t][1] for c in cs if not cells[c,t][0]]
        if a and b: contrasts[t]=mean(a)-mean(b)
    if not contrasts: raise ValueError('no concurrent comparison')
    pooled=mean([y for z,y in cells.values() if z])-mean([y for z,y in cells.values() if not z])
    return pooled,contrasts,mean(contrasts.values())


def exposure_ht(bits, outcomes, lag):
    """Known iid fair assignments; HT contrast of all-1 versus all-0 histories."""
    if len(bits)!=len(outcomes) or not 0<=lag<len(bits) or any(z not in (0,1) for z in bits):
        raise ValueError('invalid complete sequence or lag')
    n=len(bits)-lag; k=lag+1; p=F(1,2**k)
    total=F(0); counts=[0,0]
    for t in range(lag,len(bits)):
        h=bits[t-lag:t+1]; y=F(outcomes[t])
        if all(h): total+=y/p; counts[1]+=1
        elif not any(h): total-=y/p; counts[0]+=1
    return total/n, counts


def fixture():
    pairs=[(6,8),(5,8),(9,10),(4,8)]
    panel=[(c,t,int(t>=start),20+3*t+2*int(t>=start)) for c,start in [('A',1),('B',2),('C',3)] for t in range(4)]
    bits=[0,0,1,1,0,1,0,0,1,1]
    outcomes=[10+2*z+3*(bits[t-1] if t else 0) for t,z in enumerate(bits)]
    d,p=paired_randomisation(pairs); pooled,periods,within=wedge_contrasts(panel)
    # Exhaustive design expectation, not the estimate from a single realised sequence.
    expectations={}
    for lag in (0,1,2):
        vals=[]
        for z in product((0,1),repeat=6):
            y=[10+2*b+3*(z[t-1] if t else 0) for t,b in enumerate(z)]
            vals.append(exposure_ht(z,y,lag)[0])
        expectations[lag]=mean(vals)
    return {'paired_difference':d,'sharp_null_p':p,'wedge_pooled':pooled,'wedge_concurrent':periods,'wedge_concurrent_average':within,'switchback_sequence':bits,'switchback_outcomes':outcomes,'realised_lag1_ht':exposure_ht(bits,outcomes,1),'design_expectations':expectations}

if __name__=='__main__': print(json.dumps(fixture(),default=str,indent=2))
