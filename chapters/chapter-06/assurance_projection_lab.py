"""Synthetic readiness report: fail closed, exact scope, no raw values in export."""
from dataclasses import dataclass, replace
from pathlib import Path
import csv, json
from collections import Counter

@dataclass(frozen=True)
class Observation:
    arc: str
    field: str
    source: str
    scope: str
    observed: int
    event: int
    binding: str
    quality: bool | None
    entitled: bool | None
    lineage: bool | None
    owner: bool | None


def load_contracts():
    with Path(__file__).with_name('field-contracts-c055.csv').open() as f:
        return list(csv.DictReader(f))


def evaluate(contracts, observations, *, cutoff, scope, bindings):
    keys = [(c['arc'], c['field']) for c in contracts]
    if len(keys) != len(set(keys)):
        raise ValueError('duplicate contract')
    seen = {}
    for o in observations:
        k = (o.arc, o.field)
        if k not in keys or k in seen:
            raise ValueError('unknown or duplicate observation')
        seen[k] = o
    result = []
    for c, k in zip(contracts, keys):
        o = seen.get(k)
        failures, unknown = [], []
        if o is None:
            unknown.append('missing_observation')
        else:
            if o.source != c['source'] or o.scope != scope:
                failures.append('source_or_scope')
            if not (0 <= o.event <= o.observed <= cutoff):
                failures.append('clock')
            rule = c['freshness']
            if rule.endswith('h') and rule[:-1].isdigit():
                if cutoff-o.event > int(rule[:-1])*60:
                    failures.append('stale')
            elif rule not in {'exact candidate','current policy','transaction bound','exact comparison','request bound','exact revision'}:
                raise ValueError('unknown freshness rule')
            expected = bindings.get(k)
            if not expected:
                unknown.append('missing_binding')
            elif o.binding != expected:
                failures.append('wrong_binding')
            for dim in ('quality','entitled','lineage','owner'):
                v = getattr(o,dim)
                if v is False:
                    failures.append(dim)
                elif v is not True:
                    unknown.append(dim)
        status = 'red' if failures else 'unknown' if unknown else 'ready'
        result.append({'arc':k[0],'field':k[1],'status':status,'failures':failures,'unknown':unknown})
    return result


def project(report, dependencies, *, audience, allowed_audiences, release_approved):
    if release_approved is not True or audience not in allowed_audiences:
        raise PermissionError('release not approved for audience')
    by_key = {(r['arc'],r['field']):r for r in report}
    if len(by_key) != len(report):
        raise ValueError('duplicate report row')
    output = []
    for name, deps in dependencies.items():
        if not deps:
            raise ValueError('empty dependency contract')
        eligible = all(k in by_key and by_key[k]['status']=='ready' for k in deps)
        # Only preapproved claim identifier and readiness state; no data or internal reason.
        output.append({'claim_id':name,'state':'eligible_for_review' if eligible else 'withheld'})
    return output


def fixture():
    contracts = load_contracts()
    bindings = {(c['arc'],c['field']):'revision-'+c['field'] for c in contracts}
    observations = [Observation(c['arc'],c['field'],c['source'],'demo',590,580,bindings[c['arc'],c['field']],True,True,True,True) for c in contracts]
    overrides = {'review_event':{'quality':None},'test_receipt':{'binding':'old'},'scheduler_dependency':{'event':0,'observed':0},'secret_scan':{'quality':False},'entitlement_decision':{'entitled':False}}
    observations = [replace(o,**overrides.get(o.field,{})) for o in observations if o.field!='incident_verdict']
    # scheduler is explicitly made older than 24h by moving cutoff and other timestamps together
    observations = [replace(o,event=o.event+1500,observed=o.observed+1500) if o.field!='scheduler_dependency' else o for o in observations]
    dependencies = {'review_readiness':[('review-test','candidate_digest'),('review-test','test_receipt')], 'migration_readiness':[('migration','comparison_receipt'),('migration','scheduler_dependency')], 'assistant_readiness':[('assistant','secret_scan'),('assistant','entitlement_decision')], 'change_inventory_readiness':[('intelligence','change_id')], 'reliability_readiness':[('intelligence','deployment_id'),('intelligence','incident_verdict')]}
    return contracts,observations,bindings,dependencies


def demo():
    c,o,b,d=fixture()
    report=evaluate(c,o,cutoff=2100,scope='demo',bindings=b)
    return {'synthetic':True,'counts':dict(Counter(r['status'] for r in report)), 'internal_report':report,'client_projection':project(report,d,audience='client-demo',allowed_audiences={'client-demo'},release_approved=True)}

if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
