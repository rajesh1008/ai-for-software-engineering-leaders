"""Deterministic fictional capability assessment, not an accreditation or authorisation service.
Dates are integer days on a stipulated clock; no cryptographic identity, production
telemetry, model calls, policy enforcement or external spend is implemented.
"""
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import json

# Each item denotes an acceptance challenge. Lower-level challenges must also pass.
CHALLENGES = {
    'outcomes': ('named_outcome', 'eligible_population', 'reproduced_comparison', 'renewal_evidence'),
    'context': ('owned_source', 'versioned_scope', 'freshness_challenge', 'cross_boundary_invalidation'),
    'verification': ('named_oracle', 'independent_acceptance', 'negative_controls', 'longitudinal_regression'),
    'authority': ('named_owner', 'enforced_scope', 'denial_rehearsal', 'revocation_rehearsal'),
    'operations': ('named_responder', 'event_reconciliation', 'recovery_rehearsal', 'continuity_drill'),
    'people': ('named_accountable_human', 'demonstrated_handoff', 'independent_challenge', 'succession_drill'),
    'economics': ('cost_owner', 'complete_cost_boundary', 'counterfactual_cost', 'renewal_sensitivity'),
}
# Illustrative locally adopted minimum capability profiles; not universal standards.
PROFILES = {
    'advisory': dict.fromkeys(CHALLENGES, 1),
    'bounded_patch': dict.fromkeys(CHALLENGES, 2),
    'consequential': dict.fromkeys(CHALLENGES, 3),
}
PROFILES['consequential']['authority'] = 4
PROFILES['consequential']['operations'] = 4

@dataclass(frozen=True)
class Evidence:
    scope: str
    revision: str
    dimension: str
    challenge: str
    record_id: str
    observed_day: int
    tested_day: int
    owner: str
    reviewer: str
    result: str  # pass, fail, inconclusive
    artefact_sha256: str


def _digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def assess(records, *, scope, revision, cutoff, max_age, profile):
    """Conservative assessment at a frozen cutoff, fail closed on ambiguity.

    The policy is an external input in a real system. The fixed teaching profiles
    and the max_age argument are not a grant of runtime authority. Evidence strings
    and artefact hashes are stipulated, not cryptographically authenticated here.
    """
    if not scope or not revision or type(cutoff) is not int or cutoff < 0 or type(max_age) is not int or max_age < 0 or profile not in PROFILES:
        raise ValueError('invalid assessment contract')
    seen, visible = set(), {}
    for e in records:
        if (e.dimension not in CHALLENGES or e.challenge not in CHALLENGES[e.dimension]
            or not all((e.scope, e.revision, e.record_id, e.owner, e.reviewer))
            or type(e.observed_day) is not int or type(e.tested_day) is not int
            or not 0 <= e.tested_day <= e.observed_day
            or e.result not in ('pass', 'fail', 'inconclusive')
            or len(e.artefact_sha256) != 64 or any(c not in '0123456789abcdef' for c in e.artefact_sha256)
            or e.record_id in seen):
            raise ValueError('invalid or duplicate evidence')
        seen.add(e.record_id)
        if e.scope == scope and e.revision == revision and e.observed_day <= cutoff:
            visible.setdefault((e.dimension,e.challenge), []).append(e)
    dimensions, gaps = {}, []
    for dim, challenges in CHALLENGES.items():
        highest, prefix = 0, True
        checks = []
        for level, challenge in enumerate(challenges, 1):
            candidates = visible.get((dim, challenge), [])
            e = None
            if not candidates:
                status = 'missing'
            else:
                day = max(x.observed_day for x in candidates)
                latest = [x for x in candidates if x.observed_day == day]
                if len(latest) != 1:
                    status = 'ambiguous'
                else:
                    e = latest[0]
                    if cutoff - e.tested_day > max_age:
                        status = 'stale'
                    elif e.owner == e.reviewer:
                        status = 'not_independent'
                    else:
                        status = e.result
            prefix = prefix and status == 'pass'
            if prefix:
                highest = level
            if level <= PROFILES[profile][dim] and status != 'pass':
                gaps.append({'dimension': dim, 'challenge': challenge, 'status': status})
            checks.append({'level': level, 'challenge': challenge, 'status': status,
                           'record_id': e.record_id if e else None})
        dimensions[dim] = {'demonstrated_prefix': highest, 'required': PROFILES[profile][dim], 'checks': checks}
    canonical = sorted((asdict(e) for batch in visible.values() for e in batch), key=lambda x: x['record_id'])
    return {'scope': scope, 'revision': revision, 'cutoff': cutoff, 'max_age': max_age, 'profile': profile,
            'snapshot_sha256': _digest({'scope':scope, 'revision':revision, 'cutoff':cutoff, 'max_age':max_age,
                                        'profile':profile, 'requirements':PROFILES[profile], 'challenges':CHALLENGES, 'visible_evidence':canonical}),
            'dimensions': dimensions, 'blocking_gaps': gaps,
            'disposition': 'eligible_for_review_only' if not gaps else 'not_ready', 'authorised': False}


def fixture():
    rows = []
    # A deliberately imbalanced synthetic service. All upper-level passes are
    # retained even when a lower-level challenge has failed.
    for dim, challenges in CHALLENGES.items():
        for level, challenge in enumerate(challenges, 1):
            result = 'fail' if (dim, level) == ('verification', 2) else 'pass'
            name = f'{dim}-{level}'
            rows.append(Evidence('demo-repo', 'r1', dim, challenge, name, 8, 7,
                                 f'{dim}-owner', 'independent-reviewer', result, _digest(name)))
    return rows


def demonstration():
    rows = fixture()
    def run(data, profile='bounded_patch', cutoff=10):
        return assess(data,scope='demo-repo',revision='r1',cutoff=cutoff,max_age=10,profile=profile)
    disputed = next(e for e in rows if e.record_id=='verification-2')
    repair = replace(disputed,record_id='verification-2-retest',observed_day=11,tested_day=11,result='pass',artefact_sha256=_digest('independent-retest'))
    return {'synthetic':True,'initial_advisory':run(rows,'advisory'), 'initial_bounded_patch':run(rows),
            'corrected_bounded_patch':run(rows+[repair],cutoff=12),
            'old_snapshot_replay':run(rows+[repair]),
            'expired_bounded_patch':run(rows+[repair],cutoff=23)}

if __name__ == '__main__':
    print(json.dumps(demonstration(),indent=2))
