"""Synthetic retrieval labels and local SQLite resource reservation; no model or provider."""
from dataclasses import dataclass
import hashlib, json, sqlite3, tempfile
from pathlib import Path

@dataclass(frozen=True)
class Evidence:
    key: str
    role: str
    rule: str
    text: str

def evaluate(ranked, gold, k):
    if type(k) is not int or k < 1 or len(set(ranked)) != len(ranked):
        raise ValueError('invalid ranking')
    chosen = set(ranked[:k]); gold = set(gold)
    hits = len(chosen & gold)
    return {'precision': hits/len(chosen) if chosen else None,
            'recall': hits/len(gold) if gold else None,
            'no_gold': not gold, 'returned': len(chosen)}

def assemble(selected, trusted, required, generation):
    if len(set(selected)) != len(selected): raise ValueError('duplicate')
    if any(k not in trusted for k in selected): raise ValueError('unentitled')
    docs = [trusted[k] for k in selected]
    if any(trusted[k].key != k for k in selected): raise ValueError('identity mismatch')
    # In this closed fixture the authority catalogue is complete and trusted.
    rules = {d.rule for d in trusted.values() if d.role == 'current'}
    if len(rules) != 1: return 'abstain-authority', None
    if not set(required).issubset(selected): return 'abstain-missing', None
    if not any(d.role == 'current' for d in docs): return 'abstain-missing', None
    payload = {'generation': generation, 'documents': [dict(key=d.key,role=d.role,text=d.text) for d in docs]}
    return 'ready', json.dumps(payload, ensure_ascii=False, separators=(',', ':'), sort_keys=True).encode('utf-8')

def digest(payload): return hashlib.sha256(payload).hexdigest()

class Budget:
    def __init__(self, path):
        self.db = sqlite3.connect(path, isolation_level=None, timeout=2)
    def init(self, limit, context):
        self.db.executescript('CREATE TABLE allocation (cap INTEGER, context TEXT); CREATE TABLE reservations (id TEXT PRIMARY KEY, action TEXT, units INTEGER, context TEXT);')
        self.db.execute('INSERT INTO allocation VALUES (?,?)',(limit,context))
    def reserve(self, request, action, units, context):
        if type(units) is not int or units <= 0 or not request: raise ValueError('invalid request')
        if action != 'local-test': raise ValueError('forbidden action')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            old = self.db.execute('SELECT action,units,context FROM reservations WHERE id=?',(request,)).fetchone()
            if old:
                if old != (action,units,context): raise ValueError('request conflict')
                result = 'historical'
            else:
                limit, current = self.db.execute('SELECT cap,context FROM allocation').fetchone()
                if context != current: raise ValueError('stale context')
                used = self.db.execute('SELECT COALESCE(SUM(units),0) FROM reservations').fetchone()[0]
                if used + units > limit: raise ValueError('budget exhausted')
                self.db.execute('INSERT INTO reservations VALUES (?,?,?,?)',(request,action,units,context))
                result = 'reserved'
            self.db.execute('COMMIT'); return result
        except Exception:
            self.db.execute('ROLLBACK'); raise
    def close(self): self.db.close()

def fixture():
    return {'spec':Evidence('spec','current','30 inclusive','RET-7: at most 30 days'),
            'consumer':Evidence('consumer','evidence','','Checkout uses producer response'),
            'old':Evidence('old','historical','60 inclusive','Historical 60 day rule'),
            'example':Evidence('example','evidence','','Example showing day 29')}

def demo():
    docs=fixture(); status, payload=assemble(['spec','consumer'],docs,{'spec','consumer'},7)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'budget.db'; a=Budget(path); a.init(5,digest(payload)); b=Budget(path)
        try:
            first=a.reserve('a','local-test',3,digest(payload))
            try: b.reserve('b','local-test',3,digest(payload))
            except ValueError as exc: second=str(exc)
            retry=b.reserve('a','local-test',3,digest(payload))
        finally: a.close(); b.close()
    return {'synthetic':True,'model_calls':0,'ranking':evaluate(['old','spec','example','consumer'],{'spec','consumer'},3),
            'no_gold':evaluate(['old'],set(),3),'context_status':status,'context_sha256':digest(payload),
            'reservation':[first,second,retry]}
if __name__=='__main__': print(json.dumps(demo(),indent=2))
