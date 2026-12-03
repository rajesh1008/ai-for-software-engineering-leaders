"""Synthetic teaching fixtures: common-period comparison and transactional promotion.
SQLite transaction is local only; no repository, model, or production access.
"""
import json, sqlite3
from dataclasses import dataclass

@dataclass(frozen=True)
class Work:
    key: str
    period: str
    items: int
    prs: int
    reviews: int | None
    strategy: str


def compare(rows, inventory):
    expected = {(k,p) for k in inventory for p in ('before','after')}
    seen = {}
    for r in rows:
        ident = (r.key,r.period)
        if ident in seen or ident not in expected:
            raise ValueError('duplicate or unexpected cohort')
        if any(type(v) is not int or v < 0 for v in (r.items,r.prs)) or (r.reviews is not None and (type(r.reviews) is not int or not 0 <= r.reviews <= r.prs)):
            raise ValueError('invalid counts')
        if not r.strategy: raise ValueError('missing strategy')
        seen[ident] = r
    if set(seen) != expected: raise ValueError('incomplete panel')
    totals = {}
    for period in ('before','after'):
        cells = [r for r in rows if r.period == period]
        totals[period] = {'items':sum(r.items for r in cells),'prs':sum(r.prs for r in cells),
            'review_coverage':None if any(r.reviews is None for r in cells) or not sum(r.prs for r in cells) else sum(r.reviews for r in cells)/sum(r.prs for r in cells)}
    changed = sorted(k for k in inventory if seen[k,'before'].strategy != seen[k,'after'].strategy)
    return {'periods':totals,'changed_strategy':changed,'comparable_pr_count':not changed,'causal_claim':False}


def setup(db):
    db.executescript('''CREATE TABLE target (id INTEGER PRIMARY KEY CHECK(id=1), head TEXT NOT NULL, generation INTEGER NOT NULL, policy TEXT NOT NULL);
    INSERT INTO target VALUES (1,'base1',1,'p1');
    CREATE TABLE receipt (request TEXT PRIMARY KEY, expected TEXT NOT NULL, candidate TEXT NOT NULL, generation INTEGER NOT NULL, policy TEXT NOT NULL);''')


def promote(db, request, base, candidate, generation, policy, tested, approved, *, authority=False):
    """One local DB transaction serialises target CAS and receipt insertion.
    Verification inputs are stipulated; no actual Git update or trusted attestation.
    """
    if not request or not candidate or candidate == base or not authority or tested != candidate or approved != candidate:
        return 'denied'
    db.execute('BEGIN IMMEDIATE')
    try:
        prior = db.execute('SELECT expected,candidate,generation,policy FROM receipt WHERE request=?',(request,)).fetchone()
        if prior is not None:
            db.rollback()
            return 'already_applied' if prior == (base,candidate,generation,policy) else 'request_conflict'
        n = db.execute('UPDATE target SET head=?, generation=generation+1 WHERE id=1 AND head=? AND generation=? AND policy=?',(candidate,base,generation,policy)).rowcount
        if n != 1:
            db.rollback(); return 'stale'
        db.execute('INSERT INTO receipt VALUES (?,?,?,?,?)',(request,base,candidate,generation,policy))
        db.commit(); return 'applied'
    except BaseException:
        db.rollback(); raise


def fixture():
    return [Work('A','before',20,20,20,'one-per-item'),Work('B','before',20,20,20,'one-per-item'),Work('A','after',20,40,40,'split'),Work('B','after',20,20,None,'one-per-item')]

if __name__ == '__main__':
    db=sqlite3.connect(':memory:',isolation_level=None);setup(db)
    args=('R1','base1','candidate1',1,'p1','candidate1','candidate1')
    out={'comparison':compare(fixture(),{'A','B'}),'promotion':[promote(db,*args,authority=True),promote(db,*args,authority=True),promote(db,'R2','base1','candidate2',1,'p1','candidate2','candidate2',authority=True)],'target':db.execute('SELECT head,generation FROM target').fetchone(),'receipt_count':db.execute('SELECT count(*) FROM receipt').fetchone()[0]}
    print(json.dumps(out,indent=2))
