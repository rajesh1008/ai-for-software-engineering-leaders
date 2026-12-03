"""Twenty fictional snapshot records; deterministic exact-field check only."""
import json
from collections import Counter
FIELDS=('pipeline','review','incident')

def fixture():
    return [dict(revision=f'fictional-rev-{i:02}', pipeline=None if i in (4,12) else ('failed' if i%5==0 else 'passed'), review=None if i%4==0 else ('changes_requested' if i%3==0 else 'approved'), incident=None if i%2==0 else f'fictional-incident-{i:02}') for i in range(1,21)]


def check(record, proposals):
    if set(record) != {'revision',*FIELDS} or not record['revision']:
        raise ValueError('invalid authoritative snapshot')
    if not isinstance(proposals,dict) or set(proposals)-set(FIELDS):
        raise ValueError('invalid proposed fields')
    result={}
    for f in FIELDS:
        known=record[f]; proposal=proposals.get(f)
        if proposal is None:
            result[f]='missing_output'; continue
        if not isinstance(proposal,dict) or set(proposal)!={'value','revision','field'}:
            result[f]='invalid_shape'; continue
        v=proposal['value']
        if v is not None and not isinstance(v,str):
            result[f]='invalid_shape'; continue
        if v is None:
            result[f]='appropriate_abstention' if known is None else 'omission'; continue
        if known is None:
            result[f]='unsupported_value'; continue
        if v!=known:
            result[f]='value_mismatch'; continue
        if proposal['revision']!=record['revision'] or proposal['field']!=f:
            result[f]='provenance_mismatch'; continue
        result[f]='supported_exact_value'
    return result


def authored_candidate(record):
    return {f:{'value':record[f],'revision':record['revision'],'field':f} for f in FIELDS}


def demo():
    records=fixture(); candidates=[authored_candidate(r) for r in records]
    candidates[3]['pipeline']['value']='passed'  # absent source field
    candidates[0]['review']['revision']='fictional-rev-02'
    candidates[1]['pipeline']['value']='failed'
    candidates[2]['review']['value']=None
    del candidates[4]['incident']
    rows=[check(r,c) for r,c in zip(records,candidates)]
    return {'synthetic':True,'model_calls':0,'candidate_origin':'manually constructed checker test','records':records,'candidates':candidates,'field_results':rows,'counts':dict(Counter(v for row in rows for v in row.values()))}

if __name__=='__main__': print(json.dumps(demo(),indent=2))
