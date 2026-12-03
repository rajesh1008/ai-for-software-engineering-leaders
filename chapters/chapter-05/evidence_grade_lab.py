"""Synthetic claim inventory; no real consultancy or model outputs."""
from dataclasses import dataclass, asdict
from fractions import Fraction
from collections import Counter, defaultdict
import json

@dataclass(frozen=True)
class Claim:
    id: str
    source: str
    grade: str
    construct: str
    population: str
    period: str
    comparator: str
    numerator: int | None = None
    denominator: int | None = None

FIXTURE = (
    Claim('C01','survey-A','D','reported time reduction','users','Q1','none',30,60),
    Claim('C02','survey-A','D','reported time reduction','respondents','Q1','none',30,100),
    Claim('C03','survey-A','D','regular use','respondents','Q1','none',60,100),
    Claim('C04','model-B','D','modelled addressable work','enterprise model','year','scenario'),
    Claim('C05','case-C','C','merge rate','team C','Q2','none',80,100),
    Claim('C06','experiment-D','A','accepted task rate','assigned sample','Q2','random assignment',45,60),
    Claim('C07','comparison-E','B','completed tasks','matched teams','Q2','matched controls'),
    Claim('C08','slide-F','E','claimed productivity','unspecified','unknown','unknown'),
    Claim('C09','invoice-G','C','licence renewal','purchased seats','Q2','none',75,100),
    Claim('C10','model-H','D','modelled profit','business scenario','year','scenario'),
    Claim('C11','case-I','C','incident share','deployed changes','Q2','none',4,100),
    Claim('C12','anecdote-J','E','reported speed','single user','unknown','none'),
)
EXPECTED = frozenset(c.id for c in FIXTURE)

def ratio(c):
    a,b = c.numerator,c.denominator
    if a is None and b is None: return None
    if type(a) is not int or type(b) is not int or not 0 <= a <= b or b <= 0:
        raise ValueError('invalid fraction')
    return Fraction(a,b)

def audit(claims, expected=EXPECTED):
    claims = tuple(claims)
    if len(claims)!=len(expected) or {c.id for c in claims} != expected:
        raise ValueError('inventory mismatch')
    groups = defaultdict(list)
    rows=[]
    for c in claims:
        if c.grade not in 'ABCDE' or len(c.grade)!=1: raise ValueError('invalid grade')
        if not all(isinstance(x,str) and x.strip() for x in (c.source,c.construct,c.population,c.period,c.comparator)):
            raise ValueError('missing contract')
        q=ratio(c)
        groups[c.source].append(c.id)
        rows.append({**asdict(c),'fraction':str(q) if q is not None else None})
    return {'claims':rows,'grades':dict(sorted(Counter(c.grade for c in claims).items())),
            'unique_sources':len(groups),'repeated_sources':{k:v for k,v in groups.items() if len(v)>1}}

def comparable(a,b):
    """Contract match is necessary, not sufficient for pooling."""
    return all(getattr(a,k)==getattr(b,k) for k in ('construct','population','period','comparator')) and a.source!=b.source

if __name__=='__main__':
    print(json.dumps(audit(FIXTURE),indent=2))
