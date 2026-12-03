"""Synthetic discovery worksheet, not a model, interview transcript or authorisation service."""
from dataclasses import dataclass, asdict, replace
import json

@dataclass(frozen=True)
class Note:
    note_id: str
    role: str
    subject: str
    assertion: str
    reference: str

ROLES = ('CTO', 'VP engineering', 'Lead reviewer', 'Platform', 'Product owner', 'Security', 'Finance')
NOTES = [
    Note('N1','CTO','purpose','reduce review delay','meeting-note-1'),
    Note('N2','VP engineering','change_record_owner','delivery team','meeting-note-2'),
    Note('N3','Lead reviewer','change_record_owner','platform team','meeting-note-3'),
    Note('N4','Platform','revision_join','current-run join missing','sample-inspection-4'),
    Note('N5','Product owner','acceptance','test proposal is not accepted test','meeting-note-5'),
    Note('N6','Security','permission','read-only investigation','meeting-note-6'),
    Note('N7','Finance','benefit','total effort not author effort alone','meeting-note-7'),
]
REQUIRED = ('change_record_owner','revision_join','permission','acceptance','benefit')
# Explicit, narrow field-specific admissibility rules. These are stipulated policy,
# not facts obtained from the interview notes. Real validation must inspect sources.
EXPECTED = {'revision_join':'revision-specific sample verified', 'permission':'read-only scope verified',
            'acceptance':'acceptance contract verified','benefit':'comparator defined'}

@dataclass(frozen=True)
class Finding:
    subject: str
    value: str
    evidence_id: str
    accountable_role: str
    reviewed: bool
    note_ids: tuple[str,...]

OWNERS = {'change_record_owner':'VP engineering','revision_join':'Platform',
          'permission':'Security','acceptance':'Product owner','benefit':'Finance'}

def assess(notes, findings=()):
    notes, findings = list(notes), list(findings)
    ids=[n.note_id for n in notes]
    if len(ids)!=len(set(ids)): raise ValueError('duplicate note identity')
    if any(not all((n.note_id,n.subject,n.assertion,n.reference)) or n.role not in ROLES for n in notes):
        raise ValueError('invalid note')
    fs={f.subject:f for f in findings}
    if len(fs)!=len(findings) or not set(fs)<=set(REQUIRED): raise ValueError('invalid finding inventory')
    rows=[]
    for subject in REQUIRED:
        group=[n for n in notes if n.subject==subject]
        claims=sorted({n.assertion for n in group})
        f=fs.get(subject)
        covered={n.note_id for n in group}
        valid=bool(f and type(f.reviewed) is bool and f.reviewed and f.evidence_id and f.value.strip() and f.accountable_role==OWNERS[subject] and set(f.note_ids)==covered and len(f.note_ids)==len(covered) and covered and (subject not in EXPECTED or f.value==EXPECTED[subject]))
        status='reviewed fixture' if valid else 'contradictory' if len(claims)>1 else 'unverified' if claims else 'missing'
        rows.append({'subject':subject,'claims':claims,'note_ids':sorted(covered),'status':status,'value':f.value if valid else None,'evidence_id':f.evidence_id if valid else None,'owner':OWNERS[subject]})
    missing_roles=sorted(set(ROLES)-{n.role for n in notes})
    ready=not missing_roles and all(r['status']=='reviewed fixture' for r in rows)
    return {'rows':rows,'missing_roles':missing_roles,'diagnostic_ready':ready,'production_authorised':False}

# A second explicitly synthetic input, representing completed source checks. Not an actual sign-off.
COMPLETE=[Finding(s,EXPECTED.get(s,'delivery team'),f'fixture-check-{i}',OWNERS[s],True,tuple(n.note_id for n in NOTES if n.subject==s)) for i,s in enumerate(REQUIRED,1)]

def demo():
    return {'initial':assess(NOTES),'reconciled_fixture':assess(NOTES,COMPLETE),'missing_role':assess(NOTES[:-1],COMPLETE)}
if __name__=='__main__': print(json.dumps(demo(),indent=2))
