"""Synthetic, end-of-year incremental cash flows; no model or field data."""
from fractions import Fraction as F
import json


def present_value(flows, rate):
    """Require a complete sequence including year zero; None is unresolved."""
    if not flows or isinstance(rate, bool) or not isinstance(rate, (int, F)) or rate < 0:
        raise ValueError('non-empty sequence and non-negative exact rate required')
    for v in flows:
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, F))):
            raise ValueError('cash flows must be exact signed amounts or None')
    return None if None in flows else sum((F(v)/(1+rate)**t for t,v in enumerate(flows)), F(0))


def compare(retain, change, rate, *, gate):
    if len(retain) != len(change) or gate not in ('passed','failed','unknown'):
        raise ValueError('common horizon and explicit gate required')
    a,b=present_value(retain,rate),present_value(change,rate)
    delta=None if a is None or b is None else b-a
    preference='unresolved' if delta is None else 'change' if delta>0 else 'retain' if delta<0 else 'tie'
    return {'delta':delta,'preference':preference,'eligible_for_owner_decision':gate=='passed' and delta is not None and delta>0}


def expansion(tasks, review_slots, release_slots):
    if any(isinstance(x,bool) or not isinstance(x,int) or x<0 for x in (tasks,review_slots,release_slots)):
        raise ValueError('nonnegative integer comparable slots required')
    return min(tasks,review_slots,release_slots)


def demo():
    a=[0,-24000,-24000,-24000]
    b=[-30000,-14000,-8000,-10000]
    rows={str(r):compare(a,b,r,gate='unknown') for r in (F(0),F(1,10),F(1,5))}
    return {'synthetic':True,'retain':a,'change':b,'comparisons':rows,
            'delayed':compare(a,[-30000,-24000,-14000,-10000],F(1,10),gate='unknown'),
            'unknown_exit':compare(a,[-30000,-14000,-8000,None],F(1,10),gate='unknown'),
            'baseline_slots':expansion(100,80,75),'expanded_slots':expansion(140,80,75)}

if __name__=='__main__':
    print(json.dumps(demo(),default=str,indent=2))
