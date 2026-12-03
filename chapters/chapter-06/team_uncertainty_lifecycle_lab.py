"""Synthetic teaching oracle, not real workforce telemetry or a privacy guarantee."""
from dataclasses import dataclass, replace
from random import Random
from statistics import mean
from math import isfinite
import json
from quarter_reconciliation_lab import fixture, validate

METRICS={'cycle_hours':('cycle_hours','merged'), 'review_hours':('review_hours','merged'),
         'rework_rate':('reworked','mature'), 'failure_rate':('failed','deployments')}

def panel(rows, draws=4000, seed=60):
    validate(rows)
    if type(draws) is not int or draws < 100: raise ValueError('draw count')
    lookup={(r['team'],r['quarter']):r for r in rows}
    teams=sorted({r['team'] for r in rows})
    for r in rows:
        for n,d in METRICS.values():
            if not isfinite(r[n]) or r[d]<=0: raise ValueError('undefined metric')
    def effects(sample):
        result={}
        for m,(n,d) in METRICS.items():
            def pooled(q):
                return sum(lookup[t,q][n] for t in sample)/sum(lookup[t,q][d] for t in sample)
            def individual(t):
                return lookup[t,4][n]/lookup[t,4][d]-lookup[t,3][n]/lookup[t,3][d]
            result[m]=(pooled(4)-pooled(3),mean(individual(t) for t in sample))
        return result
    point=effects(teams); rng=Random(seed); distribution={m:[] for m in METRICS}
    for _ in range(draws):
        for m,(weighted,equal) in effects(rng.choices(teams,k=len(teams))).items():
            distribution[m].append((weighted,equal))
    out={}
    for m in METRICS:
        def limits(i):
            a=sorted(x[i] for x in distribution[m]);return [a[int(.025*(draws-1))],a[int(.975*(draws-1))]]
        out[m]={'pooled_delta':point[m][0],'equal_team_delta':point[m][1], 'pooled_percentile_interval':limits(0),'equal_team_percentile_interval':limits(1)}
    return {'teams':len(teams),'draws':draws,'seed':seed,'causal':False,'metrics':out}

@dataclass(frozen=True)
class Record:
    key:str
    subject:str
    team:str
    expires:int
    stores:tuple[str,...]
    hold:bool=False
    tombstone:bool=False
    confirmed:tuple[str,...]=()

REQUIRED_STORES=('primary','index','cache','export','backup')

def access(record, actor, role, purpose, now, *, authority=False):
    if not authority or not actor or now>=record.expires or record.tombstone: return 'denied'
    if role=='employee' and actor==record.subject and purpose=='own_record_review': return 'restricted_own_record'
    if role=='privacy_steward' and purpose=='rights_case': return 'restricted_case'
    return 'denied'

def start_erasure(record, now, *, authorised_request=False):
    if record.tombstone: return record
    if now<record.expires and not authorised_request: raise ValueError('not eligible')
    if not record.stores or len(set(record.stores))!=len(record.stores): raise ValueError('unknown or duplicate store inventory')
    if set(record.stores)!=set(REQUIRED_STORES): raise ValueError('incomplete store inventory')
    return replace(record,tombstone=True)

def confirm(record, store, *, verified=False):
    if not record.tombstone or record.hold or not verified or store not in record.stores: raise ValueError('unverified or impermissible deletion')
    return replace(record,confirmed=tuple(sorted(set(record.confirmed)|{store})))

def disposition(record):
    if not record.tombstone: return 'live'
    if record.hold: return 'held_restricted'
    return 'complete_for_declared_stores' if set(record.confirmed)==set(record.stores)==set(REQUIRED_STORES) else 'pending'

def restore_allowed(record):
    return not record.tombstone

if __name__=='__main__':
    r=Record('fictional-record','person-A','T01',30,REQUIRED_STORES)
    before=access(r,'person-A','employee','own_record_review',29,authority=True)
    r=start_erasure(r,30); after=access(r,'person-A','employee','own_record_review',30,authority=True)
    for s in REQUIRED_STORES[:-1]: r=confirm(r,s,verified=True)
    pending=disposition(r);r=confirm(r,'backup',verified=True)
    print(json.dumps({'provenance':'synthetic; no actual worker data, connector or model calls','panel':panel(fixture()),'lifecycle':{'before':before,'after':after,'before_backup_receipt':pending,'after_backup_receipt':disposition(r),'restore_allowed':restore_allowed(r)}},indent=2))
