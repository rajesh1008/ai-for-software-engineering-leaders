"""A synthetic counterfactual variant, not an empirical result or causal estimate."""
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from statistics import median
from scoreboard_lab import D, S, REVIEWS, scoreboard
import json


def variant():
    # The original fixtures remain unchanged. The 4-hour adjustment is stipulated.
    modified = [replace(d, cycle_hours=d.cycle_hours + 4) if d.period == 'after' else d for d in D]
    return scoreboard(modified, S, REVIEWS, date(2026, 11, 1),
                      {'before': False, 'after': True}, {'before': True, 'after': True})


def request_lead_times():
    # Separate invented request records, one per deployment only in this exercise.
    # The same stipulated distribution in each period is not a measurement claim.
    rows = []
    for period in ('before', 'after'):
        deps = [d for d in D if d.period == period]
        for dep, hours in zip(deps, (72, 96, 96, 120), strict=True):
            delivered = datetime.combine(dep.deployed, time.min)
            rows.append((period, dep.id, delivered - timedelta(hours=hours), delivered))
    return {period: median((end - start).total_seconds()/3600
                           for p, _, start, end in rows if p == period)
            for period in ('before', 'after')}


if __name__ == '__main__':
    print(json.dumps({'source': 'synthetic counterfactual teaching variant', 'periods': variant(),
                      'synthetic_request_lead_hours': request_lead_times(),
                      'limitations': 'Request timestamps and duration adjustment stipulated, no observed user preference or causal inference.'}, indent=2))
