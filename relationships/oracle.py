"""Post-hoc analytic benchmark. It knows the simulator, not any real population."""
from collections import defaultdict
from itertools import product
from math import prod

from .desire import exam


def masses():
    """Enumerate the latent and measurement distributions without sampling."""
    for hidden in product((False,True), repeat=7):
        a,b,ease,slack,adapter,to_a,to_b = hidden
        prior = prod(p if bit else 1-p for bit,p in zip(hidden,(.65,.65,.55,.60,.65,.75,.75)))

        def growth(other, fit):
            transfer = (.04+.16*other+.23*ease+.15*slack+.10*adapter+.16*fit
                        +.14*(adapter and fit))
            return transfer*(.91+.08*other)*.97*(.94+.05*ease)*(.96+.03*slack)*(.86+.10*slack)

        both = growth(b,to_a)*growth(a,to_b)
        history = prod(.85 if good else .25 for good in (a,b))
        lineage = .83 if ease else .17
        pilot = prod((.13+.42*ease+.22*good+.14*adapter)*(.80+.15*good) for good in (a,b))
        for h,g,p in product((False,True), repeat=3):
            weight = prior*prod(x if bit else 1-x for bit,x in zip((h,g,p),(history,lineage,pilot)))
            yield dict(H=h,G=g,E=slack,S=adapter,K=to_a and to_b,P=p),weight,both


def cells(mask):
    """Cell mass and exact conditional event probability, up to floating point."""
    acc = defaultdict(lambda:[0.,0.])
    for features,weight,prob in masses():
        k = tuple(features[c] for c in mask)
        acc[k][0] += weight
        acc[k][1] += weight*prob
    return {k:(mass,success/mass) for k,(mass,success) in acc.items()}


def risk(mask, invert=""):
    """Population loss under a frozen source predictor, including proxy reversal."""
    table = cells(mask)
    loss = 0.
    for k,(mass,prob) in table.items():
        measured = tuple(not bit if c in invert else bit for c,bit in zip(mask,k))
        prediction = table[measured][1]
        loss += mass*(prob*(1-prob)+(prediction-prob)**2)
    return loss


def scores():
    plan = exam()["forecast"]
    return {mask or "base": [risk(mask, flip) for flip in ("","G","P")]
            for mask in plan["before"] + plan["after_pilot"]}


if __name__ == "__main__":
    for name, values in scores().items():
        print(name, *(f"{x:.6f}" for x in values))
