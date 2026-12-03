"""Synthetic release-evidence projection; no runtime permission or identity claims."""
from dataclasses import dataclass, asdict, replace
import json

@dataclass(frozen=True)
class Criterion:
    requirement: str
    revision: int
    criterion: str
    test_digest: str
    approved: bool

@dataclass(frozen=True)
class Link:
    requirement: str
    revision: int
    criterion: str
    artifact: str
    component: str
    reviewed: bool

@dataclass(frozen=True)
class Result:
    event: str
    requirement: str
    revision: int
    criterion: str
    artifact: str
    test_digest: str
    environment: str
    independent: bool
    verdict: str


def assess(criteria, links, results, revisions, artifact, environment):
    """Require an approved criterion, reviewed link and matching independent result.

    Revisions must be selected by a trusted baseline outside this projection.
    Distinct verdicts for one criterion/configuration are unresolved, not averaged.
    """
    if not revisions or not artifact or not environment:
        raise ValueError('explicit release baseline required')
    if any(not k or type(v) is not int or v < 1 for k,v in revisions.items()):
        raise ValueError('invalid baseline revision')
    selected = {}
    for c in criteria:
        if c.requirement not in revisions or revisions[c.requirement] != c.revision:
            continue
        key = c.requirement, c.revision, c.criterion
        if key in selected or not c.criterion or not c.test_digest:
            raise ValueError('duplicate or incomplete criterion')
        selected[key] = c
    if set(revisions) != {k[0] for k in selected}:
        raise ValueError('requirement without criterion')
    events = {}
    for r in results:
        if not r.event or r.verdict not in ('PASS','FAIL','UNRESOLVED'):
            raise ValueError('invalid result')
        if r.event in events and events[r.event] != r:
            raise ValueError('conflicting event identity')
        events[r.event] = r
    dispositions = {}
    for key,c in sorted(selected.items()):
        linked = any((l.requirement,l.revision,l.criterion)==key and l.artifact==artifact and l.reviewed and l.component for l in links)
        votes = {r.verdict for r in events.values() if (r.requirement,r.revision,r.criterion)==key and r.artifact==artifact and r.test_digest==c.test_digest and r.environment==environment and r.independent}
        if not c.approved: reason = 'CRITERION_NOT_APPROVED'
        elif not linked: reason = 'NO_REVIEWED_LINK'
        elif votes == {'PASS'}: reason = 'VERIFIED'
        elif votes == {'FAIL'}: reason = 'FAILED'
        elif not votes: reason = 'NO_MATCHING_INDEPENDENT_RESULT'
        else: reason = 'UNRESOLVED_OR_CONFLICTING_RESULT'
        dispositions[':'.join(map(str,key))] = reason
    verified = sum(v=='VERIFIED' for v in dispositions.values())
    return {'artifact':artifact,'environment':environment,'criteria':len(dispositions),'verified':verified,'eligible_for_review':verified==len(dispositions),'dispositions':dispositions}


def fixture():
    revisions={'R-HANDOVER':2,'R-ACCESS':1,'R-LATENCY':1}
    criteria=[Criterion('R-HANDOVER',2,'missing-evidence','t1-v2',True),Criterion('R-HANDOVER',2,'next-action','t2-v2',True),Criterion('R-ACCESS',1,'deny-other-team','t3-v1',True),Criterion('R-LATENCY',1,'p95-load','t4-v1',True)]
    links=[Link(c.requirement,c.revision,c.criterion,'build-b','handover-service',True) for c in criteria]
    results=[Result('e1','R-HANDOVER',2,'missing-evidence','build-b','t1-v2','staging-profile-v1',True,'PASS'),Result('e2','R-HANDOVER',1,'next-action','build-b','t2-v1','staging-profile-v1',True,'PASS'),Result('e3','R-ACCESS',1,'deny-other-team','build-b','t3-v1','staging-profile-v1',False,'PASS'),Result('e4','R-LATENCY',1,'p95-load','build-a','t4-v1','staging-profile-v1',True,'PASS')]
    return criteria,links,results,revisions,'build-b','staging-profile-v1'


def demo():
    c,l,r,v,a,e=fixture()
    initial=assess(c,l,r,v,a,e)
    fresh=[Result('fresh-'+str(i),x.requirement,x.revision,x.criterion,a,x.test_digest,e,True,'PASS') for i,x in enumerate(c[1:],1)]
    retested=assess(c,l,r+fresh,v,a,e)
    conflicting=assess(c,l,r+fresh+[replace(fresh[-1],event='contrary',verdict='FAIL')],v,a,e)
    return {'initial':initial,'retested':retested,'conflicting':conflicting,'new_artifact':assess(c,l,r+fresh,v,'build-c',e)}

if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
