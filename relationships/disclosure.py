"""Mutual Choice IV. Synthetic payoff analysis and a separate, opt-in topic protocol."""
from dataclasses import dataclass
from enum import Enum
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from .choice import Scope, pair_status

PIN = "acd14502d009ce92d4111308c4c5e9e1e4dc0366726c31769c2f25e0733c3a09"
MOVES = ("truth", "pass", "false")


def exam():
    raw = Path(__file__).with_name("becoming_exam.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("becoming exam pin mismatch")
    return json.loads(raw)


@dataclass(frozen=True)
class Payoff:
    value: int       # benefit of an accurate mutual exchange, including avoided mismatch
    cost: int        # exposure cost if an honest answer is released
    false_gain: int  # net advantage from misleading a truthful peer, relative to passing
    harm: int = 2    # additional loss from relying on the other side's false answer

    def __post_init__(self):
        if any(type(n) is not int for n in (self.value,self.cost,self.false_gain,self.harm)):
            raise ValueError("payoffs must be integers")
        if self.cost < 0 or self.harm < 1:
            raise ValueError("expected nonnegative cost and positive harm")

    def matrix(self, mode):
        if mode not in ("direct","conditional"):
            raise ValueError("invalid release mode")
        # Rows and columns follow MOVES. Conditional release withholds both
        # messages if either passes. It does not verify the content.
        return ((self.value-self.cost, -self.cost if mode == "direct" else 0,
                 -self.cost-self.harm),
                (0,0,0), (self.false_gain,-1,-1))

    def robust(self):
        """Pass or truth weakly beats a bluff for every rational peer mixture."""
        return self.false_gain <= 0 or self.value-self.cost >= (self.cost+self.harm)*self.false_gain

    def worst_bluff(self):
        """Largest positive advantage over truth and pass, and one witness.

        For fixed truth probability, moving all remaining mass to bluff
        weakly hurts truth and leaves the other two payoffs unchanged.
        Check endpoints and the kink where truth ties pass.
        """
        v = self.value - self.cost
        k = self.cost + self.harm
        candidates = [(0, 0, 1), (1, 0, 0)]
        if v > 0:
            candidates.append((k, 0, v))

        def advantage(weights):
            t, _, f = weights
            return Fraction(self.false_gain*t - f - max(0, v*t - k*f), t+f)

        witness = max(candidates, key=advantage)
        return max(Fraction(0), advantage(witness)), witness

    def margin(self):
        return self.value-self.cost-max(0,self.false_gain)


def equilibria(a, b, mode):
    """All pure Nash equilibria for one pair of payoff tables."""
    x,y = a.matrix(mode), b.matrix(mode)
    return tuple((MOVES[i],MOVES[j]) for i,j in product(range(3),repeat=2)
                 if x[i][j] == max(row[j] for row in x)
                 and y[j][i] == max(row[i] for row in y))


def best_replies(payoff, mode, weights):
    """Peer truth/pass/false weights. No assumption of truthful reciprocation."""
    if (type(weights) is not tuple or len(weights)!=3 or
            any(type(w) is not int or w < 0 for w in weights) or not sum(weights)):
        raise ValueError("expected three nonnegative integer weights with positive sum")
    totals = [sum(v*w for v,w in zip(row,weights)) for row in payoff.matrix(mode)]
    return tuple(m for m,v in zip(MOVES,totals) if v==max(totals))


@dataclass(frozen=True)
class Perspective:
    actual: Payoff
    felt: Payoff
    cap: int
    belief: tuple[int,int,int]

    def __post_init__(self):
        if type(self.cap) is not int or self.cap < 0:
            raise ValueError("invalid personal cost ceiling")
        best_replies(self.felt, "direct", self.belief)

    def audit(self, mode):
        replies = best_replies(self.felt,mode,self.belief)
        return {"actual_margin": self.actual.margin(), "felt_margin": self.felt.margin(),
                "cost_within_both": max(self.actual.cost,self.felt.cost) <= self.cap,
                "felt_best_replies": replies,
                "no_bluff_all_mixtures": self.actual.robust() and self.felt.robust(),
                "worst_bluff": tuple(p.worst_bluff() for p in (self.actual,self.felt)),
                "bluff_advantage_against_truth": tuple(
                    max(0,p.false_gain-max(0,p.value-p.cost)) for p in (self.actual,self.felt))}


def audit(a, b, mode="direct"):
    """One round. The result never supplies either participant's choice."""
    actual = equilibria(a.actual,b.actual,mode)
    felt = equilibria(a.felt,b.felt,mode)
    sides = [s.audit(mode) for s in (a,b)]
    tt = ("truth","truth")
    return {"actual_equilibria":actual, "felt_equilibria":felt, "sides":sides,
            "truth_equilibrium_both":tt in actual and tt in felt,
            "no_bluff_all_mixtures":all(s["no_bluff_all_mixtures"] for s in sides),
            "low_cost_both":all(s["cost_within_both"] for s in sides),
            "truth_best_under_beliefs":all("truth" in s["felt_best_replies"] for s in sides)}


class Source(Enum):
    PRIVATE = "private"
    INCIDENTAL = "incidental"
    VOLUNTARY = "voluntary"


class Finding(Enum):
    FIT = "shared opportunity"
    CONFLICT = "incompatible boundary"
    UNKNOWN = "unresolved"


def route(scope: Scope, a, b, signals, source, finding):
    """Content-free local routing. Consent to discuss never authorizes a next step."""
    if type(source) is not Source or type(finding) is not Finding:
        raise ValueError("explicit source and finding required")
    if source is Source.INCIDENTAL:
        # Same route for both signs. Do not ask for confirmation by default.
        return "hold-scope-and-contain"
    if source is Source.PRIVATE or pair_status(scope,a,b,signals) != "mutual-interest":
        return "unresolved"
    return {Finding.FIT:"consider-separate-invitation",
            Finding.CONFLICT:"stop-this-step", Finding.UNKNOWN:"unresolved"}[finding]


@dataclass(frozen=True)
class Topic:
    name: str
    relevance: tuple[int,int]
    invited: tuple[bool,bool]

    def __post_init__(self):
        if type(self.name) is not str or not self.name.strip():
            raise ValueError("missing topic")
        if (type(self.relevance) is not tuple or len(self.relevance)!=2 or
                any(type(x) is not int or x < 0 for x in self.relevance)):
            raise ValueError("invalid relevance")
        if (type(self.invited) is not tuple or len(self.invited)!=2 or
                any(type(x) is not bool for x in self.invited)):
            raise ValueError("expected explicit topic opt-ins")


def agenda(topics, slots):
    """Local model of mutually invited topic names. No private answers or valence."""
    if type(slots) is not int or slots < 0:
        raise ValueError("invalid attention budget")
    topics = tuple(topics)
    if len({t.name for t in topics}) != len(topics):
        raise ValueError("duplicate topic")
    eligible = [t for t in topics if all(t.invited)]
    # Protect high unilateral relevance from being averaged away.
    eligible.sort(key=lambda t:(-max(t.relevance),-min(t.relevance),t.name))
    return tuple(t.name for t in eligible[:slots])
