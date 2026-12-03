"""Fictional prioritisation worksheet; no model or external data."""
from dataclasses import dataclass, asdict
from statistics import median
import json

@dataclass(frozen=True)
class Candidate:
    name: str
    frequent: int
    measurable: int
    bounded: int
    owned: int
    @property
    def scores(self): return (self.frequent,self.measurable,self.bounded,self.owned)

def shortlist(candidates):
    candidates=list(candidates)
    if len({c.name for c in candidates}) != len(candidates): raise ValueError('duplicate candidate')
    for c in candidates:
        if any(type(s) is not int or s not in range(4) for s in c.scores): raise ValueError('invalid ordinal score')
    return sorted([c for c in candidates if min(c.scores)>=2], key=lambda c:(-sum(c.scores),c.name))

# Stipulated evidence assessments, not measured Harrowgate scores.
CANDIDATES=[Candidate(*r) for r in [
 ('Engineering intelligence',3,3,3,3),('Review and test proposals',3,2,2,3),
 ('Legacy equivalence harness',2,2,2,3),('Architecture and runbook retrieval',3,2,2,2),
 ('Autonomous deployment',2,2,0,2),('Repository-wide rewriting',1,1,0,1),
 ('Incident remediation',2,1,0,2),('Requirements drafting',3,1,2,2),
 ('Dependency upgrades',2,2,2,2),('Release note synthesis',2,2,3,2),
 ('Ticket routing',3,2,2,1),('Enterprise chatbot',3,1,1,0)]]

@dataclass(frozen=True)
class Period:
    name: str
    work_items: int
    observed: int
    active_hours: int
    calendar_class: str

def baseline(periods, target_class='ordinary', max_relative_deviation=.25):
    periods=list(periods)
    if len({p.name for p in periods})!=len(periods): raise ValueError('duplicate period')
    if not 0<=max_relative_deviation<1: raise ValueError('invalid tolerance')
    for p in periods:
        if any(type(v) is not int for v in (p.work_items,p.observed,p.active_hours)) or not 0<=p.observed<=p.work_items or p.active_hours<0 or (p.observed==0 and p.active_hours!=0): raise ValueError('invalid period')
    complete=[p for p in periods if p.calendar_class==target_class and p.work_items>0 and p.observed==p.work_items]
    if len(complete)<2: return {'status':'insufficient comparable complete periods','excluded':[p.name for p in periods if p not in complete]}
    typical=median(p.work_items for p in complete)
    flagged=[p.name for p in periods if p.calendar_class!=target_class or abs(p.work_items-typical)>typical*max_relative_deviation or p.observed!=p.work_items]
    n=sum(p.work_items for p in complete); h=sum(p.active_hours for p in complete)
    return {'status':'descriptive only','eligible_periods':[p.name for p in complete], 'flagged':flagged,'work_items':n,'active_hours':h,'hours_per_item':h/n,'median_period_volume':typical}

@dataclass(frozen=True)
class Work:
    key: str
    elapsed_hours: int
    developer_hours: int
    reviewer_hours: int
    other_hours: int

def measure(items):
    items=list(items)
    if not items or len({w.key for w in items})!=len(items): raise ValueError('empty or duplicate work')
    for w in items:
        if any(type(v) is not int or v<0 for v in (w.elapsed_hours,w.developer_hours,w.reviewer_hours,w.other_hours)): raise ValueError('invalid hours')
    return {'items':len(items),'median_elapsed_hours':median(w.elapsed_hours for w in items),'total_person_hours':sum(w.developer_hours+w.reviewer_hours+w.other_hours for w in items)}

PERIODS=[Period('May',40,40,80,'ordinary'),Period('June',44,44,88,'ordinary'),Period('July',42,42,84,'ordinary'),Period('August',84,84,84,'release campaign')]

def demo():
    return {'synthetic':True,'scores':[asdict(c)|{'total':sum(c.scores),'eligible':min(c.scores)>=2} for c in CANDIDATES], 'shortlist':[c.name for c in shortlist(CANDIDATES)], 'baseline':baseline(PERIODS), 'campaign_hours_per_item':PERIODS[-1].active_hours/PERIODS[-1].work_items,'before':measure([Work('a',48,4,2,1),Work('b',72,5,3,1)]),'after':measure([Work('a',48,2,4,1),Work('b',72,3,5,1)])}
if __name__=='__main__': print(json.dumps(demo(),indent=2))
