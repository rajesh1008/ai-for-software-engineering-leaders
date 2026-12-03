"""Synthetic local ingestion slice: immutable revisions, atomic offsets, as-of replay.
No external provider, authentication or production completeness claims.
"""
import sqlite3, json, hashlib
from contextlib import closing
from datetime import datetime, timezone

KINDS = {'pull_request','pipeline','deployment','incident'}

def stamp(value):
    d = datetime.fromisoformat(value.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('timezone required')
    return d.astimezone(timezone.utc).isoformat(timespec='microseconds')

def canonical(raw):
    required={'tenant','source','id','revision','kind','event_time','entity','schema','status'}
    if set(raw)!=required: raise ValueError('unexpected/missing field')
    for k in required-{'revision','schema','event_time','kind'}:
        if not isinstance(raw[k],str) or not raw[k].strip(): raise ValueError(k)
    if type(raw['revision']) is not int or raw['revision']<1: raise ValueError('revision')
    if type(raw['schema']) is not int or raw['schema'] not in (1,2): raise ValueError('schema')
    if raw['kind'] not in KINDS: raise ValueError('kind')
    allowed={'pull_request':{'opened','merged','closed'},'pipeline':{'passed','failed'},'deployment':{'succeeded','failed'},'incident':{'open','resolved'}}
    if raw['status'] not in allowed[raw['kind']]: raise ValueError('status')
    return dict(raw,event_time=stamp(raw['event_time']))

DDL='''CREATE TABLE IF NOT EXISTS event (tenant TEXT,source TEXT,id TEXT,revision INTEGER,kind TEXT,event_time TEXT,entity TEXT,known_at TEXT,payload TEXT,digest TEXT,PRIMARY KEY(tenant,source,id,revision));
CREATE TABLE IF NOT EXISTS cursor (tenant TEXT,source TEXT,offset INTEGER,PRIMARY KEY(tenant,source));
CREATE TABLE IF NOT EXISTS alias (tenant TEXT,source TEXT,entity TEXT,service TEXT,valid_from TEXT,valid_to TEXT,known_at TEXT,PRIMARY KEY(tenant,source,entity,valid_from,known_at));'''

class Store:
    def __init__(self,path):
        self.path=path
        with closing(sqlite3.connect(path)) as c: c.executescript(DDL)
    def ingest(self,tenant,source,offset,raws,known_at):
        if type(offset) is not int or offset<1: raise ValueError('offset')
        known=stamp(known_at); accepted=duplicates=0
        with closing(sqlite3.connect(self.path)) as c, c:
            c.execute('BEGIN IMMEDIATE')
            old=c.execute('SELECT offset FROM cursor WHERE tenant=? AND source=?',(tenant,source)).fetchone()
            last=old[0] if old else 0
            if offset!=last+1: raise ValueError('non-consecutive batch; reconcile cursor')
            for raw in raws:
                e=canonical(raw)
                if (e['tenant'],e['source'])!=(tenant,source): raise ValueError('scope mismatch')
                payload=json.dumps(e,sort_keys=True,separators=(',',':'),ensure_ascii=False)
                digest=hashlib.sha256(payload.encode()).hexdigest()
                key=(tenant,source,e['id'],e['revision'])
                prior=c.execute('SELECT digest FROM event WHERE tenant=? AND source=? AND id=? AND revision=?',key).fetchone()
                if prior:
                    if prior[0]!=digest: raise ValueError('conflicting immutable revision')
                    duplicates+=1; continue
                c.execute('INSERT INTO event VALUES (?,?,?,?,?,?,?,?,?,?)',(*key,e['kind'],e['event_time'],e['entity'],known,payload,digest)); accepted+=1
            c.execute('INSERT INTO cursor VALUES (?,?,?) ON CONFLICT(tenant,source) DO UPDATE SET offset=excluded.offset',(tenant,source,offset))
        return {'accepted':accepted,'duplicates':duplicates,'offset':offset}
    def alias(self,tenant,source,entity,service,valid_from,valid_to,known_at):
        start,end,known=map(stamp,(valid_from,valid_to,known_at))
        if start>=end: raise ValueError('invalid interval')
        with closing(sqlite3.connect(self.path)) as c,c:
            c.execute('INSERT INTO alias VALUES (?,?,?,?,?,?,?)',(tenant,source,entity,service,start,end,known))
    def snapshot(self,tenant,start,end,as_of):
        start,end,as_of=map(stamp,(start,end,as_of))
        if start>=end: raise ValueError('invalid window')
        with closing(sqlite3.connect(self.path)) as c,c:
            c.execute('BEGIN')
            rows=c.execute('''WITH known AS (SELECT *, ROW_NUMBER() OVER(PARTITION BY tenant,source,id ORDER BY revision DESC) rn FROM event WHERE tenant=? AND known_at<=?) SELECT source,id,revision,kind,event_time,entity,payload FROM known WHERE rn=1 AND event_time>=? AND event_time<? ORDER BY source,id''',(tenant,as_of,start,end)).fetchall()
            output=[]
            for source,id,rev,kind,t,entity,payload in rows:
                aliases=c.execute('''WITH known AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY valid_from ORDER BY known_at DESC) rn FROM alias WHERE tenant=? AND source=? AND entity=? AND known_at<=?) SELECT service FROM known WHERE rn=1 AND valid_from<=? AND valid_to>?''',(tenant,source,entity,as_of,t,t)).fetchall()
                state='resolved' if len(aliases)==1 else 'unmapped' if not aliases else 'ambiguous'
                output.append({'source':source,'id':id,'revision':rev,'kind':kind,'status':json.loads(payload)['status'],'service':aliases[0][0] if state=='resolved' else None,'link_state':state})
            return output

def event(id='d1',revision=1,status='succeeded',tenant='harrowgate',source='release',event_time='2026-11-02T09:00:00Z',kind='deployment',entity='repo1',schema=1):
    return dict(tenant=tenant,source=source,id=id,revision=revision,kind=kind,event_time=event_time,entity=entity,schema=schema,status=status)

def demo():
    from tempfile import TemporaryDirectory
    from pathlib import Path
    with TemporaryDirectory() as d:
        s=Store(Path(d)/'events.db'); a='2026-11-03T00:00:00Z'; b='2026-11-08T00:00:00Z'; start='2026-11-01T00:00:00Z'; end='2026-12-01T00:00:00Z'
        s.alias('harrowgate','release','repo1','payments',start,end,a)
        first=s.ingest('harrowgate','release',1,[event()],a)
        before=s.snapshot('harrowgate',start,end,a)
        second=s.ingest('harrowgate','release',2,[event(),event(revision=2,status='failed'),event(id='d2',entity='unknown')],b)
        return dict(first=first,second=second,before=before,replayed=s.snapshot('harrowgate',start,end,a),revised=s.snapshot('harrowgate',start,end,b))

if __name__=='__main__': print(json.dumps(demo(),indent=2))
