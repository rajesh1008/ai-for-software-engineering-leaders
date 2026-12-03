"""Synthetic fixed-cohort product experiment evidence; not an inference or release engine."""
from dataclasses import dataclass
from fractions import Fraction as F
import json

@dataclass(frozen=True)
class Assignment:
    unit: str
    arm: str
    segment: str

@dataclass(frozen=True)
class Observation:
    unit: str
    experiment: str
    revision: str
    success: bool | None
    harm: bool | None


def bounds(values):
    n = len(values)
    if not n:
        raise ValueError('empty cohort')
    lo = sum(v is True for v in values)
    return F(lo,n), F(lo+sum(v is None for v in values),n)


def assess(assignments, observations, experiment, revision, segments, minimum_gain=F(1,10), max_harm=F(1,10)):
    if not segments or len(set(segments)) != len(segments):
        raise ValueError('invalid segments')
    if not 0 <= minimum_gain <= 1 or not 0 <= max_harm <= 1:
        raise ValueError('invalid thresholds')
    registry = {}
    for a in assignments:
        if not a.unit or a.unit in registry or a.arm not in ('control','candidate') or a.segment not in segments:
            raise ValueError('invalid assignment')
        registry[a.unit] = a
    observed = {}
    for o in observations:
        if o.experiment != experiment or o.revision != revision:
            continue
        if o.unit not in registry or any(v is not None and type(v) is not bool for v in (o.success,o.harm)):
            raise ValueError('invalid observation')
        if o.unit in observed and observed[o.unit] != o:
            raise ValueError('conflicting observation; adjudication required')
        observed[o.unit] = o
    result = {}
    for s in segments:
        arms = {}
        for arm in ('control','candidate'):
            ids = [a.unit for a in registry.values() if a.arm == arm and a.segment == s]
            records = [observed.get(i) for i in ids]
            arms[arm] = {'n':len(ids), 'success':bounds([r.success if r else None for r in records]), 'harm':bounds([r.harm if r else None for r in records])}
        c,t = arms['control'],arms['candidate']
        delta = (t['success'][0]-c['success'][1],t['success'][1]-c['success'][0])
        # Absolute candidate harm ceiling, not relative harm or causal inference.
        h = t['harm']
        if h[0] > max_harm:
            decision = 'STOP_GUARDRAIL'
        elif h[1] > max_harm:
            decision = 'HOLD_HARM_UNRESOLVED'
        elif delta[1] < minimum_gain:
            decision = 'RECONSIDER_HYPOTHESIS'
        elif delta[0] < minimum_gain:
            decision = 'HOLD_OUTCOME_UNRESOLVED'
        else:
            decision = 'ELIGIBLE_FOR_PRODUCT_REVIEW'
        result[s] = {'arms':arms,'delta':delta,'decision':decision}
    return result


def fixture():
    assignments=[]; observations=[]
    # Each arm has ten opportunities, including non-observed outcomes.
    for s in ('desk','field'):
        for arm in ('control','candidate'):
            for i in range(10):
                unit=f'{s}-{arm}-{i}'
                assignments.append(Assignment(unit,arm,s))
                success = i < (5 if arm=='control' else 8)
                harm = False
                if s=='field' and arm=='candidate':
                    if i in (0,1): harm=True
                    if i in (8,9): success=None
                if s=='desk' and arm=='candidate' and i==9: success=None; harm=None
                observations.append(Observation(unit,'handover','v1',success,harm))
    return assignments,observations


def demo():
    a,o=fixture()
    return assess(a,o,'handover','v1',('desk','field'))

if __name__=='__main__':
    print(json.dumps(demo(),default=str,indent=2))
