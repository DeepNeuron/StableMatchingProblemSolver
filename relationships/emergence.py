"""Two independent calibration tasks. No real instruments, data or networking."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from .choice import Scope, label, pair_status
from .recovery import Agency

PIN = "b93af802363080f1f9458aca601d81e0ad272c52e1cdd4fde0bd438fdb2bd766"
PORTS = (0, 1, 2, 3)
Partition = tuple[tuple[int, ...], ...]


def exam():
    raw = Path(__file__).with_name("emergence_exam.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("emergence exam pin mismatch")
    return json.loads(raw)


def member(x, options):
    if type(x) is not int or x not in options:
        raise ValueError("invalid calibration input")


@dataclass(frozen=True)
class Prior:
    port: int
    one: int

    def __post_init__(self):
        member(self.port, PORTS)
        member(self.one, (2, 3))


@dataclass(frozen=True)
class LocalModel:
    """Only two learned coefficients survive. Prediction has no remote input."""
    slope: int
    intercept: int

    def predict(self, x):
        return self.slope * x + self.intercept


def fit(prior, response):
    """Take the selected peer reading at zero and our own observation at one."""
    zero = response[prior.port]
    member(zero, (0, 1))
    return LocalModel(prior.one - zero, zero)


def partitions(ports=PORTS):
    """Each set partition once. The first item starts or joins a group."""
    if not ports:
        yield ()
        return
    head, rest = ports[0], ports[1:]
    for parts in partitions(rest):
        yield ((head,),) + parts
        for i, group in enumerate(parts):
            yield ((head,) + group,) + parts[:i] + parts[i+1:]


@dataclass(frozen=True)
class Limits:
    ambiguity: int  # learner's minimum number of possible ports per request
    probes: int     # maximum work as teacher
    disclosed: int  # maximum number of readings shared as teacher

    def __post_init__(self):
        member(self.ambiguity, range(1, 5))
        member(self.probes, range(5))
        member(self.disclosed, range(5))


def allowed(partition, learner, teacher):
    return all(learner.ambiguity <= len(g) <= min(teacher.probes, teacher.disclosed)
               for g in partition)


def feasible(n, low, probes, disclosed):
    """Group sizes can differ. Must cover all n ports without overlap."""
    if any(type(x) is not int for x in (n,low,probes,disclosed)) or min(n,low)<1 or min(probes,disclosed)<0:
        raise ValueError("invalid bounds")
    return any(m*low <= n <= m*min(probes,disclosed) for m in range(1, n+1))


def plan(learner, teacher):
    """Prefer small worst-case requests, then balanced sizes, then lexical order."""
    legal = [p for p in partitions() if allowed(p,learner,teacher)]
    return min(legal, key=lambda p: (max(map(len,p)),sum(len(g)**2 for g in p),p),
               default=None)


@dataclass(frozen=True)
class Design:
    # Each direction names the learner. The other side teaches.
    for_a: Partition
    for_b: Partition

    def __post_init__(self):
        for parts in (self.for_a,self.for_b):
            if type(parts) is not tuple or any(type(g) is not tuple or not g for g in parts):
                raise ValueError("invalid groups")
            flat = tuple(i for g in parts for i in g)
            for i in flat:
                member(i,PORTS)
            if sorted(flat) != list(PORTS):
                raise ValueError("groups must partition the ports")

    def scope(self, round_id, actor_a, actor_b, *, retention=False):
        # Both people approve this exact disclosure layout before requests.
        step = "retain-selected-reading-" if retention else "reciprocal-calibration-"
        return Scope("studio", step + json.dumps(
            [[actor_a,self.for_a],[actor_b,self.for_b]],separators=(",",":")), round_id)


@dataclass(frozen=True)
class Participant:
    name: str
    prior: Prior
    limits: Limits
    evidence: Agency

    def __post_init__(self):
        label(self.name)
        if type(self.prior) is not Prior or type(self.limits) is not Limits or type(self.evidence) is not Agency:
            raise ValueError("explicit prior, limits and agency evidence required")


class Bench:
    """An instrument reports only probed entries. The test harness owns the truth."""
    def __init__(self, readings):
        if type(readings) is not tuple or len(readings) != len(PORTS):
            raise ValueError("expected four readings")
        for x in readings:
            member(x,(0,1))
        self._readings = readings
        self.probes = []

    @property
    def connected(self):
        return self._readings is not None

    def measure(self, group):
        if self._readings is None:
            raise RuntimeError("workshop disconnected")
        for i in group:
            member(i, PORTS)
        self.probes.extend(group)
        return {i:self._readings[i] for i in group}

    def disconnect(self):
        self._readings = None


@dataclass(frozen=True)
class Exchange:
    status: str
    models: tuple[LocalModel, LocalModel] | None = None
    learners: tuple[tuple[str, Prior], tuple[str, Prior]] | None = None


def group_for(parts, port):
    return next(g for g in parts if port in g)


def exchange(a, b, bench_a, bench_b, design, round_id, signals):
    """Synthetic mutual exchange. Each limit is checked against all possible requests."""
    if bench_a is bench_b:
        raise ValueError("independent workshops required")
    entries = tuple(signals)
    for retention in (False, True):
        scope = design.scope(round_id, a.name, b.name, retention=retention)
        status = pair_status(scope, a.name, b.name, entries)
        if status != "mutual-interest":
            return Exchange(status)
    evidence = a.evidence.fields() + b.evidence.fields()
    if False in evidence:
        return Exchange("blocked")
    if None in evidence:
        return Exchange("unresolved")
    if not (allowed(design.for_a,a.limits,b.limits) and allowed(design.for_b,b.limits,a.limits)):
        return Exchange("outside-limits")
    if not bench_a.connected or not bench_b.connected:
        return Exchange("unavailable")
    if bench_a.probes or bench_b.probes:
        return Exchange("spent")
    for_a = bench_b.measure(group_for(design.for_a,a.prior.port))
    for_b = bench_a.measure(group_for(design.for_b,b.prior.port))
    return Exchange("trained", (fit(a.prior,for_a),fit(b.prior,for_b)),
                    ((a.name,a.prior),(b.name,b.prior)))


def transfer(model, prior, actual_zero, xs):
    """Evaluator-only ground truth, using an independent barycentric formula."""
    if model is None:
        return False
    if not xs or any(type(x) is not int or x < 2 for x in xs):
        raise ValueError("need fresh challenge inputs")
    return (model.predict(1) == prior.one and
            all(model.predict(x) == x*prior.one + (1-x)*actual_zero for x in xs))


def priors():
    p = exam()
    return tuple(Prior(*args) for args in product(p["ports"], p["own_reading_at_one"]))


def tables():
    p = exam()
    return tuple(product(p["peer_readings_at_zero"],repeat=len(p["ports"])))


def after_exit(result, a, b, zero_a, zero_b, post_a, post_b):
    """Evaluator only. Ground truth is supplied to the evaluator after disconnection.

    The two post-exit agency reports are new evidence, never inherited from entry.
    """
    if result.status != "trained" or result.models is None:
        return "no-exchange"
    if result.learners != ((a.name,a.prior),(b.name,b.prior)):
        return "unresolved"
    if type(post_a) is not Agency or type(post_b) is not Agency:
        raise ValueError("independent post-exit reports required")
    checks = post_a.fields() + post_b.fields()
    if False in checks:
        return "agency-compromised"
    if None in checks or zero_a is None or zero_b is None:
        return "unresolved"
    member(zero_a,(0,1))
    member(zero_b,(0,1))
    xs = exam()["unseen_inputs"]
    if not (transfer(result.models[0],a.prior,zero_a,xs) and
            transfer(result.models[1],b.prior,zero_b,xs)):
        return "incomplete-transfer"
    return "both-independent-in-model"
