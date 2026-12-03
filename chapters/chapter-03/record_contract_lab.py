"""Fictional records; no model calls, no network or action execution."""
import json
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal
from field_lab import FIELDS, check

@dataclass(frozen=True)
class Record:
    tenant: str
    repository: str
    revision: str
    kind: str
    identity: str
    observed: int
    scopes: frozenset
    value: str
    score: int  # stipulated ranking, not a probability


def retrieve(records, *, tenant, repository, revision, kind, cutoff, max_age, scopes):
    if max_age < 0: raise ValueError('negative freshness window')
    eligible = [r for r in records if (r.tenant,r.repository,r.revision,r.kind)==(tenant,repository,revision,kind)
                and r.scopes <= scopes and 0 <= cutoff-r.observed <= max_age]
    keys = [(r.identity,r.observed) for r in eligible]
    if len(keys)!=len(set(keys)): raise ValueError('ambiguous source identity')
    return sorted(eligible,key=lambda r:(-r.score,r.identity,r.observed))


def strict_json(raw):
    def unique(pairs):
        result={}
        for key,value in pairs:
            if key in result: raise ValueError('duplicate JSON key')
            result[key]=value
        return result
    def reject_constant(value): raise ValueError('non-finite number')
    return json.loads(raw,object_pairs_hook=unique,parse_constant=reject_constant)


def score_raw(record, raw):
    """Count both value and source correctness without repairing proposals."""
    try:
        proposals=strict_json(raw)
        verdict=check(record,proposals)
    except (ValueError,TypeError,UnicodeError,RecursionError):
        return {'parse_valid':False,'opportunities':len(FIELDS),'value_matches':0,'provenance_matches':0,'supported':0,'abstentions':0,'verdicts':{f:'invalid_response' for f in FIELDS}}
    known_matches=provenance=0
    for f in FIELDS:
        p=proposals.get(f)
        if verdict[f] in ('invalid_shape','missing_output'): continue
        if p['value'] is not None and record[f] is not None and p['value']==record[f]:
            known_matches+=1
            if p['revision']==record['revision'] and p['field']==f: provenance+=1
    return {'parse_valid':True,'opportunities':len(FIELDS),'value_matches':known_matches,'provenance_matches':provenance,'supported':sum(v=='supported_exact_value' for v in verdict.values()),'abstentions':sum(v=='appropriate_abstention' for v in verdict.values()),'verdicts':verdict}


def selective_metrics(examples, threshold):
    """Scores and binary outcomes are stipulated; no calibration is fitted."""
    threshold=Decimal(str(threshold))
    if not threshold.is_finite() or not 0<=threshold<=1: raise ValueError('threshold outside unit interval')
    rows=[(Decimal(str(p)),y) for p,y in examples]
    if not rows or any(not p.is_finite() or not 0<=p<=1 or type(y) is not int or y not in (0,1) for p,y in rows): raise ValueError('invalid observations')
    accepted=[y for p,y in rows if p>=threshold]
    errors=sum(1-y for y in accepted)
    return {'eligible':len(rows),'accepted':len(accepted),'errors':errors,'coverage':len(accepted)/len(rows),'selective_error':errors/len(accepted) if accepted else None,'unconditional_accepted_error':errors/len(rows),'brier':float(sum((p-y)**2 for p,y in rows)/len(rows))}


def demo():
    records=[Record('H','payments','b','test','valid',95,frozenset({'read'}),'passed',55),Record('H','payments','a','test','old-revision',99,frozenset({'read'}),'passed',100),Record('O','payments','b','test','other-tenant',99,frozenset({'read'}),'passed',99),Record('H','payments','b','test','restricted',99,frozenset({'admin'}),'passed',98),Record('H','payments','b','test','future',101,frozenset({'read'}),'passed',97),Record('H','payments','b','test','stale',79,frozenset({'read'}),'passed',96)]
    permitted=retrieve(records,tenant='H',repository='payments',revision='b',kind='test',cutoff=100,max_age=20,scopes=frozenset({'read'}))
    record={'revision':'b','pipeline':'failed','review':'changes_requested','incident':None}
    # Independent hand-authored raw responses; not generated from expected answers.
    candidates={'summary':'{"pipeline":{"value":"failed","revision":"a","field":"pipeline"},"review":{"value":"approved","revision":"b","field":"review"}}','unknowns':'{"pipeline":{"value":"failed","revision":"b","field":"pipeline"},"review":{"value":"changes_requested","revision":"b","field":"review"},"incident":{"value":null,"revision":"b","field":"incident"}}','evidence':'{"pipeline":{"value":"failed","revision":"b","field":"pipeline"},"pipeline":{"value":"passed","revision":"b","field":"pipeline"}}'}
    observations=[(.95,1),(.9,0),(.85,1),(.8,1),(.7,0),(.65,1),(.6,0),(.55,1)]
    return {'synthetic':True,'model_calls':0,'retrieved':[r.identity for r in permitted],'raw_candidates':candidates,'scores':{k:score_raw(record,v) for k,v in candidates.items()},'thresholds':{str(t):selective_metrics(observations,t) for t in (.5,.8,1)}}

if __name__=='__main__': print(json.dumps(demo(),indent=2))
