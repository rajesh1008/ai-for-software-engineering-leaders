"""Independent fictional sensitivity fixture; no workforce records or model calls."""
from dataclasses import dataclass, replace
from fractions import Fraction as F
from statistics import mean
from random import Random
import json

@dataclass(frozen=True)
class Team:
    name: str
    count: int
    before: int
    after: int

def fixture():
    return [Team(f'S{i+1:02}', 50+10*i, 80+3*i, 80+3*i+d) for i,d in enumerate([-22,-18,-15,-12,-10,-8,-6,-4,-2,0,2,5,10,15])]

def sensitivity(rows, draws=4000, seed=62):
    if len(rows)<2 or len({r.name for r in rows})!=len(rows) or any(not r.name or type(r.count) is not int or r.count<=0 or type(r.before) is not int or type(r.after) is not int or min(r.before,r.after)<0 for r in rows): raise ValueError('invalid roster')
    if type(draws) is not int or draws<100: raise ValueError('invalid draws')
    def effect(rs): return sum(r.count*(r.after-r.before) for r in rs)/sum(r.count for r in rs)
    rng=Random(seed); samples=sorted(effect(rng.choices(rows,k=len(rows))) for _ in range(draws)); point=effect(rows)
    leave=[effect([r for r in rows if r.name!=x.name]) for x in rows]
    return dict(teams=len(rows),draws=draws,seed=seed,weighted_delta=point,equal_team_delta=mean(r.after-r.before for r in rows),percentile_range=[samples[int(.025*(draws-1))],samples[int(.975*(draws-1))]],leave_one_out_range=[min(leave),max(leave)],causal=False)

def mean_bounds(total, observed, observed_sum, cap=None):
    if type(total) is not int or type(observed) is not int or not 0<=observed<=total or total<=0 or type(observed_sum) is not int or observed_sum<0 or (not observed and observed_sum): raise ValueError('invalid inventory')
    if cap is not None and (type(cap) is not int or cap<0 or observed_sum>observed*cap): raise ValueError('invalid cap or sum')
    lower=F(observed_sum,total)
    return lower, lower if total==observed else None if cap is None else F(observed_sum+(total-observed)*cap,total)

@dataclass(frozen=True)
class Remediation:
    field:str
    generation:int
    owner:str
    reviewer:str
    evidence:str=''
    state:str='red'

def submit(r, actor, generation, evidence):
    if r.state!='red' or actor!=r.owner or generation!=r.generation or not evidence or r.owner==r.reviewer: raise ValueError('invalid submission')
    return replace(r,evidence=evidence,state='candidate')

def approve(r, actor, generation, evidence, checks_pass):
    if r.state!='candidate' or actor!=r.reviewer or actor==r.owner or generation!=r.generation or evidence!=r.evidence or checks_pass is not True: raise ValueError('invalid approval')
    return replace(r,state='ready')

def invalidate(r):
    return replace(r,generation=r.generation+1,evidence='',state='red')

def demo():
    r=Remediation('review-export',1,'source-owner','independent-steward'); candidate=submit(r,'source-owner',1,'fixture-digest'); ready=approve(candidate,'independent-steward',1,'fixture-digest',True)
    bounds=mean_bounds(100,80,4800,240); unbounded=mean_bounds(100,80,4800)
    return {'provenance':'synthetic separate stress test','panel':sensitivity(fixture()),'bounded_hours':[float(x) for x in bounds],'uncapped_hours':[float(unbounded[0]),None],'remediation':[r.state,candidate.state,ready.state,invalidate(ready).state]}
if __name__=='__main__': print(json.dumps(demo(),indent=2))
