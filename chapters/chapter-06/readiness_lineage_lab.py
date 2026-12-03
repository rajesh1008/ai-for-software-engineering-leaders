"""Fictional, deterministic readiness/lineage/disclosure exercise; no release authority.
Times are integer hours on a single stipulated UTC clock. No signatures, external
identity validation, model calls, or differential privacy are implemented.
"""
from dataclasses import dataclass, replace
from itertools import combinations
import json

ARCS = ('intelligence', 'review-test', 'migration', 'assistant')

@dataclass(frozen=True)
class Field:
    arc: str
    key: str
    source: str
    owner: str
    version: str
    effective: int
    observed: int
    fresh_through: int
    max_age: int
    quality: str
    entitlement: str
    lineage: str


def readiness(fields, cutoff, required):
    """Inventory is fixed externally; choose latest *observed* version at cutoff.
    Ambiguous equal-time corrections and missing rows stay red. All six checks
    must pass; no averaging. A later-observed correction cannot alter an old view.
    """
    if type(cutoff) is not int or cutoff < 0:
        raise ValueError('invalid cutoff')
    if not required or any(not k or a not in ARCS for a,k in required):
        raise ValueError('invalid inventory')
    versions = set()
    visible = {}
    for f in fields:
        identity = (f.arc, f.key, f.version)
        if identity in versions or not f.version or (f.arc,f.key) not in required:
            raise ValueError('duplicate version or unexpected field')
        versions.add(identity)
        times = (f.effective, f.observed, f.fresh_through, f.max_age)
        if (any(type(x) is not int or x < 0 for x in times) or
                f.effective > f.observed or f.fresh_through > f.observed):
            raise ValueError('invalid temporal record')
        if f.observed <= cutoff and f.effective <= cutoff:
            visible.setdefault((f.arc, f.key), []).append(f)
    result = {}
    for identity in sorted(required):
        rows = visible.get(identity, [])
        if not rows:
            reasons = ['missing']
            f = None
        else:
            newest = max(x.observed for x in rows)
            tied = [x for x in rows if x.observed == newest]
            f = tied[0] if len(tied) == 1 else None
            reasons = ['ambiguous_revision'] if f is None else [
                label for label, ok in (
                    ('source', bool(f.source)), ('owner', bool(f.owner)),
                    ('freshness', cutoff - f.fresh_through <= f.max_age),
                    ('quality', f.quality == 'verified'),
                    ('entitlement', f.entitlement == 'authorised'),
                    ('lineage', f.lineage == 'verified')) if not ok]
        result['/'.join(identity)] = {'version': f.version if f else None,
                                       'status': 'red' if reasons else 'green',
                                       'reasons': reasons}
    return result

@dataclass(frozen=True)
class Artefact:
    digest: str
    build: str
    service: str
    revisions: tuple
    built: int
    observed: int
    provenance_verified: bool

@dataclass(frozen=True)
class Review:
    event: str
    revision: str
    decision_maker: str
    submitted_by: str
    human_decision_verified: bool
    policy: str
    decision: str
    decided: int
    observed: int

@dataclass(frozen=True)
class Deployment:
    event: str
    service: str
    artefacts: tuple
    deployed: int
    observed: int


def trace(deployments, artefacts, reviews, authors, *, cutoff, policy='p1'):
    """Fixture predicates only. 'Verified' booleans represent external inputs,
    not actual cryptographic or human verification. Every revision per artefact
    requires independent, pre-build review under the named teaching policy.
    """
    def unique(rows, attr):
        out = {}
        for r in rows:
            k = getattr(r, attr)
            if not k or k in out:
                raise ValueError('duplicate or empty identity')
            out[k] = r
        return out
    ds, ats = unique(deployments, 'event'), unique(artefacts, 'digest')
    rs = unique(reviews, 'event')
    for rows, clock in ((ds.values(),'deployed'), (ats.values(),'built'), (rs.values(),'decided')):
        for row in rows:
            t = getattr(row, clock)
            if type(t) is not int or type(row.observed) is not int or not 0 <= t <= row.observed:
                raise ValueError('invalid event/observation time')
    output = {}
    for k,d in sorted(ds.items()):
        if d.observed > cutoff:
            continue
        issues = []
        if not d.artefacts or len(set(d.artefacts)) != len(d.artefacts):
            issues.append('invalid_artefact_inventory')
        edges = set()
        for digest in d.artefacts:
            a = ats.get(digest)
            if (a is None or a.observed > cutoff or a.service != d.service or
                    a.built > d.deployed or a.provenance_verified is not True or not a.build):
                issues.append(f'unverified_artefact:{digest}')
                continue
            if not a.revisions or len(set(a.revisions)) != len(a.revisions):
                issues.append(f'invalid_revision_inventory:{digest}')
            for rev in a.revisions:
                edges.add((digest,rev))
                if rev not in authors or not authors[rev]:
                    issues.append(f'unknown_author:{rev}')
                    continue
                candidates = [r for r in rs.values() if r.revision == rev and
                              r.policy == policy and r.observed <= cutoff and r.decided <= a.built and
                              r.human_decision_verified is True and r.decision_maker and
                              r.decision_maker not in authors[rev]]
                # Later rejection by a previously eligible decision maker supersedes approval.
                by_person = {}
                for r in candidates:
                    by_person.setdefault(r.decision_maker, []).append(r)
                approved = False
                for events in by_person.values():
                    latest = max(r.decided for r in events)
                    last = [r for r in events if r.decided == latest]
                    if len(last) == 1 and last[0].decision == 'approve':
                        approved = True
                if not approved:
                    issues.append(f'no_bound_review:{digest}:{rev}')
        output[k] = {'edges': sorted([list(x) for x in edges]),
                     'issues': sorted(set(issues)), 'evidence_complete': not issues,
                     'release_authority': False}
    return output

