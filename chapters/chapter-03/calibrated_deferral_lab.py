"""Synthetic fixed-grid selective-review experiment; not an authority mechanism."""
from dataclasses import dataclass
from math import log, sqrt, isfinite
import json

@dataclass(frozen=True)
class Trial:
    task: str
    config: str
    group: str
    score: float
    correct: bool | None
    eligible: bool = True


def validate(rows, config):
    rows = tuple(rows)
    if not rows or len({r.task for r in rows}) != len(rows):
        raise ValueError('empty or duplicate task registry')
    for r in rows:
        if r.config != config or not r.task or not r.group or not isfinite(r.score) or not 0 <= r.score <= 1:
            raise ValueError('invalid configuration, identity or score')
        if r.correct is not None and type(r.correct) is not bool or type(r.eligible) is not bool:
            raise ValueError('invalid evidence')
    return rows


def metrics(rows, threshold, alpha):
    retained = [r for r in rows if r.eligible and r.score >= threshold]
    n = len(retained)
    # Treat unresolved retained outcomes as failures for a conservative upper bound.
    errors = sum(r.correct is not True for r in retained)
    return {'n': len(rows), 'retained': n, 'errors_or_unknown': errors,
            'coverage': n / len(rows), 'risk_upper_empirical': errors / n if n else None,
            'hoeffding_upper': min(1., errors / n + sqrt(log(1 / alpha) / (2 * n))) if n else None}


def select(rows, config, grid, groups, budget=.15, delta=.05):
    rows = validate(rows, config)
    grid, groups = tuple(grid), tuple(groups)
    if not grid or len(set(grid)) != len(grid) or any(not isfinite(t) or not 0 <= t <= 1 for t in grid):
        raise ValueError('invalid fixed threshold grid')
    if not groups or len(set(groups)) != len(groups) or set(r.group for r in rows) - set(groups):
        raise ValueError('invalid preregistered groups')
    if not 0 < delta < 1 or not 0 < budget < 1:
        raise ValueError('invalid risk budget')
    alpha = delta / (len(grid) * len(groups))
    candidates = []
    for t in sorted(grid):
        report = {g: metrics([r for r in rows if r.group == g], t, alpha)
                  if any(r.group == g for r in rows) else None for g in groups}
        feasible = all(m is not None and m['hoeffding_upper'] is not None and m['hoeffding_upper'] <= budget for m in report.values())
        candidates.append({'threshold': t, 'groups': report, 'feasible': feasible})
    winner = next((c['threshold'] for c in candidates if c['feasible']), None)
    return {'config': config, 'groups': list(groups), 'threshold': winner, 'delta': delta,
            'risk_budget': budget, 'alpha_per_test': alpha, 'candidates': candidates,
            'calibration_tasks': sorted(r.task for r in rows)}


def evaluate(policy, rows):
    rows = validate(rows, policy['config'])
    if set(policy['calibration_tasks']) & {r.task for r in rows}:
        raise ValueError('calibration/test leakage')
    if set(r.group for r in rows) - set(policy['groups']):
        raise ValueError('unregistered workload group')
    t = policy['threshold']
    if t is None:
        return {'threshold': None, 'retained': 0, 'coverage': 0., 'risk': None}
    # A separate fixed-policy audit; multiplicity across the prespecified groups only.
    alpha = policy['delta'] / len(policy['groups'])
    reports = {g: metrics([r for r in rows if r.group == g], t, alpha)
               if any(r.group == g for r in rows) else None for g in policy['groups']}
    return {'threshold': t, 'groups': reports, 'audit_pass': all(m is not None and m['hoeffding_upper'] is not None and m['hoeffding_upper'] <= policy['risk_budget'] for m in reports.values())}


def fixture(prefix, config='A', shift=False):
    rows = []
    for group in ('routine', 'consequential'):
        for i in range(400):
            high = i < 300
            correct = not (i % (100 if group == 'routine' else 50) == 0) if high else i % 2 == 0
            if config == 'B' and high and group == 'consequential':
                correct = i % 5 != 0
            if shift and high and group == 'consequential':
                correct = i % 4 != 0
            rows.append(Trial(f'{prefix}-{group}-{i}', config, group, .9 if high else .6, correct))
    return rows


def demo():
    groups = ('routine', 'consequential')
    a = select(fixture('cal'), 'A', (.6, .9), groups)
    b = select(fixture('cal', 'B'), 'B', (.6, .9), groups)
    return {'A_calibration': a, 'B_calibration': b, 'A_audit': evaluate(a, fixture('test')),
            'A_shifted_audit': evaluate(a, fixture('shift', shift=True)), 'B_audit': evaluate(b, fixture('test', 'B'))}

if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
