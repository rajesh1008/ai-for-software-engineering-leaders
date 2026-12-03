"""Fictional local review queue. SQLite atomic effect + receipt; no external tools.
Trusted approvals/capabilities supplied by test harness, not authenticated here.
"""
from dataclasses import dataclass, asdict
import sqlite3, hashlib, json

@dataclass(frozen=True)
class Proposal:
    principal: str
    tenant: str
    target: str
    revision: int
    policy: str
    operation: str
    label: str
    key: str

    def digest(self):
        return hashlib.sha256(json.dumps(asdict(self),sort_keys=True,separators=(',',':')).encode()).hexdigest()

@dataclass(frozen=True)
class Approval:
    digest: str
    reviewer: str
    expiry: int

class Denied(ValueError): pass
class LostResponse(RuntimeError): pass

def initialise(db):
    db.executescript('''CREATE TABLE IF NOT EXISTS target(tenant TEXT, name TEXT, revision INTEGER, label TEXT, PRIMARY KEY(tenant,name));
    CREATE TABLE IF NOT EXISTS receipt(principal TEXT, tenant TEXT, key TEXT, digest TEXT, name TEXT, revision INTEGER, label TEXT, PRIMARY KEY(principal,tenant,key));
    INSERT OR IGNORE INTO target VALUES('demo','pr-17',7,'untriaged');''')

def execute(db, p, approval, *, caller, grants, policy, now, lose_response=False, abort_before_commit=False):
    # The caller, policy, grants, approval and clock belong to the trusted harness.
    if not isinstance(p,Proposal) or any(type(x) is not str or not x for x in (p.principal,p.tenant,p.target,p.policy,p.operation,p.label,p.key)) or type(p.revision) is not int or p.revision<0:
        raise Denied('invalid proposal')
    if caller != p.principal or (caller,p.tenant,p.target,p.operation) not in grants:
        raise Denied('capability')
    if p.operation != 'set-review-label' or p.label not in {'needs-review','triaged'} or p.policy != policy:
        raise Denied('policy')
    if not isinstance(approval,Approval) or not approval.reviewer or approval.reviewer == caller or approval.digest != p.digest() or type(approval.expiry) is not int or now >= approval.expiry:
        raise Denied('approval')
    db.execute('BEGIN IMMEDIATE')
    try:
        row=db.execute('SELECT digest,name,revision,label FROM receipt WHERE principal=? AND tenant=? AND key=?',(caller,p.tenant,p.key)).fetchone()
        if row:
            if row[0]!=p.digest(): raise Denied('key conflict')
            db.commit()
            return {'status':'replayed_receipt','target':row[1],'revision':row[2],'label':row[3]}
        n=db.execute('UPDATE target SET label=?,revision=revision+1 WHERE tenant=? AND name=? AND revision=?',(p.label,p.tenant,p.target,p.revision)).rowcount
        if n!=1: raise Denied('revision precondition')
        db.execute('INSERT INTO receipt VALUES(?,?,?,?,?,?,?)',(caller,p.tenant,p.key,p.digest(),p.target,p.revision+1,p.label))
        if abort_before_commit: raise RuntimeError('injected rollback')
        db.commit()
    except BaseException:
        db.rollback()
        raise
    if lose_response: raise LostResponse('commit completed; response unavailable')
    return {'status':'committed','target':p.target,'revision':p.revision+1,'label':p.label}

def readback(db,p,*,caller,read_grants):
    if caller!=p.principal or (caller,p.tenant,p.target) not in read_grants: raise Denied('read capability')
    receipt=db.execute('SELECT digest,name,revision,label FROM receipt WHERE principal=? AND tenant=? AND key=?',(caller,p.tenant,p.key)).fetchone()
    if not receipt: return {'status':'no_receipt'}
    if receipt[0]!=p.digest(): raise Denied('key conflict')
    current=db.execute('SELECT revision,label FROM target WHERE tenant=? AND name=?',(p.tenant,p.target)).fetchone()
    return {'status':'historical_effect_confirmed','receipt_revision':receipt[2],'receipt_label':receipt[3], 'current_revision':current[0] if current else None,'current_label':current[1] if current else None,'still_current':current==receipt[2:]}

P=Proposal('worker','demo','pr-17',7,'policy-1','set-review-label','needs-review','request-1')
GRANTS={('worker','demo','pr-17','set-review-label')}
READ={('worker','demo','pr-17')}
def approval(p=P): return Approval(p.digest(),'reviewer',100)
def demo():
    from dataclasses import replace
    db=sqlite3.connect(':memory:'); initialise(db)
    args=dict(caller='worker',grants=GRANTS,policy='policy-1',now=10)
    outcomes=[]
    try: execute(db,P,approval(),**args,lose_response=True)
    except LostResponse: outcomes.append('response_lost_after_commit')
    outcomes.append(readback(db,P,caller='worker',read_grants=READ))
    outcomes.append(execute(db,P,approval(),**args))
    stale=replace(P,key='request-2')
    try: execute(db,stale,approval(stale),**args)
    except Denied as e: outcomes.append(str(e))
    newer=replace(P,revision=8,key='request-3',label='triaged')
    outcomes.append(execute(db,newer,approval(newer),**args))
    outcomes.append(readback(db,P,caller='worker',read_grants=READ))
    return {'synthetic':True,'outcomes':outcomes,'receipts':db.execute('SELECT count(*) FROM receipt').fetchone()[0]}
if __name__=='__main__': print(json.dumps(demo(),indent=2))
