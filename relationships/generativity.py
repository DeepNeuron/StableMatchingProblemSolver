"""Mutual Choice XIV. A learner searches programs after its teacher disconnects."""
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path

from .choice import Scope, label, pair_status

RING = tuple(range(6))
PIN = "b4d85daaf20e44401ec05842c38c75f98140247f3ef4302e19ba2b62f99e3ab2"
FOLLOWUP_PIN = "6afbe479e51c28d651aa9b7f1dffcfd1d940256b5451dbe0370555978cebdafb"
PRIOR = Fraction(1, 3)


def exam(followup=False):
    if followup:
        file, pin = "generativity_followup.json", FOLLOWUP_PIN
    else:
        file, pin = "generativity_exam.json", PIN
    raw = Path(__file__).with_name(file).read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != pin:
        raise ValueError("changed generativity exam")
    return json.loads(raw)


def edge(i):
    if type(i) is not int or i not in RING:
        raise ValueError("expected an edge from 0 through 5")
    return i


def swap(board, i, gap=1):
    tiles = list(board)
    j = (edge(i)+gap) % len(RING)
    tiles[i], tiles[j] = tiles[j], tiles[i]
    return tuple(tiles)


def play(board, program):
    for i in program:
        board = swap(board, i)
    return board


def infer(before, after):
    """Identify a primitive from one voluntarily shown example."""
    if len(before) != 6 or len(after) != 6:
        raise ValueError("six positions required")
    matches = [i for i in RING if swap(before, i) == tuple(after)]
    return matches[0] if len(matches) == 1 else None


def teach(model):
    return (edge(model)+1) % 6


def search(moves, limit=3):
    """Breadth by program length. No model, neighboring-edge test or teacher."""
    if type(limit) is not int or not 0 <= limit <= 3:
        raise ValueError("outside the frozen program budget")
    library = tuple(dict.fromkeys(edge(i) for i in moves))
    reached = {}
    for n in range(limit+1):
        for word in product(library, repeat=n):
            reached.setdefault(play(RING, word), word)
    return reached


@dataclass(frozen=True)
class Discovery:
    target: int
    word: tuple[int, ...]


def discover(moves, limit=3):
    reached = search(moves, limit)
    for i in RING:
        key = swap(RING, i, 2)
        if key in reached:
            return Discovery(i, reached[key])
    return None


def transfer(result):
    """Use *one fixed word* for every board. Verify positions by indexing."""
    if result is None:
        return False
    a = edge(result.target)
    b = (a+2) % 6
    for board in permutations(RING):
        expected = tuple(board[b if i == a else a if i == b else i] for i in RING)
        if play(board, result.word) != expected:
            return False
    return True


@dataclass(frozen=True)
class Trial:
    initial: int
    offered: int
    retained: tuple[int, ...]
    discovery: Discovery | None
    prior: Fraction | None
    free: bool | None

    @property
    def kept(self):
        return search((self.initial,)).keys() <= search(self.retained).keys()

    @property
    def unexpected(self):
        if self.prior is None:
            return None
        return self.prior <= PRIOR and self.discovery is not None

    @property
    def qualifies(self):
        return self.free is True and self.kept and self.unexpected is True


def learn(initial, offered, *, prior=PRIOR, accept=True, portable=True,
          retain_old=True, free=True, limit=3):
    """Synthetic intervention. A decline leaves the initial library untouched."""
    edge(initial)
    edge(offered)
    if prior is not None and (type(prior) is not Fraction or not 0 <= prior <= 1):
        raise ValueError("require a frozen rational probability or unknown")
    if any(type(x) is not bool for x in (accept, portable, retain_old)) or (
            free is not None and type(free) is not bool):
        raise ValueError("invalid experiment flag")
    library = [initial] if retain_old or not accept else []
    if accept and portable and offered not in library:
        library.append(offered)
    moves = tuple(library)
    return Trial(initial, offered, moves, discover(moves, limit), prior, free)


def intervene(initial, model, *, scheduler=False, **options):
    if type(scheduler) is not bool:
        raise ValueError("explicit scheduler setting required")
    edge(model)
    return learn(initial, teach(initial if scheduler else model), **options)


def scope(trial, round_id, learner, phase, offered=None):
    if learner not in ("A", "B") or phase not in ("show", "lesson"):
        raise ValueError("unknown direction or phase")
    if phase == "lesson":
        edge(offered)
    elif offered is not None:
        raise ValueError("unexpected lesson")
    step = json.dumps([label(trial), learner, phase, offered])
    return Scope("generativity", step, round_id)


def permitted(frame, signals, action):
    """Separate current scopes for observation and the specific lesson."""
    if frame.context != "generativity":
        raise ValueError("wrong scope")
    status = pair_status(frame, "A", "B", signals)
    if status != "mutual-interest":
        return status, None
    value = action()
    return ("observed", value) if value is not None else ("unresolved", None)


def repair(i, model):
    """Keep either useful lottery lesson, redirect the other four evenly."""
    return (edge(i)+(1 if (edge(model)-i) % 6 < 3 else -1)) % 6


def challenge(initial, offered, target):
    """The teacher has left before the learner receives the named goal."""
    word = search((initial, offered)).get(swap(RING, target, 2))
    return None if word is None else Discovery(target, word)
