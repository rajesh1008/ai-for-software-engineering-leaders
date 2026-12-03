"""Synthetic action admission, fixed-fixture independent execution and local settlement.
No OS sandbox, provider integration, model call, actual money or arbitrary code execution.
"""
from dataclasses import dataclass
from pathlib import Path
from contextlib import contextmanager
import hashlib
import json
import sqlite3
import subprocess
import sys
import tempfile

WORKER=Path(__file__).with_name('candidate_worker_c069.py')
CONTRACT='RET-7/acceptance-v1'
CASES=((-1,'invalid'),(0,'eligible'),(29,'eligible'),(30,'eligible'),(31,'expired'),(60,'expired'),(True,'invalid'),('30','invalid'))

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

@dataclass(frozen=True)
class RuntimeProfile:
    generation: int
    image_digest: str
    network: str
    credentials: bool
    writable_paths: tuple
    max_seconds: int

@dataclass(frozen=True)
class Action:
    verb: str
    path: str
    revision: str
    generation: int
    seconds: int

PROFILE=RuntimeProfile(8,'fixture-image-id','none',False,('scratch/result.json',),10)

# Exact typed path match deliberately avoids claiming this is filesystem confinement.
def admit(action, profile, expected_revision):
    if profile.network!='none' or profile.credentials or profile.max_seconds <= 0:
        return 'escalate-profile'
    if profile.generation != action.generation or action.revision != expected_revision:
        return 'escalate-stale'
    if type(action.seconds) is not int or not 0 < action.seconds <= profile.max_seconds:
        return 'escalate-budget'
    if action.verb=='verify-fixture' and action.path=='candidate_worker_c069.py':
        return 'eligible'
    if action.verb=='write-result' and action.path in profile.writable_paths:
        return 'eligible'
    return 'deny-scope'

def verify_fixture(variant, expected_candidate, profile=PROFILE):
    if variant not in ('inclusive','exclusive','always-allow'):
        raise ValueError('unknown fixture variant')
    if admit(Action('verify-fixture','candidate_worker_c069.py',expected_candidate,profile.generation,3),profile,expected_candidate)!='eligible':
        raise ValueError('profile not eligible')
    # The worker is repository-owned, not a candidate-supplied pathname or script.
    # Hash binds bytes observed before launch; hostile filesystem races are out of scope.
    actual=candidate_id(variant)
    if actual!=expected_candidate:
        raise ValueError('candidate identity mismatch')
    cp=subprocess.run([sys.executable,'-I',str(WORKER)],input=json.dumps({'variant':variant,'ages':[a for a,_ in CASES]}),text=True,capture_output=True,timeout=3,check=True)
    if candidate_id(variant)!=actual:
        raise ValueError('candidate changed during execution')
    result=json.loads(cp.stdout)
    if not isinstance(result,list) or len(result)!=len(CASES):
        raise ValueError('invalid result cardinality')
    failures=[{'case':age,'expected':expected,'actual':seen} for (age,expected),seen in zip(CASES,result) if seen!=expected]
    return {'candidate':actual,'contract':CONTRACT,'profile_generation':profile.generation,'profile_image':profile.image_digest,
            'cases':len(CASES),'failures':failures,'verdict':'pass' if not failures else 'fail','independent_expected_fixture':True}

def candidate_id(variant):
    return digest({'worker_sha256':hashlib.sha256(WORKER.read_bytes()).hexdigest(),'variant':variant})

def checklist(receipt, candidate, profile, *, scope_ok, reviewer_authorised, unresolved):
    if not scope_ok or unresolved or not reviewer_authorised:
        return 'withheld'
    if (receipt.get('candidate'),receipt.get('contract'),receipt.get('profile_generation'),receipt.get('profile_image')) != (candidate,CONTRACT,profile.generation,profile.image_digest):
        return 'withheld'
    if receipt.get('verdict')!='pass' or receipt.get('cases')!=len(CASES) or receipt.get('failures')!=[]:
        return 'withheld'
    return 'eligible-for-human-review'  # no authenticity or release assertion

