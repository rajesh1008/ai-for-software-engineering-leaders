"""Synthetic, trusted local Git repositories. No candidate code execution or sandbox claim."""
import hashlib, json, re, subprocess, tempfile
from pathlib import Path, PurePosixPath

class Denied(ValueError): pass

def git(repo, *args):
    try:
        return subprocess.run(['git','-C',str(repo),*args], check=True, capture_output=True, timeout=5).stdout
    except (subprocess.SubprocessError, OSError) as e:
        raise Denied('git operation failed') from e

def digest(data): return hashlib.sha256(data).hexdigest()
def canonical(obj): return json.dumps(obj,sort_keys=True,separators=(',',':')).encode()

def materialise(repos, pins, requests, allowed, byte_budget):
    """Return complete manifest and bytes or fail without returning a partial projection."""
    if type(byte_budget) is not int or byte_budget < 0: raise Denied('invalid budget')
    if set(repos)!=set(pins): raise Denied('repository set mismatch')
    result={}; records=[]; total=0
    for name, path in requests:
        key=(name,path)
        if key not in allowed or name not in repos or key in result: raise Denied('scope or duplicate')
        if not re.fullmatch(r'[A-Za-z0-9_./-]+',path) or any(x in ('','.','..') for x in path.split('/')): raise Denied('path')
        pin=pins[name]
        if not re.fullmatch('[0-9a-f]{40}',pin) or git(repos[name],'cat-file','-t',pin).strip()!=b'commit': raise Denied('commit pin')
        entry=git(repos[name],'ls-tree','-z',pin,'--',path)
        fields=entry.rstrip(b'\0').split(b'\t')
        if len(fields)!=2 or fields[1]!=path.encode(): raise Denied('missing path')
        mode,kind,oid=fields[0].split()
        if mode!=b'100644' or kind!=b'blob': raise Denied('not ordinary data')
        size=int(git(repos[name],'cat-file','-s',oid.decode()))
        if size>byte_budget-total: raise Denied('context byte budget')
        data=git(repos[name],'cat-file','blob',oid.decode())
        if len(data)!=size: raise Denied('size mismatch')
        result[key]=data; total+=size
        records.append({'repo':name,'commit':pin,'path':path,'sha256':digest(data),'bytes':size})
    manifest={'pins':pins.copy(),'records':records,'total_bytes':total}
    return manifest,result

def affected(graph, pins, changed):
    if graph['pins']!=pins: raise Denied('stale graph')
    edges=graph['edges']
    if any(not isinstance(v,list) or any(x not in edges for x in v) for v in edges.values()): raise Denied('unknown endpoint')
    todo=list(changed); seen=set()
    while todo:
        n=todo.pop()
        if n not in edges: raise Denied('unmapped change')
        if n not in seen: seen.add(n); todo.extend(edges[n])
    return sorted(seen)

def admit_action(action, allowed, consumed, limit, cost):
    """Planning gate only, no OS enforcement and no concurrency."""
    if action not in allowed: raise Denied('action not permitted')
    if any(type(v) is not int or v<0 for v in (consumed,limit,cost)) or consumed+cost>limit: raise Denied('task budget')
    return consumed+cost

def policy_result(data, day):
    """Trusted reference interpreter for deliberately tiny declarative fixture."""
    config=json.loads(data)
    if set(config)!={'days','inclusive','wire'} or type(config['days']) is not int or type(config['inclusive']) is not bool or type(config['wire']) is not str: raise Denied('invalid policy')
    return {'eligible':day<=config['days'] if config['inclusive'] else day<config['days'], 'wire':config['wire']}

def functional_accept(data):
    """Independent literal expectations, including consumer compatibility."""
    expected={29:True,30:True,31:False,60:False}
    consumer=json.loads(data[('checkout','consumer.json')])
    if consumer!={'wire':'v2'}: return False
    return all(policy_result(data[('returns','policy.json')],d)=={'eligible':v,'wire':'v2'} for d,v in expected.items())

def commit(repo, filename, content):
    (repo/filename).write_bytes(content); git(repo,'add','--',filename); git(repo,'commit','-qm','synthetic fixture'); return git(repo,'rev-parse','HEAD').decode().strip()

def fixture(root):
    repos={n:root/n for n in ('returns','checkout')}
    for repo in repos.values():
        repo.mkdir(); git(repo,'init','-q'); git(repo,'config','user.name','Synthetic'); git(repo,'config','user.email','fixture@example.invalid')
    old={'returns':commit(repos['returns'],'policy.json',canonical({'days':60,'inclusive':True,'wire':'v1'})), 'checkout':commit(repos['checkout'],'consumer.json',canonical({'wire':'v1'}))}
    new={'returns':commit(repos['returns'],'policy.json',canonical({'days':30,'inclusive':True,'wire':'v2'})), 'checkout':commit(repos['checkout'],'consumer.json',canonical({'wire':'v2'}))}
    return repos,old,new

REQUESTS=[('returns','policy.json'),('checkout','consumer.json')]

def demo():
    with tempfile.TemporaryDirectory() as tmp:
        repos,old,new=fixture(Path(tmp)); out={}
        for label,pins in [('old',old),('partial',dict(old,returns=new['returns'])),('coordinated',new)]:
            manifest,data=materialise(repos,pins,REQUESTS,set(REQUESTS),500)
            out[label]={'eligible':functional_accept(data),'bytes':manifest['total_bytes'],'manifest_digest':digest(canonical(manifest))}
        graph={'pins':new,'edges':{'returns:policy':['checkout:consumer'],'checkout:consumer':[]}}
        out['affected']=affected(graph,new,['returns:policy'])
        out['budget_used']=admit_action('local-test',{'local-test'},2,5,3)
        return out
if __name__=='__main__': print(json.dumps(demo(),indent=2))
