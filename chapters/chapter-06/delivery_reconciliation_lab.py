"""Synthetic coverage and delivery reconciliation, not a production sender."""
from dataclasses import dataclass
from hashlib import sha256
import json
from assurance_projection_lab import load_contracts, fixture, evaluate

# Separate narrow claims from full-arc readiness; all six fields are mandatory per arc.
ARCS = ('intelligence', 'review-test', 'migration', 'assistant')

def catalogue(contracts):
    keys = [(c['arc'], c['field']) for c in contracts]
    if len(keys) != len(set(keys)) or set(a for a, _ in keys) != set(ARCS):
        raise ValueError('invalid inventory')
    result = {a + ':full_readiness': frozenset(k for k in keys if k[0] == a) for a in ARCS}
    if any(len(v) != 6 for v in result.values()):
        raise ValueError('incomplete fixture inventory')
    result['intelligence:change_inventory'] = frozenset({('intelligence','change_id')})
    result['intelligence:failure_measurement'] = frozenset({('intelligence','deployment_id'),('intelligence','incident_verdict')})
    if not set.union(*(set(v) for v in result.values())) == set(keys):
        raise ValueError('unmapped field')
    return result

def dispositions(contracts, rows):
    deps = catalogue(contracts)
    valid = {(c['arc'], c['field']) for c in contracts}
    actual = {}
    for row in rows:
        k = (row['arc'], row['field'])
        if k not in valid or k in actual or row['status'] not in {'ready','red','unknown'}:
            raise ValueError('invalid observation')
        actual[k] = row['status']
    results = {}
    for claim, req in deps.items():
        states = {actual.get(k,'unknown') for k in req}
        results[claim] = 'withheld' if 'red' in states else 'unknown' if 'unknown' in states else 'eligible_for_review'
    return results

@dataclass(frozen=True)
class Reservation:
    request: str
    recipient: str
    payload_digest: str
    idempotency_supported: bool

@dataclass(frozen=True)
class Receipt:
    request: str
    recipient: str
    payload_digest: str
    provider_id: str
    state: str

class Delivery:
    """In-memory transition oracle; trusted transport facts assumed, no network."""
    def __init__(self, reservation):
        if not all((reservation.request,reservation.recipient,reservation.payload_digest)):
            raise ValueError('unbound reservation')
        self.reservation = reservation
        self.state = 'reserved'
        self.attempts = 0
        self.provider_id = None

    def begin(self):
        if self.state not in {'reserved','confirmed_not_applied'} and not (self.state=='ambiguous' and self.reservation.idempotency_supported):
            raise RuntimeError('retry not justified')
        self.attempts += 1
        self.state = 'in_flight'
        return self.reservation.request

    def lost_response(self):
        if self.state != 'in_flight':
            raise RuntimeError('no in-flight attempt')
        self.state = 'ambiguous'

    def reconcile(self, receipt):
        r = self.reservation
        if (receipt.request,receipt.recipient,receipt.payload_digest) != (r.request,r.recipient,r.payload_digest) or not receipt.provider_id:
            raise ValueError('receipt does not bind intent')
        if receipt.state not in {'accepted','confirmed_not_applied'}:
            raise ValueError('unrecognised disposition')
        if self.state == 'provider_accepted':
            if receipt.state == 'accepted' and receipt.provider_id == self.provider_id:
                return self.state
            raise RuntimeError('contradicts committed acceptance')
        if self.state not in {'in_flight','ambiguous'}:
            raise RuntimeError('no unresolved attempt')
        self.provider_id = receipt.provider_id
        self.state = 'provider_accepted' if receipt.state=='accepted' else 'confirmed_not_applied'
        return self.state

def demo():
    c,o,b,_ = fixture()
    rows = evaluate(c,o,cutoff=2100,scope='demo',bindings=b)
    r = Reservation('synthetic-1','fictional-recipient',sha256(b'demo').hexdigest(),False)
    d = Delivery(r); d.begin(); d.lost_response(); before=d.state
    try: d.begin()
    except RuntimeError: blocked=True
    else: blocked=False
    d.reconcile(Receipt(r.request,r.recipient,r.payload_digest,'synthetic-provider-1','accepted'))
    return {'synthetic':True,'mapped_fields':sum(len(v) for k,v in catalogue(c).items() if k.endswith(':full_readiness')),'claim_states':dispositions(c,rows),'lost_response':before,'blind_retry_blocked':blocked,'final_state':d.state,'attempts':d.attempts,'recipient_read_proven':False}

if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
