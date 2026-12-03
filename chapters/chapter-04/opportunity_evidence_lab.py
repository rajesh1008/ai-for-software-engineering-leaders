"""Synthetic opportunity registry: evidence bounds, not demand forecasts or authorisation."""
from dataclasses import dataclass
from fractions import Fraction
import json

@dataclass(frozen=True)
class Opportunity:
    id: str
    segment: str

@dataclass(frozen=True)
class Observation:
    id: str
    opportunity: str
    revision: str
    disposition: str  # confirmed, refuted, unresolved
    source: str
    adjudicator: str
    independent: bool


def assess(registry, observations, revision, segments):
    """One current, independently adjudicated observation per registered opportunity.
    Repeated identical delivery is idempotent; conflict is rejected, not overwritten.
    Unreviewed or absent evidence remains unresolved.
    """
    registry, observations, segments = tuple(registry), tuple(observations), tuple(segments)
    if not revision or not segments or len(set(segments)) != len(segments) or not all(segments):
        raise ValueError('invalid assessment scope')
    items = {x.id: x for x in registry}
    if not items or len(items) != len(registry) or any(not x.id or x.segment not in segments for x in registry):
        raise ValueError('invalid or duplicate opportunity')
    if {x.segment for x in registry} != set(segments):
        raise ValueError('missing registered segment')
    seen, current = {}, {}
    for o in observations:
        if not o.id or o.opportunity not in items or not o.revision or not o.source or not o.adjudicator or type(o.independent) is not bool or o.disposition not in ('confirmed', 'refuted', 'unresolved'):
            raise ValueError('invalid observation')
        if o.id in seen:
            if seen[o.id] != o:
                raise ValueError('conflicting observation identity')
            continue
        seen[o.id] = o
        if o.revision != revision or not o.independent:
            continue
        if o.opportunity in current:
            raise ValueError('multiple independent decisions require adjudication')
        current[o.opportunity] = o.disposition
    def summarise(population):
        n = len(population)
        confirmed = sum(current.get(x.id) == 'confirmed' for x in population)
        refuted = sum(current.get(x.id) == 'refuted' for x in population)
        unresolved = n - confirmed - refuted
        return {'registered': n, 'confirmed': confirmed, 'refuted': refuted, 'unresolved': unresolved,
                'lower': str(Fraction(confirmed, n)), 'upper': str(Fraction(confirmed + unresolved, n))}
    return {'revision': revision, 'all': summarise(registry), 'segments': {g: summarise([x for x in registry if x.segment == g]) for g in segments}}


def fixture():
    registry = [Opportunity(f'O{i}', 'service-desk' if i <= 8 else 'field-operations') for i in range(1,13)]
    dispositions = {1:'confirmed',2:'confirmed',3:'confirmed',4:'confirmed',5:'confirmed',6:'refuted',7:'refuted',9:'confirmed'}
    observations = [Observation(f'R{i}',f'O{i}','v1',d,f'event-{i}','independent-reviewer',True) for i,d in dispositions.items()]
    # The model's suggested disposition is not a reviewed fact.
    observations.append(Observation('M10','O10','v1','confirmed','model-draft','model',False))
    return registry, observations


def demo():
    r,o=fixture()
    return assess(r,o,'v1',('service-desk','field-operations'))

if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
