"""Synthetic measurements, deliberately outside the graph search and choice gates."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from .choice import Scope, label
from .upstream import coherence as cf
from .upstream.flourish import INDICATORS, LEVELS, flourishing

EXAM_PIN = "366652a3e89a2c1d81e55344ebdfbb268b17be15b053217be641ac104816dbfb"


def fingerprint(traces, *, consent):
    """One participant's optional, synthetic behavioral trace. No compatibility score."""
    if consent is not True:
        if traces:
            raise ValueError("do not supply an unconsented trace")
        return None
    raw = Path(__file__).with_name("exam.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != EXAM_PIN:
        raise ValueError("exam pin mismatch")
    exam = json.loads(raw)
    probes = [row[0] for row in exam["probes"]]
    plan = cf.Plan(tuple(
        cf.Expectation(f"{probe}.{name}", start, end, name, probe, cf.Relation(relation))
        for name, start, end, relation in exam["comparisons"] for probe in probes
    ))
    if type(traces) is not dict or not traces.keys() <= set(probes):
        raise ValueError("unknown probe")
    for row in traces.values():
        if (type(row) not in (tuple, list) or len(row) != len(exam["phases"])
                or any(v not in exam["labels"] for v in row)):
            raise ValueError("expected one declared label per phase")
    snapshots = tuple(
        cf.Snapshot(phase, tuple(cf.Observation(key, key, "synthetic", row[i])
                                 for key, row in traces.items()))
        for i, phase in enumerate(exam["phases"])
    )
    result = cf.audit(plan, snapshots)
    return {"exam": EXAM_PIN, "phases": exam["phases"],
            "traces": {k: list(v) for k, v in traces.items()},
            "comparisons": {c.expectation.identifier: c.outcome.value for c in result.comparisons}}


def check_in(scope, subject, peer, views, *, consent, self_report="unknown"):
    """One subject, one dyad, one moment. Missing comparisons are never agreement."""
    if type(scope) is not Scope or label(subject) == label(peer):
        raise ValueError("expected a scoped dyad")
    if type(consent) is not bool or self_report not in ("unknown", "positive", "mixed", "negative"):
        raise ValueError("invalid self-report")
    if not consent and self_report != "unknown":
        raise ValueError("unconsented self-report")
    reports = {}
    for observer, view in views.items():
        if label(observer) == subject or not view.keys() <= set(INDICATORS):
            raise ValueError("expected external observer and declared indicators")
        external = {k: view.get(k, "unknown") for k in INDICATORS}
        if any(v not in LEVELS for v in external.values()):
            raise ValueError("invalid indicator")
        reports[observer] = flourishing(dict(consent=consent, self_report=self_report,
                                             external=external))
    dependence = {}
    for key in INDICATORS:
        pairs = list(combinations(sorted(reports), 2))
        known = [(a, b) for a, b in pairs if "unknown" not in
                 (reports[a]["indicators"][key], reports[b]["indicators"][key])]
        disagree = [(a, b) for a, b in known
                    if reports[a]["indicators"][key] != reports[b]["indicators"][key]]
        dependence[key] = {"disagree": disagree, "comparable": len(known),
                           "possible": len(pairs), "fraction": len(disagree) / len(known) if known else None}
    return {"scope": vars(scope).copy(), "subject": subject, "peer": peer,
            "self_report": self_report, "consent": consent, "observers": reports,
            "observer_dependence": dependence}
