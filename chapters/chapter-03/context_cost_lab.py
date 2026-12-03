"""Synthetic accounting and strict line-envelope parsing. No external calls."""
from dataclasses import dataclass
from decimal import Decimal
import json, re

@dataclass(frozen=True)
class Turn:
    fresh: int
    cached: int
    output: int


def cost(turns, rates=(Decimal('3'), Decimal('0.30'), Decimal('15'))):
    if len(rates) != 3 or any(not isinstance(r, Decimal) or not r.is_finite() or r < 0 for r in rates):
        raise ValueError('three finite non-negative Decimal rates required')
    total = Decimal(0)
    for t in turns:
        values = (t.fresh, t.cached, t.output)
        if any(type(v) is not int or v < 0 for v in values):
            raise ValueError('token classes must be disjoint nonnegative integers')
        total += sum(v*r for v,r in zip(values,rates))/Decimal(1000000)
    return total


def accepted_unit_cost(total, accepted):
    if type(accepted) is not int or accepted < 0 or not total.is_finite() or total < 0:
        raise ValueError('invalid total or count')
    return None if not accepted else total/accepted


def parse_envelope(text):
    """Deliberately narrow free-text protocol; never search prose for approval words."""
    if not isinstance(text,str):
        raise ValueError('text required')
    match = re.fullmatch(r'STATUS: (pass|fail|unknown)\nSOURCE: (?:([A-Z][A-Z0-9-]*@[1-9][0-9]*)|NONE)',text)
    if not match:
        raise ValueError('unparseable or ambiguous envelope')
    status,source = match.groups()
    if (status == 'unknown') != (source is None):
        raise ValueError('unsupported status/source combination')
    return status,source


def verify(text, expected):
    try:
        status,source = parse_envelope(text)
    except ValueError:
        return 'parse_failure'
    return 'supported' if (status,source)==expected else 'semantic_mismatch'


def split_guard(rows):
    """One incident/change family cannot appear in multiple partitions."""
    groups={}
    for family,partition in rows:
        if not family or partition not in {'train','validation','test'}:
            raise ValueError('invalid group or partition')
        if family in groups and groups[family]!=partition:
            raise ValueError('group leakage')
        groups[family]=partition
    return groups


def demo():
    turns=[Turn(12000,0,500),Turn(2000,12000,600),Turn(1000,14000,400)]
    compact=[Turn(12000,0,500),Turn(2000,12000,600),Turn(3500,0,500)]
    cases=[('STATUS: pass\nSOURCE: RUN-7@3',('pass','RUN-7@3')),
           ('STATUS: pass\nSOURCE: RUN-7@2',('pass','RUN-7@3')),
           ('The old run says pass, but the new run failed.',('fail','RUN-7@3')),
           ('STATUS: unknown\nSOURCE: NONE',('unknown',None)),
           ('STATUS: pass\nSOURCE: NONE',('unknown',None)),
           ('STATUS: fail\nSOURCE: RUN-7@3\nSTATUS: pass',('fail','RUN-7@3'))]
    return {'synthetic':True,'model_calls':0,'rates_usd_per_million':['3','0.30','15'],
            'original_cost_usd':str(cost(turns)),'compacted_cost_usd':str(cost(compact)),
            'original_input_tokens':sum(t.fresh+t.cached for t in turns),
            'compacted_input_tokens':sum(t.fresh+t.cached for t in compact),
            'parser_outcomes':[verify(text,expected) for text,expected in cases],
            'no_accepted_outcomes_cost':accepted_unit_cost(cost(turns),0)}

if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
