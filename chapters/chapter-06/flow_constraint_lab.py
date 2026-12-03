"""Deterministic, discrete-day teaching model. No provider calls or personal telemetry."""
from dataclasses import dataclass, asdict
from fractions import Fraction
import json

@dataclass(frozen=True)
class Day:
    day: int
    demand: int
    admitted: int
    built: int
    verified: int
    external: int
    build_queue: int
    review_queue: int


def simulate(demand: tuple[int, ...], build_capacity: int, review_capacity: int,
             wip_limit: int | None = None) -> list[Day]:
    """Admission, build and review in that order; capacities are changes/day.
    A completed build may be reviewed on the same day. No failures/rework.
    WIP cap applies before processing; deferred demand remains visible.
    """
    if not demand or any(type(v) is not int or v < 0 for v in demand):
        raise ValueError('nonnegative integer daily arrivals required')
    if any(type(v) is not int or v <= 0 for v in (build_capacity, review_capacity)):
        raise ValueError('positive integer capacities required')
    if wip_limit is not None and (type(wip_limit) is not int or wip_limit <= 0):
        raise ValueError('positive integer WIP cap required')
    external = build = review = 0
    result = []
    for day, arrivals in enumerate(demand, 1):
        external += arrivals
        admit = external if wip_limit is None else min(external, wip_limit-build-review)
        external -= admit
        build += admit
        built = min(build, build_capacity)
        build -= built
        review += built
        verified = min(review, review_capacity)
        review -= verified
        result.append(Day(day, arrivals, admit, built, verified, external, build, review))
    return result


def summary(days: list[Day]) -> dict:
    if not days:
        raise ValueError('nonempty ledger required')
    last = days[-1]
    total = sum(d.demand for d in days)
    completed = sum(d.verified for d in days)
    if total != completed + last.external + last.build_queue + last.review_queue:
        raise ValueError('flow conservation failed')
    return dict(demand=total, verified=completed, external=last.external,
                build_queue=last.build_queue, review_queue=last.review_queue,
                end_of_day_wip_mean=str(Fraction(sum(d.build_queue+d.review_queue for d in days),len(days))))


def inventory_area(intervals: list[tuple[int,int]], start: int, end: int) -> dict:
    """Exact finite-window identity, half-open residence intervals [a,b)."""
    if type(start) is not int or type(end) is not int or end <= start:
        raise ValueError('invalid observation window')
    if any(type(a) is not int or type(b) is not int or b < a for a,b in intervals):
        raise ValueError('invalid residence interval')
    overlap = sum(max(0,min(b,end)-max(a,start)) for a,b in intervals)
    # Independent interval sweep; no iteration over every time unit.
    events = {start:0,end:0}
    for a,b in intervals:
        a,b=max(a,start),min(b,end)
        if a<b:
            events[a]=events.get(a,0)+1; events[b]=events.get(b,0)-1
    active=area=0; previous=start
    for t,delta in sorted(events.items()):
        area += active*(t-previous); active += delta; previous=t
    if area != overlap or active != 0:
        raise AssertionError('residence/occupancy mismatch')
    return dict(area=area,mean_inventory=str(Fraction(area,end-start)),
                completions=sum(start < b <= end and a<b for a,b in intervals))


def mm1(arrival: Fraction, service: Fraction) -> dict:
    """Illustrative stationary M/M/1 only; units must be consistent."""
    arrival,service=Fraction(arrival),Fraction(service)
    if arrival < 0 or service <= 0 or arrival >= service:
        raise ValueError('stationary model requires 0 <= arrival < service')
    rho=arrival/service
    return dict(utilisation=str(rho), mean_system_time=str(1/(service-arrival)),
                mean_queue_time=str(rho/(service-arrival)),mean_inventory=str(arrival/(service-arrival)))


def demo():
    cases={'baseline':(3,5,None),'faster_build':(8,5,None),
           'faster_build_capped':(8,5,10),'review_elevated':(8,7,10)}
    return {**{name:summary(simulate((8,)*10,*params)) for name,params in cases.items()},
            'finite_window':inventory_area([(-2,2),(1,4),(3,8)],0,5),
            'mm1_4_of_5':mm1(Fraction(4),Fraction(5)),
            'mm1_49_of_5':mm1(Fraction(49,10),Fraction(5))}

if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
