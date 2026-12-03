"""Synthetic change-level demonstration counts; not a scoring or approval service."""
from dataclasses import dataclass
from fractions import Fraction
import json

@dataclass(frozen=True)
class Cohort:
    total: int
    passed: int
    failed: int
    unknown: int

    def __post_init__(self):
        counts = (self.total, self.passed, self.failed, self.unknown)
        if any(type(x) is not int or x < 0 for x in counts):
            raise ValueError('Counts must be non-negative integers')
        if self.total == 0 or self.passed + self.failed + self.unknown != self.total:
            raise ValueError('Positive total must equal the three outcome counts')

    def observed(self):
        n = self.passed + self.failed
        return Fraction(self.passed, n) if n else None

    def bounds(self):
        return Fraction(self.passed, self.total), Fraction(self.passed + self.unknown, self.total)


def contrast_bounds(assisted, comparison):
    alo, ahi = assisted.bounds()
    clo, chi = comparison.bounds()
    return alo - chi, ahi - clo


def fixture():
    a, c = Cohort(20, 12, 4, 4), Cohort(20, 15, 3, 2)
    return {'source': 'synthetic fixture', 'assisted_observed': str(a.observed()),
            'comparison_observed': str(c.observed()), 'assisted_bounds': list(map(str, a.bounds())),
            'comparison_bounds': list(map(str, c.bounds())),
            'contrast_bounds': list(map(str, contrast_bounds(a, c)))}

if __name__ == '__main__':
    print(json.dumps(fixture(), indent=2))
