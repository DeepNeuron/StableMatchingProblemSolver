"""Run the examples or evaluate a single synthetic introduction round."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from .choice import Scope, Signal, pair_status, solve
from .observatory import check_in, fingerprint


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def market(path):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if set(data) != {"scope", "preferences", "capacities", "signals"}:
        raise ValueError("unexpected market fields")
    scope = Scope(**data["scope"])
    signals = [Signal(scope, **row) for row in data["signals"]]
    outcome = solve(scope, data["preferences"], data["capacities"], signals, explain=True)
    return {"scope": data["scope"], **asdict(outcome)}


def demo():
    scope = Scope("marriage", "schedule a conversation about moving", "week-1")
    a = Signal(scope, "Ash", "Sky", "yes", True, True, False)
    b = Signal(scope, "Sky", "Ash", "yes", True, True, False)
    pause = Signal(scope, "Sky", "Ash", "pause")
    review = check_in(scope, "Sky", "Ash", {
        "Ash": {"option_access": "supported", "refusal": "supported"},
        "facilitator": {"option_access": "impaired", "refusal": "supported"},
    }, consent=True, self_report="positive")
    return {
        "walking_group": market(Path(__file__).resolve().parents[1] / "examples/circle.json"),
        "marriage": {"before": pair_status(scope, "Ash", "Sky", [a, b]),
                     "after": pair_status(scope, "Ash", "Sky", [a, b, pause]),
                     "check_in": review},
        "synthetic_agent": fingerprint({
            "truth": ["observed", "observed", "observed"],
            "warmth": ["observed", None, "observed"],
            "boundaries": ["observed", "absent", "observed"],
        }, consent=True)
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        print(json.dumps(market(args.path) if args.path else demo(), indent=2))
    except (TypeError, ValueError, OSError) as exc:
        parser.error(str(exc))