@dataclass(frozen=True)
class Cell:
    name: str
    start: int
    end: int
    contributions: tuple  # restricted pairs (fictional person ID, non-negative count)


def disclosure(candidate, prior=(), *, minimum=5, max_share=0.4):
    """Conservative screening of additive totals, not an anonymisation proof.
    Reject overlapping time+membership releases, and any dominant contributor.
    Previous release history must be complete outside this function.
    """
    if type(minimum) is not int or minimum < 5 or not 0 < max_share <= 0.5:
        raise ValueError('invalid policy')
    def members(c):
        if not c.name or type(c.start) is not int or type(c.end) is not int or not 0 <= c.start < c.end:
            raise ValueError('invalid cell')
        out = {}
        for p,v in c.contributions:
            if not p or p in out or type(v) is not int or v < 0:
                raise ValueError('invalid or repeated contributor')
            out[p] = v
        return out
    vals = members(candidate)
    reasons = []
    if len(vals) < minimum or sum(v>0 for v in vals.values()) < minimum:
        reasons.append('small_positive_cohort')
    total = sum(vals.values())
    if total and max(vals.values()) / total > max_share:
        reasons.append('dominant_contributor')
    for p in prior:
        old = members(p)
        if candidate.start < p.end and p.start < candidate.end and set(vals) & set(old):
            reasons.append('overlaps_prior_release')
    return {'status': 'withhold' if reasons else 'eligible_for_review',
            'reasons': sorted(set(reasons)), 'release_authority': False}


def fixture():
    fields=[]
    inventory={(a,'identity') for a in ARCS}|{(a,'evidence') for a in ARCS}
    for arc,key in sorted(inventory):
        fields.append(Field(arc,key,'system','owner','v1',0,0,0,2,'verified','authorised','verified'))
        fields.append(Field(arc,key,'system','owner','v2',25,26,25,2,'verified',
                            'denied' if arc=='assistant' and key=='evidence' else 'authorised','verified'))
    # One green quality assertion carries a stale source watermark, despite a new observation.
    fields[-1] = replace(fields[-1],fresh_through=0)
    artefacts=[Artefact('digest-A','b1','svc',('r1','r2'),10,10,True),
               Artefact('digest-B','b2','svc',('r2',),12,12,True)]
    reviews=[Review('q1','r1','reviewer','agent-session',True,'p1','approve',8,9),
             Review('q2','r2','reviewer','agent-session',False,'p1','approve',8,9),
             Review('q3','r2','reviewer','human-account',True,'p1','approve',9,27)]
    deployments=[Deployment('d1','svc',('digest-A','digest-B'),14,14)]
    authors={'r1':{'author'},'r2':{'author'}}
    base=Cell('team',0,24,tuple((str(i),2) for i in range(6)))
    subset=Cell('subset',0,24,base.contributions[:5])
    dominant=Cell('dominant',24,48,tuple((str(i),50 if i==0 else 1) for i in range(6)))
    return fields,inventory,deployments,artefacts,reviews,authors,base,subset,dominant


def run():
    f,inv,d,a,r,authors,base,subset,dominant=fixture()
    return {'synthetic':True,'model_calls':0,
            'readiness_history':{str(t):readiness(f,t,inv) for t in (1,24,26)},
            'trace_at_24':trace(d,a,r,authors,cutoff=24),
            'trace_at_28':trace(d,a,r,authors,cutoff=28),
            'disclosure':{'base':disclosure(base),'subset':disclosure(subset,[base]),'dominant':disclosure(dominant)}}

if __name__=='__main__':
    print(json.dumps(run(),indent=2,sort_keys=True))