class Settlement:
    """Local reservations and receipts; ambiguous usage retains the full hold."""
    def __init__(self,path):
        self.db=sqlite3.connect(path,isolation_level=None,timeout=2)
    def close(self): self.db.close()
    def init(self,cap,generation):
        if type(cap) is not int or cap<0: raise ValueError('cap')
        self.db.executescript('CREATE TABLE allocation(cap INTEGER,generation INTEGER); CREATE TABLE work(id TEXT PRIMARY KEY, held INTEGER, generation INTEGER, status TEXT, used INTEGER, receipt TEXT);')
        self.db.execute('INSERT INTO allocation VALUES (?,?)',(cap,generation))
    @contextmanager
    def transaction(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK')
            raise
    def balance(self):
        cap,generation=self.db.execute('SELECT cap,generation FROM allocation').fetchone()
        held,used=self.db.execute("SELECT COALESCE(SUM(CASE WHEN status!='settled' THEN held ELSE 0 END),0),COALESCE(SUM(CASE WHEN status='settled' THEN used ELSE 0 END),0) FROM work").fetchone()
        return {'cap':cap,'held':held,'used':used,'available':cap-held-used,'generation':generation}
    def reserve(self,key,units,generation):
        if not key or type(units) is not int or units<=0: raise ValueError('invalid reservation')
        with self.transaction():
            prior=self.db.execute('SELECT held,generation FROM work WHERE id=?',(key,)).fetchone()
            if prior:
                if prior!=(units,generation): raise ValueError('request collision')
                return 'historical'
            b=self.balance()
            if generation!=b['generation']: raise ValueError('stale generation')
            if units>b['available']: raise ValueError('insufficient capacity')
            self.db.execute("INSERT INTO work VALUES (?,?,?,'reserved',NULL,NULL)",(key,units,generation))
            return 'reserved'
    def ambiguous(self,key):
        with self.transaction():
            row=self.db.execute('SELECT status FROM work WHERE id=?',(key,)).fetchone()
            if not row or row[0]=='settled': raise ValueError('invalid state')
            self.db.execute("UPDATE work SET status='ambiguous' WHERE id=?",(key,))
            return 'ambiguous'
    def settle(self,key,units,receipt,generation,*,trusted=False):
        if not trusted or not receipt or type(units) is not int or units<0: raise ValueError('unverified usage')
        with self.transaction():
            row=self.db.execute('SELECT held,generation,status,used,receipt FROM work WHERE id=?',(key,)).fetchone()
            if not row or generation!=row[1]: raise ValueError('binding mismatch')
            if row[2]=='settled':
                if (units,receipt)!=(row[3],row[4]): raise ValueError('settlement collision')
                return 'historical'
            if self.db.execute('SELECT 1 FROM work WHERE receipt=?',(receipt,)).fetchone(): raise ValueError('receipt reused')
            self.db.execute("UPDATE work SET status='settled',used=?,receipt=? WHERE id=?",(units,receipt,key))
            # Actual charge is never silently clipped to the reserved quantity.
            return 'overrun' if units>row[0] else 'settled'

def demo():
    accepted=verify_fixture('inclusive',candidate_id('inclusive'))
    faulty=verify_fixture('exclusive',candidate_id('exclusive'))
    overbroad=verify_fixture('always-allow',candidate_id('always-allow'))
    with tempfile.TemporaryDirectory() as tmp:
        ledger=Settlement(Path(tmp)/'ledger.db'); ledger.init(10,8)
        try:
            ledger.reserve('job-1',6,8); ledger.reserve('job-2',4,8)
            ledger.ambiguous('job-1'); before=ledger.balance()
            ledger.settle('job-2',2,'receipt-2',8,trusted=True); middle=ledger.balance()
            ledger.settle('job-1',7,'receipt-1',8,trusted=True); after=ledger.balance()
        finally: ledger.close()
    return {'synthetic':True,'model_calls':0,'os_isolation_tested':False,'acceptance':{'inclusive':accepted,'exclusive':faulty,'always_allow':overbroad},'budget':{'ambiguous':before,'second_settled':middle,'both_settled':after}}

if __name__=='__main__': print(json.dumps(demo(),indent=2))
