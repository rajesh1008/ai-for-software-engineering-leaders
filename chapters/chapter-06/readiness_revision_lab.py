"""Fictional local transaction lab. Trusted caller identities; no live release or model calls."""
from dataclasses import asdict
from hashlib import sha256
import json
import sqlite3
from assurance_projection_lab import Observation, evaluate, fixture


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return sha256(canonical(value).encode()).hexdigest()


class Register:
    def __init__(self, path, contracts, observations, bindings, cutoff=2100):
        self.db = sqlite3.connect(path, isolation_level=None)
        self.db.executescript('''CREATE TABLE IF NOT EXISTS current_state(id INTEGER PRIMARY KEY CHECK(id=1), generation INTEGER, cutoff INTEGER, payload TEXT);
        CREATE TABLE IF NOT EXISTS reports(report_id TEXT PRIMARY KEY, generation INTEGER, audience TEXT, payload TEXT);
        CREATE TABLE IF NOT EXISTS approvals(report_id TEXT PRIMARY KEY, steward TEXT);
        CREATE TABLE IF NOT EXISTS reservations(request_id TEXT PRIMARY KEY, report_id TEXT, audience TEXT);''')
        initial = {'contracts':contracts, 'observations':[asdict(o) for o in observations],
                   'bindings':[[*k,v] for k,v in sorted(bindings.items())]}
        self.db.execute('INSERT OR IGNORE INTO current_state VALUES(1,1,?,?)',(cutoff,canonical(initial)))

    def close(self): self.db.close()

    def state(self):
        g,c,p = self.db.execute('SELECT generation,cutoff,payload FROM current_state WHERE id=1').fetchone()
        return g,c,json.loads(p)

    @staticmethod
    def assess(payload, cutoff):
        return evaluate(payload['contracts'],[Observation(**o) for o in payload['observations']],
                        cutoff=cutoff,scope='demo',bindings={(a,f):b for a,f,b in payload['bindings']})

    def _transaction(self, operation):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            result=operation()
            self.db.execute('COMMIT')
            return result
        except BaseException:
            self.db.execute('ROLLBACK')
            raise

    def replace_observation(self, observation, *, generation, owner, steward, checked):
        def op():
            g,c,p=self.state()
            k=(observation.arc,observation.field)
            matches=[x for x in p['contracts'] if (x['arc'],x['field'])==k]
            if (len(matches)!=1 or generation!=g or owner!=matches[0]['accountable_role']
                or steward!='independent-steward' or owner==steward or checked is not True):
                raise PermissionError('repair not accepted')
            p['observations']=[x for x in p['observations'] if (x['arc'],x['field'])!=k]+[asdict(observation)]
            # Evaluate the actual new source observation rather than inheriting its submitted status.
            result=next(x for x in self.assess(p,c) if (x['arc'],x['field'])==k)
            if result['status']!='ready': raise ValueError('repair does not satisfy contract')
            self.db.execute('UPDATE current_state SET generation=?,payload=? WHERE id=1',(g+1,canonical(p)))
            return g+1
        return self._transaction(op)

    def advance_cutoff(self, cutoff):
        def op():
            g,c,p=self.state()
            if type(cutoff) is not int or cutoff<=c: raise ValueError('cutoff must advance')
            self.db.execute('UPDATE current_state SET generation=?,cutoff=? WHERE id=1',(g+1,cutoff))
            return g+1
        return self._transaction(op)

    def freeze(self, audience='client-demo'):
        def op():
            if audience!='client-demo': raise PermissionError('unknown audience')
            g,c,p=self.state(); assessment=self.assess(p,c)
            # Fixed illustrative claim: complete engineering-intelligence arc, not arbitrary caller dependencies.
            rows=[r for r in assessment if r['arc']=='intelligence']
            if not rows: raise ValueError('empty claim inventory')
            payload={'generation':g,'cutoff':c,'audience':audience,'source_digest':digest(p),
                     'claim':'intelligence_full_arc','eligible':all(r['status']=='ready' for r in rows),
                     'counts':{s:sum(r['status']==s for r in assessment) for s in ('ready','red','unknown')}}
            rid=digest(payload)
            self.db.execute('INSERT OR IGNORE INTO reports VALUES(?,?,?,?)',(rid,g,audience,canonical(payload)))
            return rid,payload
        return self._transaction(op)

    def _current(self,rid,audience):
        row=self.db.execute('SELECT generation,audience,payload FROM reports WHERE report_id=?',(rid,)).fetchone()
        g,c,p=self.state()
        if not row or row[0]!=g or row[1]!=audience: raise PermissionError('stale or unbound report')
        v=json.loads(row[2])
        if digest(v)!=rid or v['source_digest']!=digest(p) or v['cutoff']!=c or not v['eligible']:
            raise PermissionError('invalid or ineligible report')
        return v

    def approve(self,rid,steward,audience='client-demo'):
        def op():
            if steward!='release-steward': raise PermissionError('unauthorised steward')
            self._current(rid,audience)
            self.db.execute('INSERT OR IGNORE INTO approvals VALUES(?,?)',(rid,steward))
        return self._transaction(op)

    def reserve(self,request,rid,audience='client-demo'):
        def op():
            if not request: raise ValueError('missing request identity')
            existing=self.db.execute('SELECT report_id,audience FROM reservations WHERE request_id=?',(request,)).fetchone()
            if existing:
                if existing!=(rid,audience): raise ValueError('request collision')
                return 'historical_receipt_only'
            self._current(rid,audience)
            if not self.db.execute('SELECT 1 FROM approvals WHERE report_id=?',(rid,)).fetchone():
                raise PermissionError('missing release approval')
            self.db.execute('INSERT INTO reservations VALUES(?,?,?)',(request,rid,audience))
            return 'reserved_not_delivered'
        return self._transaction(op)


def repaired_observations():
    c,o,b,_=fixture()
    return [Observation(x['arc'],x['field'],x['source'],'demo',2090,2080,b[(x['arc'],x['field'])],True,True,True,True)
            for x in c if x['field'] in ('review_event','incident_verdict')]


def demo():
    c,o,b,_=fixture(); r=Register(':memory:',c,o,b)
    try:
        old,p0=r.freeze(); history=[p0]
        for obs in repaired_observations():
            g,_,_=r.state(); owner=next(x['accountable_role'] for x in c if x['field']==obs.field)
            r.replace_observation(obs,generation=g,owner=owner,steward='independent-steward',checked=True)
            rid,p=r.freeze(); history.append(p)
        r.approve(rid,'release-steward'); receipt=r.reserve('demo-request',rid)
        r.advance_cutoff(2300); denied=False
        try: r.reserve('new-request',rid)
        except PermissionError: denied=True
        _,p4=r.freeze(); history.append(p4)
        return {'synthetic':True,'history':history,'reservation':receipt,'stale_release_denied':denied,
                'old_request_retry':r.reserve('demo-request',rid),'delivery_performed':False}
    finally: r.close()

if __name__=='__main__': print(json.dumps(demo(),indent=2))
