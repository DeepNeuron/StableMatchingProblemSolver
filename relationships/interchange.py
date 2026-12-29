"""Local CYBERAN interchange and BRIDGE translation prototypes for the IX panel.

Records carry scoped observations only. No authorization field or shared
interpretation travels with them. Every review rechecks current group signals.
"""
from dataclasses import dataclass
from itertools import combinations
import json

from .choice import Scope, label, pair_status
from .coupling import refine, size


@dataclass(frozen=True)
class Frame:
    observers: tuple[str, ...]
    alphabet: tuple[tuple[str,str], ...]
    round_id: str
    trial: str

    def __post_init__(self):
        label(self.round_id)
        label(self.trial)
        if (type(self.observers) is not tuple or not 2 <= len(self.observers) <= 6 or
                len(set(map(label,self.observers))) != len(self.observers) or
                type(self.alphabet) is not tuple or len(self.alphabet) != len(self.observers)):
            raise ValueError("invalid group")
        for pair in self.alphabet:
            if type(pair) is not tuple or len(pair)!=2 or label(pair[0]) == label(pair[1]):
                raise ValueError("two distinct local settings required")

    def scope(self):
        return Scope("coupling", json.dumps(["join", self.trial, self.observers,
                                               self.alphabet]), self.round_id)


@dataclass(frozen=True)
class Packet:
    scope: Scope
    observer: str
    observations: tuple[tuple[str,str,int], ...]  # event id, local token, common cue

    def __post_init__(self):
        label(self.observer)
        if type(self.scope) is not Scope or type(self.observations) is not tuple:
            raise ValueError("invalid observation packet")
        for item in self.observations:
            if type(item) is not tuple or len(item)!=3:
                raise ValueError("invalid observation")
            label(item[0])
            label(item[1])
            if type(item[2]) is not int or item[2] not in (0,1):
                raise ValueError("binary cue required")

    def encode(self):
        return json.dumps(dict(schema="cyberan-mc-ix/1", scope=vars(self.scope),
                               observer=self.observer, observations=self.observations),
                          separators=(",",":"), sort_keys=True)

    @staticmethod
    def decode(raw):
        def unique(items):
            if len(dict(items)) != len(items):
                raise ValueError("duplicate field")
            return dict(items)
        obj = json.loads(raw,object_pairs_hook=unique)
        if (type(obj) is not dict or set(obj) != {"schema","scope","observer","observations"}
                or obj["schema"] != "cyberan-mc-ix/1" or type(obj["scope"]) is not dict
                or set(obj["scope"]) != {"context","step","round_id"}
                or type(obj["observations"]) is not list
                or any(type(row) is not list for row in obj["observations"])):
            raise ValueError("expected scoped observation data only")
        return Packet(Scope(**obj["scope"]),obj["observer"],tuple(map(tuple,obj["observations"])))


@dataclass(frozen=True)
class Reading:
    status: str
    rule: tuple[int,...] | None = None
    evidence: tuple[Packet,...] = ()


def join(frame, packets, signals):
    """Fail closed on missing consent, alignment, coverage or cue agreement."""
    scope, people = frame.scope(), frame.observers
    entries = tuple(signals)
    states = [pair_status(scope,a,b,entries) for a,b in combinations(people,2)]
    for reason in ("closed","blocked","paused","unresolved"):
        if reason in states:
            return Reading(reason)
    by_person = {}
    for p in packets:
        if type(p) is not Packet or p.scope != scope or p.observer not in people or p.observer in by_person:
            return Reading("conflict")
        by_person[p.observer] = p
    if len(by_person)!=len(people):
        return Reading("unresolved")
    n = len(people)
    rows = {}
    for i,actor in enumerate(people):
        seen = set()
        for event,token,cue in by_person[actor].observations:
            if event in seen or token not in frame.alphabet[i]:
                return Reading("conflict")
            seen.add(event)
            values, previous = rows.setdefault(event,({},cue))
            if previous != cue:
                return Reading("conflict")
            values[i] = frame.alphabet[i].index(token)
    output = {}
    for values,cue in rows.values():
        if len(values)!=n:
            return Reading("unresolved")
        x = sum(bit<<i for i,bit in values.items())
        if x in output:
            return Reading("conflict")
        output[x] = cue
    if len(output) != 1<<n:
        return Reading("unresolved")
    return Reading("aligned", tuple(output[i] for i in range(1<<n)),
                   tuple(by_person[p] for p in people))


@dataclass(frozen=True)
class Translation:
    status: str
    mapping: tuple[tuple[str,str], ...] = ()
    collision: tuple[int,int] | None = None


def bridge(source, target, anchors):
    """Ask if a target class is determined by a source class on matched settings."""
    if (type(source) is not tuple or type(target) is not tuple or not source or
            len(source)!=len(target) or type(anchors) is not tuple):
        raise ValueError("declare two finite vocabularies and an explicit alignment")
    for name in source + target:
        label(name)
    domain = set(range(len(source)))
    left, right = set(), set()
    for pair in anchors:
        if (type(pair) is not tuple or len(pair)!=2 or
                any(type(i) is not int or i not in domain for i in pair)):
            raise ValueError("unknown anchor")
        x,y = pair
        if x in left or y in right:
            return Translation("conflict")
        left.add(x)
        right.add(y)
    if left != domain:
        return Translation("unresolved")
    first, mapping = {}, {}
    for x,y in sorted(anchors):
        s,t = source[x],target[y]
        if mapping.setdefault(s,t) != t:
            return Translation("loss",collision=(first[s],x))
        first[s] = x
    return Translation("exact",tuple(sorted(mapping.items())))


def local_types(reading, actor):
    """Rebuild from that participant's chosen coordinate ordering and local names."""
    if reading.status != "aligned":
        return None
    rule = reading.rule
    n = size(rule)
    names = tuple(p.observer for p in reading.evidence)
    i = names.index(actor)
    # Rotate the actor's switch to position zero. Synthetic recoding only.
    order = tuple(range(i,n)) + tuple(range(i))
    def global_id(x):
        return sum(((x>>j)&1)<<k for j,k in enumerate(order))
    ids = tuple(global_id(x) for x in range(1<<n))
    layers = refine(tuple(rule[x] for x in ids))
    return ids, tuple(tuple(f"{actor}/{c}" for c in layer) for layer in layers)


def repair(reading, source, target):
    """Try successively deeper source vocabularies against the target's final one.

    Each failed translation must have a distinguishing experiment in the
    source's own coordinates. Report the experiment in shared role names.
    """
    from .coupling import witness

    if reading.status != "aligned":
        return ()
    ids,layers = local_types(reading,source)
    other,goal = local_types(reading,target)
    anchors = tuple((i,other.index(state)) for i,state in enumerate(ids))
    local = tuple(reading.rule[x] for x in ids)
    names = tuple(p.observer for p in reading.evidence)
    start = names.index(source)
    attempts = []
    for layer in layers:
        result = bridge(layer,goal[-1],anchors)
        if result.status == "exact":
            attempts.append((result,()))
            break
        word = witness(local,*result.collision)
        if word is None:
            raise ValueError("target distinction unavailable in this action space")
        attempts.append((result,tuple(names[(start+i)%len(names)] for i in word)))
    return tuple(attempts)
