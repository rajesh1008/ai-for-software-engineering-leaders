"""Fictional report release lab. Local SQLite only; no real identities or model calls."""
from dataclasses import dataclass, asdict, replace
import hashlib, json, sqlite3
from release_portfolio_lab import audit


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()


@dataclass(frozen=True)
class Evidence:
    field: str
    source: str
    revision: str
    observed: int
    verdict: str
    receipt: str


def reconcile(expected, records, *, revision, cutoff):
    """One required independent source per field/source; no last-writer wins."""
    if not expected or any(not v or len(v)!=len(set(v)) for v in expected.values()):
        raise ValueError('invalid contract')
    seen, identities = {}, set()
    for e in records:
        key=(e.field,e.source)
        if e.field not in expected or e.source not in expected[e.field]:
            raise ValueError('unexpected source')
        if not e.receipt or e.receipt in identities or key in seen:
            raise ValueError('ambiguous evidence')
        if e.verdict not in {'pass','fail','unknown'} or type(e.observed) is not int or e.observed<0:
            raise ValueError('invalid evidence')
        identities.add(e.receipt); seen[key]=e
    result=[]
    for field,sources in sorted(expected.items()):
        decisions=[]
        for source in sorted(sources):
            e=seen.get((field,source))
            state='missing' if e is None else 'late' if e.observed>cutoff else 'wrong_revision' if e.revision!=revision else e.verdict
            decisions.append({'source':source,'state':state,'receipt':e.receipt if e and e.observed<=cutoff else None})
        states={d['state'] for d in decisions}
        status='red' if states & {'fail','wrong_revision'} else 'ready' if states=={'pass'} else 'unknown'
        result.append({'field':field,'status':status,'sources':decisions})
    return result


def freeze(expected,records,*,revision,cutoff,scope,policy):
    rows=reconcile(expected,records,revision=revision,cutoff=cutoff)
    return {'schema':'report-v1','scope':scope,'revision':revision,'cutoff':cutoff,'policy':policy,'contract':digest(expected),'rows':rows}


def init(db):
    db.executescript('''CREATE TABLE IF NOT EXISTS releases(seq INTEGER PRIMARY KEY, request TEXT UNIQUE NOT NULL, intent TEXT NOT NULL, portfolio TEXT NOT NULL, cohort TEXT NOT NULL, universe TEXT NOT NULL, receipt TEXT NOT NULL);''')


def release(db, report, *, policy, approval, audience, cohort, universe, snapshot, measure, request, history_complete, dependencies):
    """Approval supplied by trusted caller in lab; not authenticated here.
    The caller must define shared audience/measure scope and complete history.
    SQLite serialises decisions in one local database, not distributed delivery.
    """
    if not all(isinstance(x,str) and x for x in (audience,snapshot,measure,request,policy)):
        raise ValueError('invalid context')
    subject=digest(report)
    if report['policy']!=policy or report['scope']!=snapshot:
        raise PermissionError('report context mismatch')
    if not dependencies or any(not x for x in dependencies.values()):
        raise ValueError('invalid claim catalogue')
    fields={r['field']:r['status'] for r in report['rows']}
    if len(fields)!=len(report['rows']): raise ValueError('duplicate report field')
    projection=[{'claim_id':k,'state':'eligible_for_review' if all(fields.get(f)=='ready' for f in v) else 'withheld'} for k,v in sorted(dependencies.items())]
    # Bind membership, catalogue and immutable report; do not expose raw reasons.
    portfolio=digest([audience,snapshot,measure])
    intent={'subject':subject,'policy':policy,'portfolio':portfolio,'cohort':sorted(cohort),'universe':sorted(universe),'catalogue':digest(dependencies),'request':request}
    fingerprint=digest(intent)
    if approval != {'intent':fingerprint,'authority':'release-reviewer','decision':'approve'}:
        raise PermissionError('approval not bound')
    if history_complete is not True: raise PermissionError('history unverified')
    db.execute('BEGIN IMMEDIATE')
    try:
        prior=db.execute('SELECT intent,receipt FROM releases WHERE request=?',(request,)).fetchone()
        if prior:
            if prior[0]!=fingerprint: raise ValueError('request collision')
            db.commit(); return json.loads(prior[1])
        rows=db.execute('SELECT cohort,universe FROM releases WHERE portfolio=? ORDER BY seq',(portfolio,)).fetchall()
        if any(r[1]!=canonical(sorted(universe)) for r in rows): raise PermissionError('universe changed')
        assessment=audit(universe,[json.loads(r[0]) for r in rows],cohort,history_complete=True)
        if assessment['status']!='eligible_for_review': raise PermissionError('portfolio withheld')
        receipt={'request':request,'report_digest':subject,'policy':policy,'claims':projection,'status':'recorded_for_delivery'}
        db.execute('INSERT INTO releases(request,intent,portfolio,cohort,universe,receipt) VALUES(?,?,?,?,?,?)',(request,fingerprint,portfolio,canonical(sorted(cohort)),canonical(sorted(universe)),canonical(receipt)))
        db.commit(); return receipt
    except BaseException:
        db.rollback(); raise


def fixture():
    expected={'change':['repo','warehouse'],'review':['review-api','warehouse'],'reliability':['deploy','incident']}
    records=[Evidence(f,s,'r1',10,'pass',f+'-'+s) for f,ss in expected.items() for s in ss]
    records=[replace(e,verdict='fail') if e.source=='review-api' else replace(e,observed=22) if e.source=='incident' else e for e in records]
    report=freeze(expected,records,revision='r1',cutoff=20,scope='s1',policy='p1')
    return expected,records,report


def request_args(report,cohort,request,**overrides):
    args=dict(policy='p1',audience='client-demo',cohort=tuple(cohort),universe=tuple('abcdefghijk'),snapshot='s1',measure='hours',request=request,history_complete=True,dependencies={'delivery':['change'],'review':['change','review'],'reliability':['change','reliability']})
    args.update(overrides)
    intent={'subject':digest(report),'policy':args['policy'],'portfolio':digest([args['audience'],args['snapshot'],args['measure']]),'cohort':sorted(args['cohort']),'universe':sorted(args['universe']),'catalogue':digest(args['dependencies']),'request':args['request']}
    args['approval']={'intent':digest(intent),'authority':'release-reviewer','decision':'approve'}
    return args


def demo():
    _,_,report=fixture(); db=sqlite3.connect(':memory:'); init(db)
    a=release(db,report,**request_args(report,'abcde','A'))
    b=release(db,report,**request_args(report,'fghij','B'))
    try: release(db,report,**request_args(report,'abcdefghijk','C'))
    except PermissionError: third='withheld'
    else: third='unexpected'
    return {'synthetic':True,'model_calls':0,'internal_report':report,'first':a,'second':b,'third':third,'recorded_receipts':db.execute('SELECT count(*) FROM releases').fetchone()[0]}

if __name__=='__main__': print(json.dumps(demo(),indent=2))
