"""Synthetic forecasts only. The pilot is an earlier, separate task."""
from collections import defaultdict
from dataclasses import dataclass
import json
from math import sqrt
from random import Random

from .desire import Growth, exam, reciprocal


@dataclass(frozen=True)
class Pair:
    evidence: dict[str, bool]
    a: Growth
    b: Growth

    @property
    def target(self):
        return reciprocal(self.a, self.b)


def generate(seed, n, shift="fresh"):
    """One new pair per row. Proxies can shift while the growth mechanism stays fixed."""
    if shift not in ("fresh", "lineage_shift", "pilot_shift"):
        raise ValueError("unknown regime")
    rng = Random(seed)

    def draw(p):
        return rng.random() < p

    def trial():
        # Latent skill-sharing reliability of A and B, and pair-specific ease.
        a, b, ease = draw(.65), draw(.65), draw(.55)
        slack, adapter = draw(.60), draw(.65)
        to_a, to_b = draw(.75), draw(.75)
        history = all([draw(.85 if t else .25) for t in (a,b)])
        lineage = draw(.83 if ease else .17)
        # Separate synthetic trial, noisy and scored before the future tasks.
        pilot = all([draw(.13 + .42*ease + .22*t + .14*adapter)
                     and draw(.80 + .15*t) for t in (a,b)])
        features = dict(H=history, G=lineage != (shift == "lineage_shift"),
                        E=slack, S=adapter, K=to_a and to_b,
                        P=pilot != (shift == "pilot_shift"))

        def future(teacher, fits):
            # A mismatched teacher can still help via joint discovery.
            success = draw(.04 + .16*teacher + .23*ease + .15*slack
                           + .10*adapter + .16*fits + .14*(adapter and fits))
            solo = frozenset({"existing"})
            retained = solo | {"chosen"} if success else solo
            return Growth("chosen", solo, retained, draw(.91+.08*teacher),
                          draw(.97), draw(.94+.05*ease), draw(.96+.03*slack),
                          draw(.86+.10*slack))
        return Pair(features, future(b,to_a), future(a,to_b))

    return [trial() for _ in range(n)]


def key(row, mask):
    return tuple(row.evidence[k] for k in mask)


def fit(train, mask, prior_weight):
    cells = defaultdict(list)
    for row in train:
        if row.target is None:
            raise ValueError("benchmark requires known outcomes")
        cells[key(row, mask)].append(row.target)
    base = sum(map(sum, cells.values())) / len(train)
    estimates = {k: (sum(ys)+prior_weight*base)/(len(ys)+prior_weight)
                 for k,ys in cells.items()}
    return lambda row: estimates.get(key(row, mask), base)


def evaluate(rows, predict, base, bins):
    groups = [[0,0.0,0] for _ in range(bins)]
    errors, deltas = [], []
    for row in rows:
        y, prob = row.target, predict(row)
        if y is None:
            raise ValueError("missing benchmark label")
        err = (prob-y)**2
        errors.append(err)
        deltas.append(err-(base-y)**2)
        g = groups[min(int(prob*bins), bins-1)]
        g[0] += 1
        g[1] += prob
        g[2] += int(y)
    n = len(rows)
    delta = sum(deltas)/n
    se = sqrt(sum((d-delta)**2 for d in deltas)/(n*(n-1)))
    return {"brier":sum(errors)/n, "difference_vs_base":delta, "paired_se":se,
            "bins":[{"n":m,"forecast":s/m,"observed":k/m} if m else None
                    for m,s,k in groups]}


def pilot_increment(rows, before, after):
    """Exploratory paired difference, conditional on this one training fit."""
    values = [(after(r)-r.target)**2 - (before(r)-r.target)**2 for r in rows]
    n = len(values)
    mean = sum(values)/n
    return {"after_minus_before":mean,
            "paired_se":sqrt(sum((d-mean)**2 for d in values)/(n*(n-1)))}


def run():
    plan = exam()["forecast"]
    train = generate(*plan["train"])
    base = sum(x.target for x in train)/len(train)
    models = {mask:fit(train,mask,plan["prior_weight"])
              for mask in plan["before"]+plan["after_pilot"]}
    report = {"training_rate":base, "holdouts":{}}
    for regime, params in plan["holdouts"].items():
        rows = generate(*params, regime)
        report["holdouts"][regime] = {
            "n":len(rows), "rate":sum(x.target for x in rows)/len(rows),
            "exploratory_pilot":{mask:pilot_increment(rows,models[mask],models[mask+"P"])
                                 for mask in ("HGESK","HESK")},
            "scores":{mask or "base":evaluate(rows, f, base, plan["calibration_bins"])
                      for mask,f in models.items()}}
    return report


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
