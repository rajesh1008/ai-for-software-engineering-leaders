"""Synthetic readiness inventory, paired assessment and remediation scheduling.
No runtime authorisation, identity verification, signatures or actual risk estimates.
"""
from dataclasses import dataclass, asdict
from fractions import Fraction
from hashlib import sha256
import json

PROFILES = ('advisory', 'bounded_patch', 'consequential')
RISK = {p: i for i,p in enumerate(PROFILES)}
LABELS = ('eligible', 'blocked', 'inconclusive')

@dataclass(frozen=True)
class Workflow:
    key: str
    revision: str
    profile: str
    owner: str

@dataclass(frozen=True)
class Rating:
    workflow: str
    revision: str
    profile: str
    assessor: str
    label: str
    evidence_digest: str
    observed_day: int

@dataclass(frozen=True)
class Remediation:
    key: str
    owner: str
    prerequisites: tuple[str, ...]
    unblocks: tuple[str, ...]


def fraction(n, d):
    return str(Fraction(n,d)) if d else None


def inventory_index(workflows):
    index = {}
    for w in workflows:
        if not all((w.key,w.revision,w.owner)) or w.profile not in PROFILES or w.key in index:
            raise ValueError('invalid or duplicate workflow')
        index[w.key] = w
    return index


def portfolio(workflows, ratings, *, cutoff, max_age):
    """Census of registered workflows; conditional bounds, not confidence intervals.
    Two distinct assessors with matching evidence digests and labels are required.
    Any visible stale/latest ambiguity, non-independent or unmatched evidence is unknown.
    A confirmed blocked workflow is never eligible by averaging. Stipulated evidence only.
    """
    if type(cutoff) is not int or type(max_age) is not int or min(cutoff,max_age)<0:
        raise ValueError('invalid clock')
    index = inventory_index(workflows)
    groups = {}
    for r in ratings:
        if (r.workflow not in index or r.profile not in PROFILES or not all((r.revision,r.assessor))
            or r.label not in LABELS or type(r.observed_day) is not int or r.observed_day<0
            or len(r.evidence_digest)!=64 or any(c not in '0123456789abcdef' for c in r.evidence_digest)):
            raise ValueError('invalid rating or unregistered workflow')
        w=index[r.workflow]
        if (r.revision,r.profile)!=(w.revision,w.profile) or r.observed_day>cutoff:
            continue
        groups.setdefault(w.key,[]).append(r)
    rows={}
    for key,w in sorted(index.items()):
        batch=groups.get(key,[])
        latest=[]
        for assessor in sorted({x.assessor for x in batch}):
            own=[x for x in batch if x.assessor==assessor]
            day=max(x.observed_day for x in own)
            latest.extend(x for x in own if x.observed_day==day)
        reason='unassessed'
        state='unknown'
        if latest:
            # Exactly two distinct assessor labels in this teaching protocol.
            if len(latest)!=2 or len({r.assessor for r in latest})!=2:
                reason='unpaired_or_ambiguous'
            elif any(r.assessor==w.owner for r in latest):
                reason='not_independent'
            elif any(cutoff-r.observed_day>max_age for r in latest):
                reason='stale'
            elif len({r.evidence_digest for r in latest})!=1:
                reason='different_evidence'
            elif len({r.label for r in latest})!=1:
                reason='disagreement'
            elif latest[0].label=='inconclusive':
                reason='inconclusive'
            else:
                state=latest[0].label; reason='paired_concordant'
        rows[key]={'profile':w.profile,'state':state,'reason':reason,
                   'ratings':[asdict(r) for r in sorted(latest,key=lambda x:(x.assessor,x.observed_day,x.label,x.evidence_digest))]}
    def summarise(batch):
        n=len(batch); e=sum(r['state']=='eligible' for r in batch); b=sum(r['state']=='blocked' for r in batch); u=n-e-b
        return {'registered':n,'eligible':e,'blocked':b,'unknown':u,
                'resolved_fraction':fraction(e+b,n),'eligible_lower':fraction(e,n),
                'eligible_upper':fraction(e+u,n),'eligible_among_resolved':fraction(e,e+b)}
    strata={p:summarise([r for r in rows.values() if r['profile']==p]) for p in PROFILES}
    payload={'cutoff':cutoff,'max_age':max_age,'inventory':[asdict(w) for w in sorted(index.values(),key=lambda w:w.key)],'rows':rows}
    digest=sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return {**payload,'snapshot_sha256':digest,'strata':strata,'overall':summarise(list(rows.values())),
            'all_registered_eligible_for_review':bool(rows) and all(r['state']=='eligible' for r in rows.values()),'authorised':False}


