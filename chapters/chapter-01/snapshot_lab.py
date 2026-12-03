"""Synthetic revision binding. A digest is not an authentication mechanism."""
from dataclasses import dataclass, asdict, replace
from hashlib import sha256
import json

@dataclass(frozen=True)
class Snapshot:
    cohort: str
    contract: str
    cutoff: str
    dataset_revision: str
    intervention: str
    policy: str
    eligible: int
    good: int
    unknown: int
    severe: int

@dataclass(frozen=True)
class Approval:
    digest: str
    scope: str


def fingerprint(s: Snapshot) -> str:
    for k in ('cohort','contract','cutoff','dataset_revision','intervention','policy'):
        if not isinstance(getattr(s,k),str) or not getattr(s,k).strip():
            raise ValueError('missing identity field')
    counts=(s.eligible,s.good,s.unknown,s.severe)
    if any(type(x) is not int or x<0 for x in counts) or s.eligible==0 or s.good+s.unknown>s.eligible:
        raise ValueError('invalid counts')
    payload=json.dumps(asdict(s),sort_keys=True,separators=(',',':'),ensure_ascii=False)
    return sha256(payload.encode('utf-8')).hexdigest()


def disposition(s: Snapshot, scope: str, approval: Approval|None) -> str:
    if scope not in ('routine','consequential'):
        raise ValueError('invalid scope')
    digest=fingerprint(s)
    if s.severe:
        return 'PAUSE_AND_ESCALATE'
    if approval is None:
        return 'NO_MATCHING_APPROVAL'
    if approval.digest!=digest or approval.scope!=scope:
        return 'REASSESS_CHANGED_EVIDENCE_OR_SCOPE'
    return 'MATCH_ONLY_RECHECK_CURRENT_GATES'


def fixtures():
    s=Snapshot('A','outcomes-v1','2026-10-31T00:00:00Z','r1','agent-config-v1','gate-v1',100,93,2,0)
    a=Approval(fingerprint(s),'routine')
    scenarios={'unchanged':(s,'routine',a),'new_revision_same_counts':(replace(s,dataset_revision='r2'),'routine',a),'late_event':(replace(s,dataset_revision='r3',severe=1),'routine',a),'scope_changed':(s,'consequential',a),'policy_changed':(replace(s,policy='gate-v2'),'routine',a),'no_approval':(s,'routine',None)}
    return {name:disposition(*args) for name,args in scenarios.items()}

if __name__=='__main__':
    print(json.dumps(fixtures(),indent=2))
