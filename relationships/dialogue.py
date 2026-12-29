"""Replay one existing dyad's optional next steps, without matching either party."""
from dataclasses import dataclass
from .choice import Scope, Signal, label, pair_status


@dataclass(frozen=True)
class Round:
    identifier: str
    steps: tuple[str, ...]
    signals: tuple[Signal, ...] = ()
    exits: tuple[str, ...] = ()


def review(context, a, b, rounds):
    """Return the common options each round. Exit from this dialogue is unilateral."""
    label(context)
    if label(a) == label(b):
        raise ValueError("two different participants required")
    history = {}
    for turn in rounds:
        if type(turn) is not Round or label(turn.identifier) in history:
            raise ValueError("expected distinct rounds in chronological order")
        if not set(turn.exits) <= {a, b}:
            raise ValueError("only a participant can exit this dialogue")
        if turn.exits:
            history[turn.identifier] = {"state": "ended", "options": ()}
            break
        scopes = [Scope(context, step, turn.identifier) for step in turn.steps]
        if len(set(scopes)) != len(scopes):
            raise ValueError("duplicate step")
        for s in turn.signals:
            if type(s) is not Signal or s.scope not in scopes or {s.actor, s.other} != {a, b}:
                raise ValueError("signal outside this dialogue round")
        options = tuple(sorted(s.step for s in scopes
                               if pair_status(s, a, b, turn.signals) == "mutual-interest"))
        history[turn.identifier] = {"state": "options" if options else "hold", "options": options}
    return history
