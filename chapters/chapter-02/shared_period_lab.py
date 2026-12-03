"""C026 synthetic portfolio: arithmetic and rejection paths, not causal or field evidence.
Money is stipulated USD; periods are half-open; dates are fictional exercise dates.
"""
from datetime import date, timedelta
from fractions import Fraction as F
from collections import Counter, defaultdict
from statistics import median
import json
from attribution_lab import Observation, contrast


def delivery(rows, start, end, as_of):
    if not start < end or as_of < end: raise ValueError('invalid period/cutoff')
    seen=set(); mature=[]; pending=[]; open_items=[]; elapsed=[]
    for key, requested, released, rework in rows:
        if not key or key in seen: raise ValueError('duplicate request')
        seen.add(key)
        if not start <= requested < end: raise ValueError('out-of-period request')
        if released is not None and not requested <= released <= as_of: raise ValueError('invalid release date')
        if rework is not None and F(rework)<0: raise ValueError('negative rework')
        if released is None:
            if rework is not None: raise ValueError('unreleased rework outcome')
            open_items.append(key); continue
        elapsed.append((released-requested).days)
        if released+timedelta(days=14)>as_of or rework is None:
            pending.append(key)
        else: mature.append((key,F(rework)))
    return {'eligible':len(seen),'released':len(elapsed),'unreleased':open_items,
            'released_median_days':str(median(map(F,elapsed))) if elapsed else None,
            'mature_complete':len(mature),'immature_or_unknown':pending,
            'identified_rework_hours':str(sum((h for _,h in mature),F(0))),
            'all_outcomes_known':not pending and not open_items}


def allocate(events, rows):
    """Conserve each original receipt/activity, even when allocation IDs differ.
    Keep USD obligations and hours in separate dimensions. Unknown stays unknown.
    """
    originals={}
    for key, unit, amount in events:
        if not key or key in originals or unit not in ('USD','hours'): raise ValueError('invalid original event')
        if amount is not None and F(amount)<0: raise ValueError('negative original')
        originals[key]=(unit,None if amount is None else F(amount))
    seen=set(); used=defaultdict(F); totals=defaultdict(F)
    for alloc_id,key,arc,share in rows:
        if not alloc_id or alloc_id in seen or key not in originals: raise ValueError('duplicate allocation or missing original')
        seen.add(alloc_id)
        if arc not in ('time','rework','incidents','legacy','programme'): raise ValueError('unknown arc')
        unit,amount=originals[key]; share=F(share)
        if not 0<share<=1: raise ValueError('invalid share')
        used[key]+=share
        if used[key]>1: raise ValueError('original event overallocated')
        if amount is not None: totals[arc,unit]+=amount*share
    return {'identified_totals':{f'{a}:{u}':str(v) for (a,u),v in sorted(totals.items())},
            'unknown_originals':sorted(k for k,(_,a) in originals.items() if a is None),
            'unallocated_share':{k:str(1-used[k]) for k in originals if used[k]<1},
            'complete':all(a is not None and used[k]==1 for k,(_,a) in originals.items())}


def incidents(events, exposure):
    if exposure<=0: raise ValueError('exposure must be positive')
    seen=set(); counts=Counter()
    for key,severity in events:
        if not key or key in seen or severity not in ('critical','major','minor','unknown'): raise ValueError('invalid incident')
        seen.add(key); counts[severity]+=1
    return {'exposure_service_days':exposure,'counts':{s:counts[s] for s in ('critical','major','minor','unknown')},
            'incidents_per_100_service_days':str(F(100*len(seen),exposure)),
            'severity_complete':not counts['unknown']}


