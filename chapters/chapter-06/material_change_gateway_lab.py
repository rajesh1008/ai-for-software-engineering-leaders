"""Synthetic policy oracle; no actual model, network or repository operation."""
from dataclasses import dataclass, asdict, replace
from hashlib import sha256
import json


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()).hexdigest()


@dataclass(frozen=True)
class Field:
    name: str
    scope: str
    revision: str
    generation: int
    state: str
    entitled: bool
    value: str


@dataclass(frozen=True)
class Intent:
    scope: str
    revision: str
    generation: int
    policy: str
    action: str


# Policy supplied by trusted operator, not model. Required inputs are closed-world.
POLICY = {'draft_summary': ('change_id', 'review_event'),
          'propose_test': ('candidate_digest', 'test_spec_revision')}


def project(intent, fields, *, current_generation, current_policy):
    required = POLICY.get(intent.action)
    if (not required or intent.generation != current_generation or
            intent.policy != current_policy or not intent.scope or not intent.revision):
        raise ValueError('not eligible')
    by_name = {}
    for f in fields:
        if f.name in by_name:
            raise ValueError('ambiguous inventory')
        by_name[f.name] = f
    selected = []
    for name in required:
        f = by_name.get(name)
        if (f is None or f.state != 'ready' or f.entitled is not True or
                (f.scope, f.revision, f.generation) != (intent.scope, intent.revision, intent.generation)):
            raise ValueError('not eligible')
        selected.append((name, f.value))
    return dict(selected)


@dataclass(frozen=True)
class DraftReceipt:
    intent: Intent
    input_digest: str
    proposal_digest: str


def recheck_action(intent, fields, proposal, receipt, *, current_generation, current_policy):
    """Returns eligibility only. No capability issuance or dispatch occurs."""
    inputs = project(intent, fields, current_generation=current_generation, current_policy=current_policy)
    if (receipt.intent != intent or receipt.input_digest != digest(inputs) or
            receipt.proposal_digest != digest(proposal)):
        raise ValueError('stale draft')
    if (not isinstance(proposal, dict) or set(proposal) != {'action','scope','revision','text'} or
            (proposal['action'],proposal['scope'],proposal['revision']) !=
            (intent.action,intent.scope,intent.revision) or
            not isinstance(proposal['text'],str) or not 0 < len(proposal['text']) <= 2000):
        raise ValueError('invalid proposal')
    return 'eligible_for_draft_storage'


@dataclass(frozen=True)
class Change:
    path: str
    before: str
    after: str
    origin: str  # recorded event provenance, not inferred authorship


@dataclass(frozen=True)
class Review:
    subject: str
    policy: str
    reviewer: str
    role: str
    decision: str


def subject(scope, base, head, changes):
    paths = [c.path for c in changes]
    if (not scope or not base or not head or base == head or not paths or
            len(paths) != len(set(paths)) or any(not c.path or c.before == c.after or
            c.origin not in {'agent_recorded', 'human_recorded', 'mixed', 'unknown'} for c in changes)):
        raise ValueError('invalid change manifest')
    return digest({'scope':scope,'base':base,'head':head,
                   'changes':[asdict(c) for c in sorted(changes,key=lambda c:c.path)]})


def client_trace(*, scope, base, head, changes, review, policy, allowed_reviewers,
                 submitter, public_ids, permitted_scope):
    """Assumes independently authenticated evidence and approved pseudonym mapping.

    Exact internal change identity is bound; external content uses an allowlist.
    Eligibility is not external release approval.
    """
    sid = subject(scope, base, head, changes)
    if (scope != permitted_scope or review.subject != sid or review.policy != policy or
            review.role != 'human_reviewer' or review.decision != 'approve' or
            review.reviewer == submitter or review.reviewer not in allowed_reviewers):
        raise ValueError('review not eligible')
    ids = [public_ids.get(c.path) for c in changes]
    if any(not x or not isinstance(x,str) for x in ids) or len(ids) != len(set(ids)):
        raise ValueError('unmapped material change')
    return {'scope':scope, 'subject':sid, 'policy':policy,
            'changes':[{'change_ref':public_ids[c.path], 'origin':c.origin}
                       for c in sorted(changes,key=lambda c:c.path)],
            'review_disposition':'eligible_for_release_review'}


def fixture():
    intent = Intent('fictional-service','r2',7,'p3','draft_summary')
    fields = [Field('change_id',intent.scope,intent.revision,7,'ready',True,'change-21'),
              Field('review_event',intent.scope,intent.revision,7,'ready',True,'review-45'),
              Field('private_prompt',intent.scope,intent.revision,7,'red',False,'SYNTHETIC-RESTRICTED')]
    changes = [Change('private/a','old-a','new-a','agent_recorded'),
               Change('private/b','old-b','new-b','mixed')]
    review = Review(subject(intent.scope,'r1','r2',changes),'p3','reviewer2','human_reviewer','approve')
    kwargs = dict(scope=intent.scope,base='r1',head='r2',changes=changes,review=review,
                  policy='p3',allowed_reviewers={'reviewer2'},submitter='author1',
                  public_ids={'private/a':'C1','private/b':'C2'},permitted_scope=intent.scope)
    return intent, fields, kwargs


def demo():
    intent, fields, kwargs = fixture()
    out = project(intent,fields,current_generation=7,current_policy='p3')
    try:
        project(intent,[replace(fields[0],state='red'),*fields[1:]],current_generation=7,current_policy='p3')
    except ValueError:
        red = 'denied'
    return {'synthetic':True,'model_calls':0,'projected_fields':sorted(out),
            'red_required_field':red,'client_trace':client_trace(**kwargs)}

if __name__ == '__main__':
    print(json.dumps(demo(),indent=2))
