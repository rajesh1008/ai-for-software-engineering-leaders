"""Synthetic Chapter 2 preparation: separate joint change from component contrasts.
No real assignment, causal identification, model calls or economic observation.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import json

@dataclass(frozen=True)
class Observation:
    key: str
    ai: bool
    small_pr: bool
    cost: F | None
    horizon: str = 'quarter'
    population: str = 'eligible-work-v1'
    currency: str = 'USD'


def contrast(rows, *, assignment_reviewed=False):
    """Descriptive cell means; flag even complete contrasts as conditional.
    Equal cell weighting defines the estimand, not pooled sample weighting.
    Missing cell/outcome prevents the factorial decomposition.
    """
    groups = {(a,p): [] for a in (False,True) for p in (False,True)}
    seen=set(); basis=None
    for row in rows:
        if not row.key or row.key in seen:
            raise ValueError('missing or duplicate observation key')
        seen.add(row.key)
        if type(row.ai) is not bool or type(row.small_pr) is not bool:
            raise ValueError('invalid intervention flag')
        key=(row.horizon,row.population,row.currency)
        if not all(key) or (basis is not None and key!=basis):
            raise ValueError('incompatible comparison basis')
        basis=key
        cost=None if row.cost is None else F(row.cost)
        if cost is not None and cost<0: raise ValueError('negative cost')
        groups[row.ai,row.small_pr].append(cost)
    means={k: (sum(v,F(0))/len(v) if v and None not in v else None) for k,v in groups.items()}
    label=lambda k: f'{int(k[0])}{int(k[1])}'
    a,b,c,d=(means[k] for k in [(False,False),(True,False),(False,True),(True,True)])
    result={'cell_counts':{label(k):len(v) for k,v in groups.items()},
            'cell_missing_outcomes':{label(k):v.count(None) for k,v in groups.items()},
            'cell_cost_means':{label(k):None if v is None else str(v) for k,v in means.items()},
            'joint_cost_reduction':None if a is None or d is None else str(a-d),
            'component_contrasts':None,'causal_claim_authorised':False}
    if None not in (a,b,c,d):
        result['component_contrasts']={
            'ai_without_pr_policy':str(a-b),'ai_with_pr_policy':str(c-d),
            'pr_policy_without_ai':str(a-c),'pr_policy_with_ai':str(b-d),
            'interaction_on_cost_reduction_scale':str((c-d)-(a-b)),
            'ai_equal_weight_contrast':str(((a-b)+(c-d))/2),
            'pr_equal_weight_contrast':str(((a-c)+(b-d))/2)}
    result['status']=('incomplete_cells' if result['component_contrasts'] is None else
                      'conditional_on_external_design_review' if assignment_reviewed else 'descriptive_only')
    return result


def fixture():
    cells=[Observation('control',False,False,F(1200)),Observation('ai',True,False,F(1000)),
           Observation('policy',False,True,F(1100)),Observation('both',True,True,F(700))]
    return {'synthetic':True,'joint_only':contrast([cells[0],cells[3]]),
            'complete_factorial':contrast(cells,assignment_reviewed=True)}

if __name__=='__main__': print(json.dumps(fixture(),indent=2))
