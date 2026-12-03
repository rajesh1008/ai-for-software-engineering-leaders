"""Synthetic comparison; Python 3.11+, standard library, no model or network."""
from dataclasses import dataclass
from datetime import date, timedelta
from collections import defaultdict
from math import sqrt
import json

@dataclass(frozen=True)
class Release:
    key: str
    team: str
    assigned: str
    period: str
    deployed: date

@dataclass(frozen=True)
class Link:
    incident: str
    release: str
    occurred: date
    verdict: str  # confirmed, rejected, unresolved


def wilson(successes: int, n: int, z: float = 1.95996398454):
    if n < 0 or not 0 <= successes <= n or z <= 0:
        raise ValueError('invalid interval inputs')
    if n == 0:
        return None
    p = successes / n
    denom = 1 + z*z/n
    centre = (p + z*z/(2*n))/denom
    half = z*sqrt(p*(1-p)/n + z*z/(4*n*n))/denom
    return [max(0., centre-half), min(1., centre+half)]


def report(releases, links, as_of, days=7):
    """Count mature releases once; use confirmed in-window links only.
    Unresolved links produce a sensitivity bound, not an imputed causal label.
    Assumes complete release/incident capture and stable adjudication as of report.
    """
    if days <= 0:
        raise ValueError('nonpositive follow-up')
    by_key = {r.key: r for r in releases}
    if len(by_key) != len(releases):
        raise ValueError('duplicate release')
    teams = {}
    for r in releases:
        if r.assigned not in ('access','comparison') or r.period not in ('pre','post'):
            raise ValueError('unknown arm or period')
        if teams.setdefault(r.team, r.assigned) != r.assigned:
            raise ValueError('assignment drift')
        if r.deployed > as_of:
            raise ValueError('future release')
    seen = {}
    confirmed, unresolved = set(), set()
    outside = 0
    for l in links:
        if l.release not in by_key:
            raise ValueError('orphan link')
        if l.verdict not in ('confirmed','rejected','unresolved'):
            raise ValueError('unknown verdict')
        r = by_key[l.release]
        if l.occurred < r.deployed or l.occurred > as_of:
            raise ValueError('invalid incident chronology')
        pair = (l.incident,l.release)
        if pair in seen:
            if seen[pair] != l:
                raise ValueError('conflicting link records')
            continue
        seen[pair] = l
        if l.occurred >= r.deployed + timedelta(days=days):
            outside += 1
            continue
        if l.verdict == 'confirmed':
            confirmed.add(l.release)
        elif l.verdict == 'unresolved':
            unresolved.add(l.release)
    cells = defaultdict(list)
    for r in releases:
        cells[r.assigned, r.period].append(r)
    result = {}
    for (arm, period), rows in sorted(cells.items()):
        mature = {r.key for r in rows if r.deployed + timedelta(days=days) <= as_of}
        n = len(mature)
        c = len(mature & confirmed)
        u = len((mature & unresolved) - confirmed)
        result[f'{arm}/{period}'] = dict(n=n, immature=len(rows)-n,
            confirmed_failed=c, unresolved_only=u, rate=c/n if n else None,
            worst_case=(c+u)/n if n else None,
            wilson95_naive=wilson(c,n))
    return {'cells':result,'out_of_window_links':outside}


def descriptive_did(cells):
    """Percentage-point contrast (not causal without identifying assumptions)."""
    keys = ('access/post','access/pre','comparison/post','comparison/pre')
    if any(k not in cells or cells[k]['rate'] is None for k in keys):
        return None
    a,b,c,d = (cells[k]['rate'] for k in keys)
    return 100*((a-b)-(c-d))


def fixture():
    # Four fictional teams, 2 per arm; all dates deliberately mature.
    # Synthetic counts: 20 deployments per arm/period, 2/3 vs 2/2 failures.
    releases, links = [], []
    base = {'pre':date(2026,8,1),'post':date(2026,9,1)}
    failures = {('access','pre'):2, ('access','post'):3,
                ('comparison','pre'):2, ('comparison','post'):2}
    for (arm, period), count in failures.items():
        for i in range(20):
            key=f'{arm}-{period}-{i:02}'
            day=base[period]+timedelta(days=i)
            releases.append(Release(key,f'{arm}-{i%2}',arm,period,day))
            if i < count:
                links.append(Link(f'I-{key}',key,day+timedelta(days=1),'confirmed'))
    links.extend([Link('I-additional','access-post-00',date(2026,9,3),'confirmed'),
        Link('I-unresolved','access-post-03',date(2026,9,5),'unresolved'),
        Link('I-late','access-post-04',date(2026,9,12),'confirmed')])
    return releases,links


def main():
    releases, links = fixture()
    result=report(releases,links,date(2026,11,1))
    result['descriptive_did_pp']=descriptive_did(result['cells'])
    result['evidence']='synthetic, naive intervals assume independent releases; no causal conclusion'
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
