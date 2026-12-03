"""Synthetic workflow ledger: distinct state durations, human effort and evidence gaps."""
from dataclasses import dataclass, replace
from collections import Counter
import json

@dataclass(frozen=True)
class Interval:
    item: str
    start: int
    end: int
    state: str
    evidence: str
    dependency: str = ''

# Minutes relative to a stipulated diagnostic window; no employee records.
FRAME = {'W1': (0, 180), 'W2': (0, 150), 'W3': (0, 120)}
ROWS = (
    Interval('W1',0,30,'active','E01'), Interval('W1',30,100,'blocked','E02','D1'),
    Interval('W1',100,150,'review_wait','E03'), Interval('W1',150,180,'active','E04'),
    Interval('W2',0,25,'active','E05'), Interval('W2',25,85,'review_wait','E06'),
    Interval('W2',85,120,'incident_rework','E07'), Interval('W2',120,150,'active','E08'),
    Interval('W3',0,20,'active','E09'), Interval('W3',20,90,'blocked','E10','D2'),
    Interval('W3',90,120,'unknown',''),
)
DEPENDENCIES={'D1':('recorded','interface-owner'), 'D2':('unrecorded','')}
# Generated proposals: one current disposition per proposal, including missing.
PROPOSALS={'P1':'accepted','P2':'edited_then_accepted','P3':'discarded','P4':'pending','P5':'unknown','P6':'edited_then_accepted'}
PROPOSAL_FRAME=frozenset(PROPOSALS)
# Independent synthetic role-sampling fixture, not the C036 calendar sample.
ROLE_MIX={'developer':{'understand':3,'implement':4,'verify':2,'coordinate':1},
          'reviewer':{'understand':2,'verify':5,'coordinate':2,'wait':1},
          'keeper':{'understand':4,'verify':3,'coordinate':1,'wait':1,'unknown':1}}


def assess(rows=ROWS, frame=FRAME, dependencies=DEPENDENCIES, proposals=PROPOSALS):
    if not frame or set(r.item for r in rows)!=set(frame): raise ValueError('item inventory')
    totals=Counter(); blocked=Counter(); seen=set()
    for item,(start,end) in frame.items():
        if start>=end: raise ValueError('invalid window')
        cursor=start
        for r in sorted((r for r in rows if r.item==item),key=lambda r:r.start):
            if r.start!=cursor or r.end<=r.start or r.end>end: raise ValueError('gap, overlap or boundary')
            if r.state not in {'active','blocked','review_wait','incident_rework','unknown'}: raise ValueError('state')
            if r.state!='unknown':
                if not r.evidence or r.evidence in seen: raise ValueError('evidence identity')
                seen.add(r.evidence)
            if r.state=='blocked':
                if r.dependency not in dependencies: raise ValueError('dependency missing from inventory')
                status,owner=dependencies[r.dependency]
                if status not in {'recorded','unrecorded'} or (status=='recorded' and not owner): raise ValueError('dependency contract')
                blocked[status]+=r.end-r.start
            elif r.dependency: raise ValueError('misplaced blocker')
            totals[r.state]+=r.end-r.start; cursor=r.end
        if cursor!=end: raise ValueError('incomplete window')
    if set(proposals)!=PROPOSAL_FRAME: raise ValueError('proposal inventory')
    if any(v not in {'accepted','edited_then_accepted','discarded','pending','unknown'} for v in proposals.values()): raise ValueError('disposition')
    return {'item_minutes_by_state':dict(totals),'total_item_minutes':sum(totals.values()),
            'blocked_by_dependency_status':dict(blocked),'proposal_dispositions':dict(Counter(proposals.values())),
            'role_mix':ROLE_MIX,'person_minutes_inferred':False,'causal_estimate':False}

if __name__=='__main__': print(json.dumps(assess(),indent=2))
