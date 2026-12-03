"""Synthetic reconciliation exercise. Not an authorization service."""
from dataclasses import dataclass
from fractions import Fraction
import json

@dataclass(frozen=True)
class Action:
    id: str
    change: str
    requires_review: bool
    decision: str  # approved, denied, automatic, unknown
    execution: str  # executed, not_executed, unknown
    evidence: bool  # independent evidence of required review


def reconcile(actions):
    ids = set()
    required = executed = confirmed = uncovered = unresolved = denied_executed = 0
    for a in actions:
        if not a.id or not a.change or a.id in ids:
            raise ValueError('missing or duplicate action identity')
        ids.add(a.id)
        if type(a.requires_review) is not bool or type(a.evidence) is not bool:
            raise ValueError('invalid policy or evidence flag')
        if a.decision not in {'approved','denied','automatic','unknown'} or a.execution not in {'executed','not_executed','unknown'}:
            raise ValueError('invalid state')
        if a.evidence and a.decision != 'approved':
            raise ValueError('review evidence incompatible with decision')
        if a.decision == 'denied' and a.execution == 'executed':
            denied_executed += 1
        if not a.requires_review:
            continue
        required += 1
        if a.execution == 'unknown':
            unresolved += 1
        elif a.execution == 'executed':
            executed += 1
            if a.decision == 'approved' and a.evidence:
                confirmed += 1
            else:
                uncovered += 1
    assert executed == confirmed + uncovered
    return {'required_review_actions': required, 'known_executed_required': executed,
            'confirmed_reviewed_executions': confirmed, 'uncovered_executions': uncovered,
            'unresolved_execution_required': unresolved, 'denied_but_executed': denied_executed,
            'confirmed_coverage_of_known_executions': str(Fraction(confirmed, executed)) if executed else None,
            'disposition': 'investigate' if uncovered or unresolved or denied_executed else 'no_gap_detected'}

FIXTURE = [Action('a1','c1',True,'approved','executed',True),
           Action('a2','c1',True,'approved','executed',False),
           Action('a3','c2',True,'denied','not_executed',False),
           Action('a4','c2',True,'unknown','unknown',False),
           Action('a5','c3',False,'automatic','executed',False),
           Action('a6','c3',True,'approved','executed',True)]
if __name__ == '__main__':
    print(json.dumps(reconcile(FIXTURE),indent=2))
