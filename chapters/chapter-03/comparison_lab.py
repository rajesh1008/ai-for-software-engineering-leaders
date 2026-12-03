"""Synthetic, deterministic comparison worksheet. No model invocation."""
import json
from collections import Counter
from field_lab import fixture, FIELDS, authored_candidate


def key_inventory(records):
    keys=[(r['revision'], f) for r in records for f in FIELDS]
    if len(keys)!=len(set(keys)):
        raise ValueError('duplicate expected opportunity')
    return dict(((r['revision'], f),r[f]) for r in records for f in FIELDS)


def score(records, responses):
    expected=key_inventory(records)
    revisions={r['revision'] for r in records}
    if not isinstance(responses,dict) or set(responses)-revisions:
        raise ValueError('unexpected revision')
    outcomes={}
    for (rev,field),truth in expected.items():
        response=responses.get(rev,{})
        if not isinstance(response,dict) or set(response)-set(FIELDS):
            raise ValueError('unexpected field or response shape')
        if field not in response:
            outcome='missing'
        else:
            claim=response[field]
            if not isinstance(claim,dict) or set(claim)!={'value','revision','field'} or (claim['value'] is not None and not isinstance(claim['value'],str)):
                outcome='invalid'
            elif claim['value'] is None:
                outcome='abstain_correct' if truth is None else 'abstain_known'
            elif truth is None:
                outcome='invented'
            elif claim['value']!=truth:
                outcome='wrong'
            elif claim['revision']!=rev or claim['field']!=field:
                outcome='value_only'
            else:
                outcome='supported'
        outcomes[(rev,field)]=outcome
    c=Counter(outcomes.values())
    n=len(expected); known=sum(v is not None for v in expected.values())
    return {'opportunities':n,'known':known,'unknown':n-known,'counts':dict(c),
            'value_correct':c['supported']+c['value_only'], 'supported':c['supported'],
            'asserted':sum(c[k] for k in ('supported','value_only','wrong','invented')),
            'fully_resolved':c['supported']+c['abstain_correct']},outcomes


def paired(left,right):
    if left.keys()!=right.keys(): raise ValueError('unmatched opportunity keys')
    good={'supported','abstain_correct'}
    return dict(Counter(('both' if left[k] in good and right[k] in good else 'left_only' if left[k] in good else 'right_only' if right[k] in good else 'neither') for k in left))


def reconcile_labels(records, annotation):
    """Compare a second label file to source truth, never silently adjudicate."""
    expected=key_inventory(records)
    if set(annotation)-set(expected): raise ValueError('unexpected annotation key')
    return {'missing':[list(k) for k in expected if k not in annotation],
            'disagreements':[list(k) for k,v in expected.items() if k in annotation and annotation[k]!=v]}


def demo():
    rows=fixture()
    # Explicit authored comparison, not model outputs. A/B mimic missing provenance;
    # C deliberately omits a whole response and contains two unsupported claims.
    a={r['revision']:{f:{'value':r[f], 'revision':None,'field':None} for f in FIELDS} for r in rows}
    b={r['revision']:{f:{'value':r[f], 'revision':None,'field':None} for f in FIELDS} for r in rows}
    a['fictional-rev-04']['pipeline']['value']='passed'
    b['fictional-rev-03']['review']['value']=None
    c={r['revision']:authored_candidate(r) for r in rows}
    del c['fictional-rev-20']
    c['fictional-rev-04']['pipeline']['value']='passed'
    c['fictional-rev-01']['review']['revision']='fictional-rev-02'
    results={}; classifications={}
    for name,responses in [('A',a),('B',b),('C',c)]:
        results[name],classifications[name]=score(rows,responses)
    annotation=key_inventory(rows); annotation[('fictional-rev-04','pipeline')]='passed'; del annotation[('fictional-rev-12','pipeline')]
    return {'synthetic':True,'model_calls':0,'origin':'author-constructed candidate and second-label error fixtures; not independent human annotation', 'summary':results,'paired_B_C':paired(classifications['B'],classifications['C']), 'annotation_reconciliation':reconcile_labels(rows,annotation),'field_results':{n:[{'revision':k[0],'field':k[1],'outcome':v} for k,v in d.items()] for n,d in classifications.items()}}

if __name__=='__main__': print(json.dumps(demo(),indent=2))
