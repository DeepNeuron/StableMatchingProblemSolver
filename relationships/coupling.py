"""Mutual Choice IX. Complete synthetic response tables on binary settings."""
from collections import defaultdict, deque
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

PIN = "9386513cf418f69e4d52e2408930cc74de6158fa5255713795ea85daca4bd20f"


def exam():
    raw = Path(__file__).with_name("coupling_exam.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("coupling design pin mismatch")
    return json.loads(raw)


def size(rule):
    if type(rule) is not tuple or len(rule) not in (4,8,16,32,64) or any(
            type(b) is not int or b not in (0,1) for b in rule):
        raise ValueError("expected a complete binary panel for 2 to 6 participants")
    return len(rule).bit_length()-1


def phase(n, offset=0):
    if type(n) is not int or not 2 <= n <= 6 or type(offset) is not int or offset not in (0,1):
        raise ValueError("invalid phase panel")
    return tuple((x.bit_count()+offset)%2 for x in range(1<<n))


def rules(n):
    if type(n) is not int or n not in (2,3,4):
        raise ValueError("exhaustive panel limited to 2, 3 or 4 participants")
    return product((0,1),repeat=1<<n)


@lru_cache(None, typed=True)
def cells(n,k):
    """All order-k observer cells. Each mask names the settings in that cell."""
    if type(k) is not int or not 0 <= k <= n:
        raise ValueError("invalid observer order")
    result = []
    for group in combinations(range(n),k):
        mask = sum(1<<i for i in group)
        bins = defaultdict(int)
        for x in range(1<<n):
            bins[x & mask] |= 1<<x
        result.extend(bins[j] for j in sorted(bins))
    return tuple(result)


def counts(rule,k):
    n = size(rule)
    active = sum(v<<x for x,v in enumerate(rule))
    return bytes((c & active).bit_count() for c in cells(n,k))


def panel(n):
    """A version space over every deterministic rule, indexed by observer order."""
    if n not in (2,3,4):
        raise ValueError("panel too large")
    total = 1<<(1<<n)
    remaining = set(range(total))
    distribution = []
    for k in range(n):
        masks = cells(n,k)
        # Any higher-order view determines all lower orders by summation.
        buckets = defaultdict(list)
        for r in remaining:
            view = bytes((r & c).bit_count() for c in masks)
            buckets[view].append(r)
        unique = [rs[0] for rs in buckets.values() if len(rs)==1]
        remaining.difference_update(unique)
        distribution.append(len(unique))
    ambiguous = tuple(sorted(remaining))
    distribution.append(len(remaining))
    return dict(rules=total, minimum_order=distribution, unresolved_before_full=ambiguous)


def substitute(n):
    """Passive records plus two explicit structural models of a single intervention."""
    original, rival = phase(n), phase(n,1)
    same = all(counts(original,k)==counts(rival,k) for k in range(n))
    # Transfer the same columns. Pair one participant's records with the
    # wrong events in the negative control. No local token is added or lost.
    events = range(1<<n)
    columns = tuple(tuple((x>>i)&1 for x in events) for i in range(n))

    def rebuild(streams):
        table = {}
        for row,cue in zip(zip(*streams),original):
            table[sum(value<<i for i,value in enumerate(row))] = cue
        return tuple(table[x] for x in events)

    aligned = rebuild(columns)
    shifted = rebuild((tuple(columns[0][j^1] for j in events),) + columns[1:])

    def models(latent,action):
        return original[action],original[latent]

    passive = sum(a == b for a,b in (models(u,u) for u in events))
    swaps = sum(a != b for u in events for i in range(n)
                for a,b in [models(u,u ^ (1<<i))])
    return dict(same_proper_views=same, aligned_matches=aligned==original,
                shifted_is_rival=shifted==rival, anchor=(original[0],rival[0]),
                passive_events=passive, intervention_disagreements=swaps)


def canonical(keys):
    """Forget class names, keeping exactly which aligned states are distinguished."""
    ids = {}
    return tuple(ids.setdefault(k,len(ids)) for k in keys)


def refine(rule):
    """Generate local types from repeated intervention signatures, without a rule label."""
    n = size(rule)
    layers = [canonical(rule)]
    while True:
        last = layers[-1]
        nxt = canonical((c,tuple(last[x ^ (1<<i)] for i in range(n)))
                        for x,c in enumerate(last))
        if nxt == last:
            return tuple(layers)
        layers.append(nxt)


def witness(rule,x,y):
    """Shortest intervention sequence separating a pair. None means indistinguishable."""
    n = size(rule)
    if any(type(z) is not int or not 0 <= z < len(rule) for z in (x,y)):
        raise ValueError("unknown state")
    queue = deque([(0,())])
    seen = {0}
    while queue:
        delta, word = queue.popleft()
        if rule[x^delta] != rule[y^delta]:
            return word
        for i in range(n):
            d = delta ^ (1<<i)
            if d not in seen:
                seen.add(d)
                queue.append((d, word+(i,)))
    return None


def gaps(rule):
    """Ordered pairs that this layer still merges despite a future separating probe."""
    layers = refine(rule)
    pairs = [(x,y) for x in range(len(rule)) for y in range(len(rule))
             if x!=y and witness(rule,x,y) is not None]
    return tuple(sum(layer[x]==layer[y] for x,y in pairs) for layer in layers)


@dataclass(frozen=True)
class Instrument:
    labels: tuple[int, ...]
    cue: tuple[int, ...]
    steps: tuple[tuple[int, ...], ...]

    def predict(self, state, word):
        if type(state) is not int or not 0 <= state < len(self.labels):
            raise ValueError("invalid starting setting")
        c = self.labels[state]
        for a in word:
            if type(a) is not int or not 0 <= a < len(self.steps[c]):
                raise ValueError("unknown intervention")
            c = self.steps[c][a]
        return self.cue[c]


def instrument(rule):
    """The final vocabulary induces a deterministic dynamics on classes."""
    n = size(rule)
    labels = refine(rule)[-1]
    rows = {}
    for x,c in enumerate(labels):
        profile = (rule[x], tuple(labels[x ^ (1<<i)] for i in range(n)))
        if rows.setdefault(c,profile) != profile:
            raise AssertionError("unstable vocabulary")
    return Instrument(labels,tuple(v for v,_ in rows.values()),tuple(t for _,t in rows.values()))


def meta(n):
    """Classify rules by their induced distinction structure on the same settings."""
    if n not in (2,3):
        raise ValueError("meta panel limited to pairs and triples")
    classes = defaultdict(list)
    for rule in rules(n):
        classes[instrument(rule).labels].append(rule)
    return {signature:tuple(members) for signature,members in classes.items()}


def discriminate(n, k, readings, anchors=()):
    """Given only the view, return the minimax next joint observation, if needed."""
    candidates = rules(n)
    anchors = tuple(anchors)
    if type(readings) is not bytes or len(readings)!=len(cells(n,k)):
        raise ValueError("invalid observer evidence")
    for x,y in anchors:
        if type(x) is not int or not 0<=x<(1<<n) or type(y) is not int or y not in (0,1):
            raise ValueError("invalid anchor")
    possible = [r for r in candidates if counts(r,k)==readings and
                all(r[x]==v for x,v in anchors)]
    if len(possible)<2:
        return dict(remaining=len(possible),probe=None)
    def worst(x):
        yes = sum(r[x] for r in possible)
        return max(yes,len(possible)-yes)
    x = min(range(1<<n),key=worst)
    return dict(remaining=len(possible),probe=x,worst_remaining=worst(x))
