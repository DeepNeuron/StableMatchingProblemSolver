"""Two times, two choices. Synthetic reports never grant permission."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from .choice import Scope, label
from .recovery import Agency


PIN = "d254b5462affb93b884bdcb036933d2b01fd1cf5cd2d2b287a53f7b1438e0c32"


def exam():
    raw = Path(__file__).with_name("sovereignty_exam.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("sovereignty exam pin mismatch")
    return json.loads(raw)


@dataclass(frozen=True)
class Transition:
    before: int      # B minus A, evaluated at entry
    journey: int     # additional value of having the experience
    after: int       # B minus restored profile A, evaluated later
    cost: int        # friction of returning
    free_entry: bool
    free_review: bool
    return_available: bool

    def __post_init__(self):
        if any(type(v) is not int for v in (self.before, self.journey, self.after, self.cost)):
            raise ValueError("integer values required")
        if min(self.journey, self.cost) < 0:
            raise ValueError("negative journey or cost")
        if any(type(v) is not bool for v in (self.free_entry, self.free_review,
                                              self.return_available)):
            raise ValueError("complete synthetic worlds require explicit flags")

    @property
    def entry_yes(self):
        return self.before + self.journey > 0

    @property
    def return_no(self):
        # A report can be observed even if the offer cannot actually be honored.
        return self.after + self.cost > 0

    @property
    def qualifies(self):
        return (self.entry_yes and self.free_entry and self.free_review
                and self.return_available and self.after > 0)

    @property
    def strong(self):
        return self.qualifies and self.before < 0


def worlds():
    p = exam()["preference"]
    return tuple(Transition(*row) for row in product(
        p["margins"], p["experience_values"], p["margins"], p["return_costs"],
        *((False, True),)*len(p["boolean_factors"])))


def infer(**observations):
    """Partial evidence. Omit unobserved flags. A tie is never a strict yes/no."""
    flags = {"entry_yes", "return_no", "free_entry", "free_review", "return_available"}
    for k, v in observations.items():
        if k not in flags | {"before", "journey", "after", "cost"} or type(v) is not (
                bool if k in flags else int):
            raise ValueError("invalid observation")
    rows = [w for w in worlds() if all(getattr(w, k) == v for k, v in observations.items())]

    def status(attr):
        answers = {getattr(w, attr) for w in rows}
        if not answers:
            return "inconsistent"
        if len(answers) > 1:
            return "unresolved"
        return "yes" if True in answers else "no"

    return dict(compatible=len(rows), qualifies=status("qualifies"), strong=status("strong"))


REPLIES = ("yes", "no", "pause", "withdraw", "unknown")


@dataclass(frozen=True)
class Request:
    actor: str
    scope: Scope  # context, exact target version and current round
    reply: str

    def __post_init__(self):
        if not label(self.actor) or type(self.scope) is not Scope or self.reply not in REPLIES:
            raise ValueError("explicit scoped request required")


def review(actor, target, requests, agency, *, recoverable, feasible):
    """Self-directed review only. This function has no execution path.

    The caller supplies the current scope. No other participant gets a vote.
    Historical answers and utility estimates are deliberately absent.
    """
    label(actor)
    if type(target) is not Scope or type(agency) is not Agency:
        raise ValueError("current scope and agency evidence required")
    if any(v is not None and type(v) is not bool for v in (recoverable, feasible)):
        raise ValueError("invalid availability evidence")
    replies = set()
    for r in requests:
        if type(r) is not Request:
            raise ValueError("invalid request")
        if r.actor == actor and r.scope == target:
            replies.add(r.reply)
    if replies & {"withdraw", "no"}:
        return "declined"
    if "pause" in replies:
        return "paused"
    if replies != {"yes"}:
        return "unresolved"
    checks = (*agency.fields(), recoverable, feasible)
    if False in checks:
        return "blocked"
    return "unresolved" if None in checks else "review-only"
