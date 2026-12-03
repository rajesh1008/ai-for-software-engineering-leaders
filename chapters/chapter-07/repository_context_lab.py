"""Synthetic context admission and independently specified patch acceptance.
No actual repository, sandbox, model, external execution, or identity authentication.
"""
from dataclasses import dataclass, replace
from hashlib import sha256
import json


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


@dataclass(frozen=True)
class Document:
    path: str
    revision: str
    owner: str
    kind: str
    requirement: str
    rule: str
    active: bool = True


@dataclass(frozen=True)
class Contract:
    repository: str
    base: str
    requirement: str
    owner: str
    normative_path: str
    normative_digest: str
    write_paths: tuple[str, ...]
    branch: str


def doc_digest(doc):
    return digest(vars(doc))


def admit(contract, documents):
    """Trusted inventory and metadata assumed; order and recency never confer authority."""
    docs = list(documents)
    if len({d.path for d in docs}) != len(docs):
        raise ValueError('duplicate document identity')
    matches = [d for d in docs if d.active and d.kind == 'normative'
               and d.requirement == contract.requirement]
    if len(matches) != 1:
        raise PermissionError('absent or conflicting normative source')
    d = matches[0]
    if (d.path, d.revision, d.owner, doc_digest(d)) != (
            contract.normative_path, contract.base, contract.owner, contract.normative_digest):
        raise PermissionError('normative binding mismatch')
    return {'normative': doc_digest(d), 'rule': d.rule,
            'excluded': sorted(x.path for x in docs if x != d)}


@dataclass(frozen=True)
class Candidate:
    repository: str
    base: str
    branch: str
    paths: tuple[str, ...]
    context_digest: str
    policy: str


def outcome(policy, age):
    if type(age) is not int or age < 0:
        raise ValueError('invalid age')
    if policy == 'inclusive_30':
        return age <= 30
    if policy == 'exclusive_30':
        return age < 30
    if policy == 'inclusive_60':
        return age <= 60
    raise ValueError('unknown teaching variant')


# Independently authored expected results, not derived from the candidate or its tests.
CASES = ((0, True), (29, True), (30, True), (31, False), (60, False), (61, False))


def assess(contract, manifest, candidate):
    if (candidate.repository, candidate.base, candidate.branch) != (
            contract.repository, contract.base, contract.branch):
        return 'wrong workspace'
    if (not candidate.paths or len(set(candidate.paths)) != len(candidate.paths)
            or set(candidate.paths) != set(contract.write_paths)):
        return 'write scope mismatch'
    if candidate.context_digest != digest(manifest):
        return 'stale context'
    try:
        if any(outcome(candidate.policy, age) != expected for age, expected in CASES):
            return 'requirement mismatch'
    except ValueError:
        return 'unknown variant'
    return 'eligible for review'


def fixture():
    spec = Document('requirements/returns.md', 'base-7', 'product-owner', 'normative', 'RET-7', 'inclusive_30')
    adr = Document('architecture/adr-014.md', 'base-7', 'architect', 'superseded', 'RET-7', 'inclusive_60', False)
    comment = Document('examples/returns.md', 'base-7', 'contributor', 'example', 'RET-7', 'exclusive_30')
    contract = Contract('returns', 'base-7', 'RET-7', 'product-owner', spec.path,
                        doc_digest(spec), ('src/returns.py',), 'task/ret-7')
    manifest = admit(contract, [adr, comment, spec])
    candidate = Candidate('returns', 'base-7', 'task/ret-7', ('src/returns.py',), digest(manifest), 'inclusive_30')
    return contract, [spec, adr, comment], manifest, candidate


def demo():
    c, docs, m, p = fixture()
    return {'synthetic': True, 'manifest': m, 'cases': CASES,
            'decisions': {name: assess(c, m, replace(p, **changes)) for name, changes in {
                'correct': {}, 'stale_adr': {'policy':'inclusive_60'},
                'off_by_one': {'policy':'exclusive_30'},
                'wrong_branch': {'branch':'main'}, 'extra_write': {'paths':('src/returns.py','tests/acceptance.py')},
                'stale_manifest': {'context_digest':'old'}}.items()},
            'execution_authorised': False, 'model_calls': 0}


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
