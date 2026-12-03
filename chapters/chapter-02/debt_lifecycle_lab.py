"""Deterministic teaching fixture, not empirical AI productivity estimates."""
from dataclasses import dataclass
from decimal import Decimal, localcontext
import json
D=Decimal
@dataclass(frozen=True)
class Change:
    request: str
    month: int
    components: tuple[str,...]
    engineering_hours: int
    review_hours: int
    cash: int = 0
    def __post_init__(self):
        if not self.request or type(self.month) is not int or self.month<1 or not self.components or any(not x for x in self.components) or len(set(self.components))!=len(self.components):
            raise ValueError('invalid change identity, time or component set')
        if any(type(x) is not int or x<0 for x in (self.engineering_hours,self.review_hours,self.cash)):
            raise ValueError('invalid cost')
@dataclass(frozen=True)
class Design:
    initial_hours: int
    initial_cash: int
    changes: tuple[Change,...]
    def __post_init__(self):
        if any(type(x) is not int or x<0 for x in (self.initial_hours,self.initial_cash)) or len({c.request for c in self.changes})!=len(self.changes):
            raise ValueError('invalid initial cost or repeated request')

def compare(a,b, rate=D('100'), discount=D('0.01'), horizon=6):
    if type(horizon) is not int or horizon<1 or not isinstance(rate,D) or not isinstance(discount,D) or not rate.is_finite() or not discount.is_finite() or rate<0 or discount<0:
        raise ValueError('invalid comparison assumptions')
    schedules=[{c.request:c.month for c in design.changes} for design in (a,b)]
    if schedules[0]!=schedules[1] or any(t>horizon for t in schedules[0].values()):
        raise ValueError('request scope or horizon mismatch')
    with localcontext() as ctx:
        ctx.prec=40
        def series(design):
            total=D(design.initial_hours)*rate+design.initial_cash
            rows=[total]
            for m in range(1,horizon+1):
                total+=sum((D(c.engineering_hours+c.review_hours)*rate+c.cash for c in design.changes if c.month==m),D(0))/(1+discount)**m
                rows.append(total)
            return rows
        x,y=series(a),series(b)
        return {'rapid_pv':[str(v.quantize(D('.01'))) for v in x], 'sustainable_pv':[str(v.quantize(D('.01'))) for v in y], 'rapid_minus_sustainable':str((x[-1]-y[-1]).quantize(D('.01'))), 'first_rapid_more_expensive_month':next((i for i,(u,v) in enumerate(zip(x,y)) if u>v),None), 'component_touches':[sum(len(c.components) for c in z.changes) for z in (a,b)], 'matched_requests':len(schedules[0])}

def fixture():
    rapid=Design(40,200,tuple(Change(f'R{i}',i,('api','batch','ui'),10,4,20) for i in range(1,7)))
    sustainable=Design(64,200,tuple(Change(f'R{i}',i,('rules',),4,2,20) for i in range(1,7)))
    return rapid,sustainable
if __name__=='__main__':
    a,b=fixture()
    print(json.dumps({'base':compare(a,b),'zero_discount':compare(a,b,discount=D(0)),'half_hour_value':compare(a,b,rate=D(50)),'cash_only':compare(a,b,rate=D(0))},indent=2))
