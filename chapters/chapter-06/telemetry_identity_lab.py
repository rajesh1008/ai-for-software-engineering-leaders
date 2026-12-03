"""Synthetic, metadata-only inline suggestion lifecycle; no employee records."""
from dataclasses import dataclass, asdict
from collections import defaultdict
import json

@dataclass(frozen=True)
class Event:
    source: str
    event_id: str
    suggestion: str
    kind: str
    minute: int
    observed: int
    change: str | None = None
    schema: int = 1

KINDS = {'shown','accepted','retained','reverted'}

def audit(events, changes, cutoff, horizon=10):
    if type(cutoff) is not int or type(horizon) is not int or horizon <= 0:
        raise ValueError('invalid cutoff/horizon')
    seen = {}; groups = defaultdict(list)
    for e in events:
        if e.schema != 1 or e.kind not in KINDS or not all((e.source,e.event_id,e.suggestion)):
            raise ValueError('schema or identity')
        if type(e.minute) is not int or type(e.observed) is not int or e.minute > e.observed:
            raise ValueError('invalid clocks')
        if e.observed > cutoff:
            continue
        key = (e.source,e.event_id)
        if key in seen:
            if seen[key] != e: raise ValueError('conflicting event identity')
            continue
        seen[key] = e
        groups[e.source,e.suggestion].append(e)
    result = dict(shown=0,accepted=0,mature_accepted=0,retained=0,reverted=0,unknown=0,immature=0,joined=0,unjoined=0)
    for group in groups.values():
        bykind = {e.kind:e for e in group}
        if len(bykind) != len(group) or 'shown' not in bykind:
            raise ValueError('invalid lifecycle')
        shown = bykind['shown']; accepted = bykind.get('accepted')
        result['shown'] += 1
        if accepted is None:
            if len(group) != 1: raise ValueError('outcome without acceptance')
            continue
        if accepted.minute < shown.minute: raise ValueError('accept before shown')
        result['accepted'] += 1
        end = accepted.minute+horizon
        terminal = [e for e in group if e.kind in ('retained','reverted')]
        if len(terminal)>1: raise ValueError('conflicting outcomes')
        if terminal:
            t=terminal[0]
            if t.minute != end or t.change != accepted.change: raise ValueError('wrong outcome window or change')
        if end > cutoff:
            result['immature'] += 1
            continue
        result['mature_accepted'] += 1
        result[terminal[0].kind if terminal else 'unknown'] += 1
        result['joined' if accepted.change is not None and (accepted.source, accepted.change) in changes else 'unjoined'] += 1
    result['acceptance_rate'] = result['accepted']/result['shown'] if result['shown'] else None
    n=result['mature_accepted']
    result['retention_bounds'] = [result['retained']/n,(result['retained']+result['unknown'])/n] if n else None
    return result

def fixture():
    rows=[]
    for i in range(1,9):
        rows.append(Event('ide',f's{i}',str(i),'shown',1,2))
        if i<=6:
            minute=25 if i==6 else 3
            change=f'c{i}' if i!=5 else None
            rows.append(Event('ide',f'a{i}',str(i),'accepted',minute,minute+1,change))
            if i<=4:
                rows.append(Event('ide',f'o{i}',str(i),'retained' if i<=2 else 'reverted',13,14,change))
    return rows,{('ide',f'c{i}') for i in range(1,4)}

if __name__=='__main__':
    rows,changes=fixture()
    print(json.dumps(audit(rows,changes,30),indent=2))