def calibration(cases):
    """Paired, pre-discussion decisions against independently stipulated references.
    Cases: (id, reference, first, second). Keep inconclusive distinct; count false
    eligibility only when reference is blocked; unresolvable references stay visible.
    No independence or population generalisation is asserted.
    """
    matrix={a:{b:0 for b in LABELS} for a in LABELS}; seen=set()
    reference_counts={a:0 for a in LABELS}; false=[0,0]; missed=[0,0]
    for key,ref,a,b in cases:
        if not key or key in seen or any(v not in LABELS for v in (ref,a,b)):
            raise ValueError('invalid calibration case')
        seen.add(key); matrix[a][b]+=1; reference_counts[ref]+=1
        for i,v in enumerate((a,b)):
            false[i]+=int(ref=='blocked' and v=='eligible')
            missed[i]+=int(ref=='eligible' and v!='eligible')
    n=len(seen); same=sum(matrix[x][x] for x in LABELS)
    if n:
        expected=Fraction(sum(sum(matrix[x].values())*sum(matrix[y][x] for y in LABELS) for x in LABELS),n*n)
        observed=Fraction(same,n)
        kappa=str((observed-expected)/(1-expected)) if expected!=1 else None
    else:
        kappa=None
    return {'n':n,'matrix':matrix,'reference_counts':reference_counts,'observed_agreement':fraction(same,n),
            'cohen_kappa':kappa,'false_eligible':false,
            'false_eligible_rate_on_blocked':[fraction(x,reference_counts['blocked']) for x in false],
            'missed_eligible':missed,'missed_eligible_rate':[fraction(x,reference_counts['eligible']) for x in missed]}


def remediation_order(workflows, tasks):
    """Dependency-constrained proposal, not a duration/capacity optimisation.
    Ready tasks inherit the highest risk of any reachable beneficiary. All tasks
    must name a direct or downstream beneficiary; a cycle or bad edge is rejected.
    """
    wf=inventory_index(workflows); by={}
    for t in tasks:
        if (not t.key or not t.owner or t.key in by or len(set(t.prerequisites))!=len(t.prerequisites)
            or len(set(t.unblocks))!=len(t.unblocks) or any(w not in wf for w in t.unblocks)):
            raise ValueError('invalid remediation')
        by[t.key]=t
    children={k:set() for k in by}
    for k,t in by.items():
        for p in t.prerequisites:
            if p not in by or p==k: raise ValueError('unknown or self prerequisite')
            children[p].add(k)
    memo={}; visiting=set()
    def beneficiaries(k):
        if k in visiting: raise ValueError('cyclic remediation')
        if k not in memo:
            visiting.add(k); out=set(by[k].unblocks)
            for c in sorted(children[k]): out.update(beneficiaries(c))
            visiting.remove(k); memo[k]=out
        return memo[k]
    for k in by:
        if not beneficiaries(k): raise ValueError('no downstream beneficiary')
    def priority(k):
        bs=memo[k]; return (-max(RISK[wf[w].profile] for w in bs),k)
    done=set(); order=[]
    while len(done)<len(by):
        ready=[k for k,t in by.items() if k not in done and set(t.prerequisites)<=done]
        if not ready: raise ValueError('cycle')
        k=min(ready,key=priority); done.add(k)
        order.append({'task':k,'owner':by[k].owner,'beneficiaries':sorted(memo[k]),
                      'highest_profile':PROFILES[-priority(k)[0]]})
    return order


def demonstration():
    workflows=[Workflow(k,'r1',p,'owner-'+k) for k,p in
        [('a1','advisory'),('a2','advisory'),('a3','advisory'),('a4','advisory'),
         ('b1','bounded_patch'),('b2','bounded_patch'),('b3','bounded_patch'),
         ('c1','consequential'),('c2','consequential')]]
    ratings=[]
    labels={'a1':('eligible','eligible'),'a2':('eligible','eligible'),'a3':('eligible','eligible'),
        'a4':('eligible','blocked'),'b1':('eligible','eligible'),'b2':('blocked','blocked'),
        'c1':('blocked','blocked')}
    for w in workflows:
        for i,label in enumerate(labels.get(w.key,())):
            ratings.append(Rating(w.key,w.revision,w.profile,'assessor-'+str(i),label,sha256(w.key.encode()).hexdigest(),9))
    cases=[('q1','eligible','eligible','eligible'),('q2','eligible','eligible','eligible'),
           ('q3','blocked','eligible','eligible'),('q4','blocked','blocked','blocked'),
           ('q5','blocked','blocked','inconclusive'),('q6','inconclusive','inconclusive','inconclusive')]
    tasks=[Remediation('source','domain-owner',(),()),Remediation('recovery','platform-owner',('source',),('c1',)),
           Remediation('oracle','assurance-owner',('source',),('b2',)),Remediation('inventory','portfolio-owner',(),('c2','b3')),
           Remediation('adjudicate','assurance-owner',(),('a4',))]
    return {'synthetic':True,'portfolio':portfolio(workflows,ratings,cutoff=10,max_age=3),
            'calibration':calibration(cases),'proposed_remediation_order':remediation_order(workflows,tasks)}

if __name__=='__main__': print(json.dumps(demonstration(),indent=2))
