"""Synthetic revision-bound ledger and workload reweighting. No model calls."""
from dataclasses import dataclass, asdict, replace
from fractions import Fraction
from datetime import date
import json

STAGES = ('claimed', 'vendor', 'local_test', 'shadow', 'production')
@dataclass(frozen=True)
class Claim:
    id: str
    revision: int
    organisation: str
    contract: str
    configuration: str
    status: str = 'claimed'
    disposition: str = 'unassessed'
    cutoff: str = '2026-01-01'

@dataclass(frozen=True)
class Event:
    claim_id: str
    revision: int
    scope: str
    contract: str
    configuration: str
    previous: str
    target: str
    disposition: str
    evidence: tuple[str, ...]
    cutoff: str
    recorded: str
    reviewer: str


def promote(claim, event):
    if (claim.id,claim.revision,claim.contract,claim.configuration) != (event.claim_id,event.revision,event.contract,event.configuration):
        raise ValueError('claim revision, contract or configuration mismatch')
    if event.previous != claim.status or claim.status not in STAGES or event.target not in STAGES:
        raise ValueError('status mismatch')
    if STAGES.index(event.target) != STAGES.index(claim.status)+1:
        raise ValueError('out-of-order evidence requires reconciliation')
    if event.target != 'vendor' and event.scope != claim.organisation:
        raise ValueError('external evidence cannot establish local status')
    if event.disposition not in ('supported','contradicted','inconclusive'):
        raise ValueError('missing reviewed disposition')
    if not event.reviewer.strip() or not event.evidence or any(not e.strip() for e in event.evidence) or len(set(event.evidence)) != len(event.evidence):
        raise ValueError('missing or duplicated evidence identity')
    if not date.fromisoformat(claim.cutoff) <= date.fromisoformat(event.cutoff) <= date.fromisoformat(event.recorded):
        raise ValueError('invalid chronology')
    return replace(claim,status=event.target,disposition=event.disposition,cutoff=event.cutoff)


def reweight(hours, effects, review):
    hours,effects=tuple(hours),tuple(effects)
    if len(hours)!=4 or len(effects)!=4 or any(type(h) is not int or h<0 for h in hours) or sum(hours)==0 or type(review) is not int or review<0:
        raise ValueError('invalid workload')
    if any(not isinstance(e,Fraction) or e>1 for e in effects):
        raise ValueError('invalid effect')
    gross=sum(h*e for h,e in zip(hours,effects))
    return {'baseline':sum(hours),'gross':str(gross),'net':str(gross-review),'net_fraction':str((gross-review)/sum(hours))}

EFFECTS=tuple(Fraction(v,100) for v in (30,-5,20,-10))
BASE=Claim('F-55',1,'Harrowgate','throughput-v1','tool-v1')
VENDOR=Event('F-55',1,'Forgeline','throughput-v1','tool-v1','claimed','vendor','supported',('vendor-report-1',),'2026-01-31','2026-02-01','reviewer-1')
LOCAL=Event('F-55',1,'Harrowgate','throughput-v1','tool-v1','vendor','local_test','inconclusive',('local-test-1',),'2026-02-28','2026-03-01','reviewer-2')

def run():
    vendor=promote(BASE,VENDOR)
    try:
        promote(vendor,replace(LOCAL,scope='OtherCo'))
    except ValueError as e:
        denial=str(e)
    else:
        raise AssertionError('scope check failed')
    return {'synthetic_only':True,'routine_mix':reweight((400,300,200,100),EFFECTS,80),
            'difficult_mix':reweight((100,500,100,300),EFFECTS,80),
            'adverse_mix':reweight((400,300,200,100),tuple(e-Fraction(5,100) for e in EFFECTS),100),
            'ledger_example':asdict(promote(vendor,LOCAL)),'external_promotion_rejected':denial}
if __name__=='__main__': print(json.dumps(run(),indent=2))
