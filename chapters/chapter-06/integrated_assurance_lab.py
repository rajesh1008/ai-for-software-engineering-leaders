"""Local synthetic assurance-chain exercise. Identities and source authenticity are assumed.
No signing, model execution, external release, or production transport occurs.
"""
from dataclasses import replace
from hashlib import sha256
import json
from readiness_revision_lab import Register, canonical, digest
from assurance_projection_lab import fixture as inventory_fixture, Observation
from material_change_gateway_lab import fixture as trace_fixture, client_trace

ARCS = ('intelligence', 'review-test', 'migration', 'assistant')


def arc_states(rows):
    result = {}
    for arc in ARCS:
        subset = [row['status'] for row in rows if row['arc'] == arc]
        result[arc] = ('red' if 'red' in subset else 'unknown' if len(subset) != 6 or
                       any(s != 'ready' for s in subset) else 'ready')
    return result


class Chain(Register):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.db.executescript('''CREATE TABLE IF NOT EXISTS chain_reports(id TEXT PRIMARY KEY, payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS chain_approvals(id TEXT PRIMARY KEY, steward TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS chain_reservations(request TEXT PRIMARY KEY, report_id TEXT NOT NULL);''')

    def freeze_chain(self, artifact: bytes, trace_args, *, audience='client-demo'):
        def op():
            if audience != 'client-demo' or trace_args['policy'] != 'p3':
                raise PermissionError('unrecognised audience or policy')
            g, c, p = self.state()
            rows = self.assess(p, c)
            states = arc_states(rows)
            if states['review-test'] != 'ready':
                raise PermissionError('review-test dependencies not ready')
            artifact_hash = sha256(artifact).hexdigest()
            # In this fixture the candidate revision is the hash of the artefact bytes.
            bindings = {(a,f):b for a,f,b in p['bindings']}
            if (bindings.get(('review-test','candidate_digest')) != artifact_hash or
                    trace_args['head'] != artifact_hash or trace_args['scope'] != 'demo'):
                raise PermissionError('candidate binding mismatch')
            trace = client_trace(**trace_args)
            # Deliberately omit internal path, reviewer identity, raw prompts and source inventory.
            projection = {'claim_id':'review_test_evidence_ready', 'artifact_sha256':artifact_hash,
                          'trace':trace, 'audience':audience}
            payload = {'generation':g, 'cutoff':c, 'source_digest':digest(p),
                       'projection':projection}
            rid = digest(payload)
            self.db.execute('INSERT OR IGNORE INTO chain_reports VALUES(?,?)',(rid,canonical(payload)))
            return rid, projection
        return self._transaction(op)

    def _bound(self, rid):
        row = self.db.execute('SELECT payload FROM chain_reports WHERE id=?',(rid,)).fetchone()
        if not row: raise PermissionError('unknown report')
        v=json.loads(row[0]); g,c,p=self.state()
        if (digest(v)!=rid or (v['generation'],v['cutoff'],v['source_digest'])!=(g,c,digest(p)) or
                arc_states(self.assess(p,c))['review-test']!='ready'):
            raise PermissionError('stale or invalid report')
        return v

    def approve_chain(self, rid, steward):
        def op():
            if steward!='release-steward': raise PermissionError('wrong release authority')
            self._bound(rid)
            self.db.execute('INSERT OR IGNORE INTO chain_approvals VALUES(?,?)',(rid,steward))
        self._transaction(op)

    def reserve_chain(self, request, rid):
        def op():
            if not request: raise ValueError('missing request identity')
            existing=self.db.execute('SELECT report_id FROM chain_reservations WHERE request=?',(request,)).fetchone()
            if existing:
                if existing!=(rid,): raise ValueError('request collision')
                return {'state':'historical_receipt_only','report_id':rid}
            v=self._bound(rid)
            if not self.db.execute('SELECT 1 FROM chain_approvals WHERE id=?',(rid,)).fetchone():
                raise PermissionError('missing release approval')
            self.db.execute('INSERT INTO chain_reservations VALUES(?,?)',(request,rid))
            return {'state':'reserved_not_delivered','report_id':rid,
                    'projection_digest':digest(v['projection'])}
        return self._transaction(op)


def fixture():
    c,_,b,_=inventory_fixture()
    artifact=b'fictional candidate bytes v1'
    ah=sha256(artifact).hexdigest()
    b['review-test','candidate_digest']=ah
    o=[Observation(x['arc'],x['field'],x['source'],'demo',2090,2080,b[x['arc'],x['field']],True,True,True,True) for x in c]
    _,_,trace=trace_fixture()
    from material_change_gateway_lab import subject
    trace.update(scope='demo',permitted_scope='demo',head=ah)
    trace['review']=replace(trace['review'],subject=subject('demo',trace['base'],ah,trace['changes']))
    return c,o,b,artifact,trace


def demo():
    c,o,b,artifact,trace=fixture(); chain=Chain(':memory:',c,o,b)
    try:
        initial=arc_states(chain.assess(chain.state()[2],2100))
        rid,projection=chain.freeze_chain(artifact,trace)
        chain.approve_chain(rid,'release-steward')
        receipt=chain.reserve_chain('request-1',rid)
        chain.advance_cutoff(2300)
        denied=False
        try: chain.reserve_chain('request-2',rid)
        except PermissionError: denied=True
        return {'synthetic':True,'initial':initial,'projection':projection,'reservation':receipt,
                'new_reservation_after_cutoff_denied':denied,'retry':chain.reserve_chain('request-1',rid),
                'external_delivery':False,'model_calls':0}
    finally: chain.close()

if __name__=='__main__': print(json.dumps(demo(),indent=2))
