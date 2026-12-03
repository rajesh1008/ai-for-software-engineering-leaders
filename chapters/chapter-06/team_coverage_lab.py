"""Synthetic one-day, disjoint-cohort release checker. Not a privacy guarantee."""
from dataclasses import dataclass
from collections import Counter
import json

@dataclass(frozen=True)
class Seat:
    person: str
    team: str
    day: str
    supported: bool = True

@dataclass(frozen=True)
class Report:
    person: str
    day: str
    accepted: int


def audit(seats, reports, *, day='2026-10-01', minimum=5):
    if type(minimum) is not int or minimum < 5:
        raise ValueError('minimum must be at least five')
    roster = {}
    for s in seats:
        if not s.person or not s.team or s.day != day or type(s.supported) is not bool:
            raise ValueError('invalid cohort record')
        if s.person in roster:
            raise ValueError('duplicate or overlapping primary team')
        roster[s.person] = s
    observed = {}
    for r in reports:
        if r.day != day or r.person not in roster or not roster[r.person].supported:
            raise ValueError('report outside supported cohort or day')
        if type(r.accepted) is not int or r.accepted < 0:
            raise ValueError('invalid counter')
        if r.person in observed:
            raise ValueError('duplicate daily snapshot')
        observed[r.person] = r.accepted
    restricted, released = {}, {}
    for team in sorted({s.team for s in roster.values()}):
        members = [s for s in roster.values() if s.team == team]
        supported = [s for s in members if s.supported]
        values = [observed[s.person] for s in supported if s.person in observed]
        counts = dict(eligible=len(members), supported=len(supported), observed=len(values),
                      missing=len(supported)-len(values), unsupported=len(members)-len(supported))
        positive = sum(v > 0 for v in values)
        counts['positive_contributors'] = positive
        restricted[team] = counts
        # Fixed cohort, no incomplete sums, no publication of a residual or enterprise total.
        if len(members) < minimum or len(values) < minimum or positive < minimum:
            released[team] = {'status': 'withheld'}
        elif len(values) != len(members):
            released[team] = {'status': 'withheld'}
        else:
            released[team] = {'status': 'eligible_for_review', 'observed_acceptances': sum(values)}
    total = Counter()
    for c in restricted.values():
        total.update(c)
    return {'restricted_quality': {'teams': restricted, 'inventory': dict(total)},
            'candidate_team_view': released,
            'release_authority': False}


def fixture():
    seats, reports = [], []
    for team, size in [('Small',4),('Complete',6),('Partial',6)]:
        for i in range(size):
            p=f'{team}-{i}'
            supported = not (team == 'Partial' and i == 5)
            seats.append(Seat(p,team,'2026-10-01',supported))
            if supported and not (team == 'Partial' and i == 4):
                reports.append(Report(p,'2026-10-01',i+1))
    return seats,reports

if __name__ == '__main__':
    print(json.dumps(audit(*fixture()), indent=2, sort_keys=True))