def paired_risk(rows):
    """Matched scenarios, not confidence interval. Each pair uses same horizon/exposure.
    Per scenario, severities are mutually exclusive and their probabilities sum <= 1.
    """
    out={}
    for scenario, exposure, before, after in rows:
        if not scenario or scenario in out or exposure<=0: raise ValueError('invalid pair')
        def expected(terms):
            if terms is None: return None
            if any(not 0<=F(p)<=1 or F(loss)<0 for p,loss in terms): raise ValueError('invalid risk term')
            if sum((F(p) for p,_ in terms),F(0))>1: raise ValueError('nonexclusive risk mass')
            return sum((F(p)*F(loss) for p,loss in terms),F(0))
        b,a=expected(before),expected(after)
        out[scenario]={'exposure':exposure,'before':None if b is None else str(b),'after':None if a is None else str(a),
                       'conditional_reduction':None if b is None or a is None else str(b-a)}
    vals=[F(v['conditional_reduction']) for v in out.values() if v['conditional_reduction'] is not None]
    return {'pairs':out,'known_pair_range':[str(min(vals)),str(max(vals))] if vals else None,
            'all_pairs_known':bool(out) and len(vals)==len(out),'causal_claim_authorised':False}


def seats(purchased, entitled, active, price, next_commitment, migration_check):
    if not 0<=active<=entitled<=purchased or min(price,next_commitment)<0: raise ValueError('invalid seats or price')
    if migration_check not in ('pass','fail','unknown'): raise ValueError('invalid transition disposition')
    return {'purchased':purchased,'entitled':entitled,'active':active,'committed_cost':str(F(purchased)*F(price)),
            'cost_per_active':str(F(purchased)*F(price)/active) if active else None,
            'next_period_contract_delta':str(F(purchased)*F(price)-F(next_commitment)),
            'alternative_operationally_validated':migration_check=='pass','renewal_authorised':False}


def fixture():
    d=date.fromisoformat; start,end,cutoff=map(d,('2026-07-01','2026-08-01','2026-08-15'))
    events=[('credit-note-A','USD',1200),('response-invoice-B','USD',800),('activity-C','hours',12),('credit-note-D','USD',None)]
    allocations=[('a1','credit-note-A','incidents','3/4'),('a2','credit-note-A','incidents','1/4'),
                 ('a3','response-invoice-B','incidents',1),('a4','activity-C','rework','1/2'),('a5','activity-C','incidents','1/2'),('a6','credit-note-D','incidents',1)]
    policy=[Observation('before',False,False,F(10),'July','eligible-v2','days'),Observation('both',True,True,F(6),'July','eligible-v2','days'),
            Observation('ai',True,False,F(9),'July','eligible-v2','days'),Observation('small',False,True,F(8),'July','eligible-v2','days')]
    risk=[('low',100,[('1/10',10000),('1/5',2000)],[('1/20',10000),('1/5',2000)]),
          ('adverse',100,[('1/10',10000),('1/5',2000)],[('3/20',10000),('1/5',2000)]),('unresolved',100,[('1/10',10000)],None)]
    return {'synthetic':True,'period':[str(start),str(end)],'as_of':str(cutoff),
       'delivery':delivery([('w1',d('2026-07-01'),d('2026-07-06'),3),('w2',d('2026-07-03'),d('2026-07-12'),3),
                            ('w3',d('2026-07-25'),d('2026-08-10'),None),('w4',d('2026-07-26'),None,None)],start,end,cutoff),
       'events':allocate(events,allocations),'incident_baseline':incidents([('i1','major'),('i2','minor')],100),
       'incident_candidate':incidents([('j1','critical'),('j2','minor'),('j3','unknown')],200),
       'risk':paired_risk(risk),'seats':seats(40,36,24,75,2400,'unknown'),
       'legacy':{'conditional_benefit_USD':12000,'implementation_verification_transition_USD':10500,'conditional_surplus_USD':1500,'required_check':'unknown','release_authorised':False},
       'joint_only_days':contrast(policy[:2]),'four_cell_days':contrast(policy), 'portfolio_roi':None}

if __name__=='__main__': print(json.dumps(fixture(),indent=2))
