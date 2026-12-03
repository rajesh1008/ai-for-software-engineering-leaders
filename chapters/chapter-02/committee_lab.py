"""Synthetic pack completeness and status checks, not financial or release approval."""
from dataclasses import dataclass, asdict, replace
import json
from datetime import date

ARCS = {'cycle_time', 'rework', 'reliability', 'estate'}
STATES = {'descriptive', 'incomplete', 'scenario', 'production'}
SOURCES = {'synthetic', 'observed'}

@dataclass(frozen=True)
class Claim:
    arc: str
    scope: str
    start: str
    end: str
    status: str
    source_kind: str
    owner: str
    next_check: str
    evidence_id: str


def validate(claims, *, scope, start, end):
    if not scope.strip() or date.fromisoformat(start) >= date.fromisoformat(end):
        raise ValueError('valid common scope and half-open period required')
    if len(claims) != len(ARCS) or {c.arc for c in claims} != ARCS:
        raise ValueError('one record per arc required')
    for c in claims:
        if (c.scope, c.start, c.end) != (scope, start, end):
            raise ValueError('incomparable record')
        if c.status not in STATES or c.source_kind not in SOURCES:
            raise ValueError('unrecognised status or source')
        if c.status == 'production' and c.source_kind != 'observed':
            raise ValueError('synthetic evidence cannot be production evidence')
        if not c.owner.strip() or not c.evidence_id.strip():
            raise ValueError('owner and reference required')
        if c.status != 'production' and not c.next_check.strip():
            raise ValueError('explicit next check required for unresolved claim')
    return {'structure_valid': True, 'non_production_arcs': sorted(c.arc for c in claims if c.status != 'production'), 'authorises_commitment': False}


def fixture():
    return [Claim(a,'July rehearsal','2026-07-01','2026-08-01',s,'synthetic',o,n,e) for a,s,o,n,e in [
        ('cycle_time','descriptive','Measurement owner','Complete cohort and assignment record','cohort'),
        ('rework','incomplete','Review owner','Resolve expected activity inventory','activity'),
        ('reliability','incomplete','Operations owner','Resolve credit and exposure','credit'),
        ('estate','scenario','Service owner','Verify equivalence and exit plan','migration')]]


def demo():
    claims=fixture()
    scope=dict(scope='July rehearsal',start='2026-07-01',end='2026-08-01')
    failures={}
    for name, rows in [('missing_arc', claims[:-1]), ('status_inflation',[replace(claims[0],status='production')]+claims[1:]), ('missing_check',[replace(claims[0],next_check='')]+claims[1:])]:
        try: validate(rows,**scope)
        except ValueError as exc: failures[name]=str(exc)
        else: raise AssertionError('invalid input accepted')
    return {'synthetic':True,'claims':[asdict(x) for x in claims],'result':validate(claims,**scope),'rejections':failures}

if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
