"""Resource-matched reachability after a voluntary collaboration."""
from dataclasses import dataclass
from itertools import combinations, product

from .desire import Growth, reciprocal

AXES = ("sound", "light", "touch")


def dimension(outputs):
    """Maximum number of binary controls whose every joint setting is reachable."""
    if not outputs:
        raise ValueError("missing outcomes")
    for i in range(len(AXES),-1,-1):
        for axes in combinations(AXES,i):
            if len({frozenset(axes) & row for row in outputs}) == 2**i:
                return i
    raise AssertionError("empty projection must exist")


def settings(skills):
    return frozenset(frozenset(s) for n in range(len(skills)+1)
                     for s in combinations(skills,n))


@dataclass(frozen=True)
class Studio:
    rounds: int
    solo_cost: int
    exchange_cost: int
    keep_a: bool = True
    keep_b: bool = True

    def __post_init__(self):
        if any(type(x) is not int for x in (self.rounds,self.solo_cost,self.exchange_cost)):
            raise ValueError("integer time units required")
        if self.rounds < 0 or min(self.solo_cost,self.exchange_cost) < 1:
            raise ValueError("invalid time budget")
        if any(type(x) is not bool for x in (self.keep_a,self.keep_b)):
            raise ValueError("explicit retention flags required")


def repertoire(initial, budget, learning, retain=True):
    # The same synthesis rule applies to solo and collaborative routes.
    known = {initial}
    if budget >= learning:
        known.update(AXES[:2])
    if budget >= learning+1 and retain:
        known.add("touch")
    return frozenset(known)


def comparison(s: Studio):
    """Conditional on choosing the exchange route. Never infer participation."""
    a,b = AXES[:2]
    solo = tuple(repertoire(x,s.rounds,s.solo_cost) for x in (a,b))
    extra = tuple(repertoire(x,2*s.rounds,s.solo_cost) for x in (a,b))
    live = tuple(repertoire(x,s.rounds,s.exchange_cost) for x in (a,b))
    retained = tuple(repertoire(x,s.rounds,s.exchange_cost,keep)
                     for x,keep in ((a,s.keep_a),(b,s.keep_b)))
    # Simultaneous independent outputs may be overlaid without a learning step.
    pooled = {x | y for x,y in product(settings(solo[0]),settings(solo[1]))}
    control = pooled | settings(extra[0]) | settings(extra[1])
    growth = tuple(Growth("touch",x,y,True,True,True,True,True)
                   for x,y in zip(solo,retained))
    after = tuple(dimension(settings(x)) for x in retained)
    return {"solo":tuple(dimension(settings(x)) for x in solo),
            "pooled":dimension(pooled), "double_time":tuple(dimension(settings(x)) for x in extra),
            "together":tuple(dimension(settings(x)) for x in live), "after":after,
            "additional_goal_both":reciprocal(*growth),
            "joint_novelty_both":all(control < settings(x) for x in retained)}


def studio_example(s: Studio, source, finding, *, discussion, exchange):
    """One two-step fixture, never an authorization service."""
    from .choice import Scope, pair_status
    from .disclosure import route
    topic = Scope("studio","discuss medium","1")
    offer = route(topic,"A","B",discussion,source,finding)
    if offer != "consider-separate-invitation":
        return None
    if pair_status(Scope("studio","exchange","2"),"A","B",exchange) != "mutual-interest":
        return None
    return comparison(s)
