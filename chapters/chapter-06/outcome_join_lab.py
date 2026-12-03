"""Fictional 14-team delivery evidence join; no model calls or personal data."""
from collections import Counter
from copy import deepcopy
import json

def index(rows, key):
    out = {}
    for row in rows:
        k = row[key]
        if not k or k in out:
            raise ValueError(f'empty or duplicate {key}: {k}')
        out[k] = row
    return out

def fixture():
    data = {k: [] for k in ('services','changes','reviews','builds','deployments','incidents','suggestions')}
    for i in range(1,15):
        s, c, d = f's{i:02}', f'c{i:02}', f'd{i:02}'
        data['services'].append(dict(service=s,team=f't{i:02}'))
        data['changes'].append(dict(change=c,service=s,merged=10,branch='trunk' if i<=7 else 'release'))
        if i!=13:
            data['reviews'].append(dict(review=f'r{i:02}',change=c,at=9))
        data['builds'].append(dict(build=f'b{i:02}',change=c,service=s,at=11,passed=True))
        data['deployments'].append(dict(deploy=d,change=c,service='s01' if i==14 else s,at=12,observed=12))
        if i in (1,2):
            data['incidents'].append(dict(incident=f'i{i:02}',deploy=d,service=s,at=13,observed=14))
        data['suggestions'].append(dict(suggestion=f'a{i:02}',accepted=1 if i<14 else 8,removed=4 if i in (1,2) else None,checked=8 if i!=13 else 2))
    return data

def audit(data, cutoff=15, incident_window=2):
    if incident_window<0 or cutoff<0: raise ValueError('invalid window')
    ids={'services':'service','changes':'change','reviews':'review','builds':'build','deployments':'deploy','incidents':'incident','suggestions':'suggestion'}
    ix={k:index(data[k],v) for k,v in ids.items()}
    issues=[]; valid={}; seen_changes=set(); reviewed=set(); failed=set()
    for r in ix['reviews'].values():
        c=ix['changes'].get(r['change'])
        if c and r['at']<=min(c['merged'],cutoff): reviewed.add(r['change'])
        else: issues.append([r['review'],'invalid_review'])
    for d in ix['deployments'].values():
        if d['observed']<d['at']: raise ValueError('observation before event')
        if d['observed']>cutoff: continue
        c=ix['changes'].get(d['change'])
        if not c or c['service']!=d['service'] or d['service'] not in ix['services'] or d['at']<c['merged']:
            issues.append([d['deploy'],'invalid_change_service_or_time']); continue
        builds=[b for b in ix['builds'].values() if b['change']==c['change'] and b['service']==c['service'] and b['passed'] and c['merged']<=b['at']<=d['at']]
        if not builds: issues.append([d['deploy'],'missing_valid_build']); continue
        valid[d['deploy']]=d; seen_changes.add(c['change'])
    for i in ix['incidents'].values():
        if i['observed']<i['at']: raise ValueError('observation before event')
        if i['observed']>cutoff: continue
        d=valid.get(i['deploy'])
        if not d or d['service']!=i['service'] or not d['at']<=i['at']<=d['at']+incident_window:
            issues.append([i['incident'],'unmatched_incident']); continue
        failed.add(d['deploy'])
    mature={k for k,d in valid.items() if d['at']+incident_window<=cutoff}
    retention={}
    for h in (1,7):
        counts=Counter()
        for a in ix['suggestions'].values():
            start, removed, checked=a['accepted'],a['removed'],a['checked']
            if start<0 or (removed is not None and removed<start): raise ValueError('invalid retention time')
            if start>cutoff: continue
            end=start+h
            if end>cutoff: status='immature'
            elif removed is not None and removed<=min(end,cutoff): status='removed'
            elif checked>=end and checked<=cutoff: status='retained'
            else: status='unknown'
            counts[status]+=1
        retention[str(h)]={k:counts[k] for k in ('retained','removed','unknown','immature')}
    return dict(synthetic=True,cutoff=cutoff,eligible_changes=len(ix['changes']),linked_changes=len(seen_changes),valid_deployments=len(valid),mature_linked_deployments=len(mature),linked_incident_deployments=len(failed & mature),missing_review_changes=sorted(set(ix['changes'])-reviewed),issues=issues,retention=retention,release_authority=False)

if __name__=='__main__': print(json.dumps(audit(fixture(),cutoff=14),indent=2))
