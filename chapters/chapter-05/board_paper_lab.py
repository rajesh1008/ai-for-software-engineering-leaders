"""Deterministic acceptance checks for a fictional decision paper, not real approvals."""
from dataclasses import dataclass, replace
import json

@dataclass(frozen=True)
class Claim:
    key: str
    revision: int
    measure: str
    value: str
    scope: str
    status: str
    source: str
    owner: str

@dataclass(frozen=True)
class Statement:
    key: str
    revision: int
    measure: str
    value: str
    scope: str
    status: str
    source: str
    owner: str

LEDGER = (
    Claim('F-55', 2, 'throughput promise', '55%', 'Harrowgate', 'claimed', 'proposal-r1', 'Daniel'),
    Claim('F-REL', 2, 'external reliability result', 'not quantified', 'Other', 'production', 'external-r1', 'Daniel'),
    Claim('Q-CYCLE', 1, 'elapsed PR duration change', '-9%', 'Harrowgate', 'production', 'quarter-r1', 'Josh'),
    Claim('Q-CFR', 1, 'change failure rate difference', '+2.1 pp', 'Harrowgate', 'production', 'quarter-r1', 'Josh'),
)
GOOD = tuple(Statement(**vars(c)) for c in LEDGER)
REQUIRED = frozenset(c.key for c in LEDGER)

def audit(ledger, statements, *, decision, uncertainty, gate):
    """Exact evidence binding; semantic judgement stays with human reviewers."""
    index = {c.key: c for c in ledger}
    if len(index) != len(ledger): raise ValueError('duplicate claim key')
    if set(index) != REQUIRED: raise ValueError('incomplete decision ledger')
    errors = []
    seen = set()
    for s in statements:
        if s.key in seen: errors.append(f'{s.key}: duplicate statement')
        seen.add(s.key)
        c = index.get(s.key)
        if c is None:
            errors.append(f'{s.key}: unknown claim'); continue
        for field in ('revision','measure','value','scope','status','source','owner'):
            if getattr(c,field) != getattr(s,field): errors.append(f'{s.key}: {field} mismatch')
    for key in sorted(REQUIRED-seen): errors.append(f'{key}: missing statement')
    if decision not in {'bounded investigation','defer'}: errors.append('decision exceeds authorised investigation')
    if uncertainty != 'causality unresolved': errors.append('causal uncertainty not retained')
    if gate != 'no production authority': errors.append('gate misrepresented')
    return {'errors': errors, 'ready_for_human_review': not errors, 'production_authorised': False}

if __name__ == '__main__':
    bad = (replace(GOOD[0],status='production'), replace(GOOD[1],scope='Harrowgate'), replace(GOOD[2],measure='throughput improvement'))
    args = dict(decision='bounded investigation',uncertainty='causality unresolved',gate='no production authority')
    print(json.dumps({'fixture':'synthetic; no actual approvals', 'corrected':audit(LEDGER,GOOD,**args),'injected':audit(LEDGER,bad,**args)},indent=2))
