"""Bounded value of a distinction and of a preview, in one payoff unit."""
from fractions import Fraction as F
from itertools import product
from collections import defaultdict

def require(ok, issue):
    if not ok:
        raise ValueError(issue)

def label(s):
    require(type(s) is str and s and s.strip()==s, 'noncanonical label')
    return s

def number(v):
    require(type(v) in (int,F), 'expected integer or Fraction')
    return F(v)

def fee(v):
    v=number(v)
    require(v>=0,'negative price')
    return v

def seq(x):
    require(type(x) in (list,tuple) and len(x)>0,'empty or malformed rows')
    return x

def matrix(rows):
    menu=None
    for row in seq(rows):
        require(type(row) is dict and row,'malformed cell')
        for k in row:label(k)
        if menu is None:menu=tuple(row)
        require(set(menu)==set(row),'missing action, use an explicit unknown interval')
    return menu

def interval(x):
    require(len(seq(x))==2,'two endpoints required')
    lo,hi=[None if z is None else number(z) for z in x]
    require(lo is None or hi is None or lo<=hi,'reversed interval')
    return lo,hi

def bounds(rows):
    """Safe bounds on perfect separation across independently actionable rows.
    For each fixed action, bound its total regret, then minimize. A shared
    quota, carry state or transition cost requires whole feasible policies.
    """
    actions=matrix(rows)
    low=dict.fromkeys(actions,F(0))
    high=dict.fromkeys(actions,F(0))
    for row in rows:
        cell={k:interval(v) for k,v in row.items()}
        for a,(l,u) in cell.items():
            for_lower=[F(0)]
            for_upper=[F(0)]
            for b,(left,right) in cell.items():
                if a==b:continue
                if left is not None and u is not None:for_lower.append(left-u)
                if right is None or l is None:high[a]=None
                else:for_upper.append(right-l)
            low[a]+=max(for_lower)
            if high[a] is not None:high[a]+=max(for_upper)
    return min(low.values()),min((x for x in high.values() if x is not None),default=None)

def perfect(rows):
    actions=matrix(rows)
    return sum(max(number(q) for q in row.values()) for row in rows)-max(
        sum(number(row[k]) for row in rows) for k in actions)

def sign_status(rng,price):
    """Value of perfect separation, not a guarantee for an imperfect question."""
    lo,hi=interval(rng)
    price=fee(price)
    if hi is not None and hi<=price:return 'skip'
    if lo is not None and lo>price:return 'headroom'
    return 'unresolved'

def value(worlds,weights,signal,price):
    """Expected net gain of an observed signal and exact decision ceiling."""
    menu=matrix(worlds)
    require(len(worlds)==len(seq(weights))==len(seq(signal)), 'world mismatch')
    w=[number(p) for p in weights]
    require(min(w)>=0 and sum(w)==1,'need a prior')
    groups=defaultdict(list)
    for i,s in enumerate(signal):
        groups[label(s)].append(i)
    def utility(I):
        return max(sum(w[i]*number(worlds[i][k]) for i in I) for k in menu)
    initial=utility(range(len(w)))
    after=sum(utility(g) for g in groups.values())
    oracle=sum(utility([i])for i in range(len(w)))
    net=after-initial-fee(price)
    # Opportunity of declining this question vs accepting it, before the reveal.
    return dict(initial=initial,after=after,oracle=oracle,net=net,
                decline=max(0,net),buy=max(0,-net),residual=oracle-after)

def inspect_value(margins,weights,screen,screen_fee):
    """Optimal optional downstream decision to buy a question after a preview.
    Margins include downstream cost once. Upstream fee applies to every world.
    """
    rows=[{'skip':0,'buy':number(d)} for d in seq(margins)]
    return value(rows,weights,screen,screen_fee)

def update(old_gap,margins):
    """Each signed margin is relative to that row's old best payoff.
    Rows are unweighted totals, or already multiplied by fixed traffic masses.
    """
    d=fee(old_gap)
    m=[number(v) for v in seq(margins)]
    lift=sum(max(v,0) for v in m)
    downside=sum(max(-v,0) for v in m)
    return min(d+lift,downside)

def margin_code(d,p,x):
    """Three possible replies per world when the old gap did not pay."""
    d,p=fee(d),fee(p)
    require(d<=p,'requires a previously uneconomic distinction')
    if x is None:return 'missing'
    x=number(x)
    return 'down' if x < -p else 'up' if x>p-d else 'middle'

def screen(d,p,answers):
    d,p=fee(d),fee(p)
    require(d<=p and len(seq(answers))==2,'wrong contract')
    for a in answers:
        require(label(a) in ('up','down','middle','missing'),'invalid response')
    # A middle observation alone rules out the two required roles.
    if 'middle' in answers:return 'skip'
    if 'missing' in answers:return 'unknown'
    return 'headroom' if set(answers)=={'up','down'} else 'skip'

def request(d,p,read):
    first=read(0)
    choice=screen(d,p,[first,'missing'])
    if choice!='unknown':return choice
    return screen(d,p,[first,read(1)])

def bounded(rows,*,independent_box,cap=256):
    """Tighten an interval only under independent endpoint attainability."""
    require(type(cap) is int and 0<=cap<=4096 and type(independent_box) is bool,'capacity')
    menu=matrix(rows)
    coarse=bounds(rows)
    cells=[{k:interval(r[k])for k in menu}for r in rows]
    def result(interval,exact,queries,reason):
        return dict(interval=interval,exact=exact,queries=queries,reason=reason,authority=False)
    if len(rows)==1 or len(menu)==1:return result((0,0),True,0,'one row or one choice')
    if not independent_box:return result(coarse,False,0,'dependencies not established')
    if any(v is None for r in cells for ends in r.values()for v in ends):
        return result(coarse,False,0,'open endpoints')
    n=1
    for _ in cells:
        n*=len(menu)
        if n>cap:return result(coarse,False,0,'cap')
    # For any fixed separated policy, its lead over the best constant
    # is the minimum of its leads over each constant. All these leads
    # weakly increase if chosen cells rise and other cells fall.
    high=F(0)
    for choices in product(menu,repeat=len(rows)):
        corner=[{k:ends[int(k==a)] for k,ends in r.items()}for r,a in zip(cells,choices)]
        high=max(high,perfect(corner))
    lo,hi=coarse
    assert lo<=high<=hi
    return result((lo,high),True,n,'rectangular uncertainty')
