"""Abstract response dynamics. No device parameters, treatment or clinical inference."""
from dataclasses import dataclass
from fractions import Fraction

from .interdependence import natural


@dataclass(frozen=True)
class Response:
    depth: int | Fraction
    peak: int | Fraction
    duration: int | Fraction
    visibility: Fraction = Fraction(1)

    def __post_init__(self):
        if any(type(v) not in (int, Fraction) for v in
               (self.depth, self.peak, self.duration, self.visibility)):
            raise ValueError("expected exact inputs")
        if min(self.depth, self.peak) < 0 or self.duration < 1 or not 0 <= self.visibility <= 1:
            raise ValueError("invalid response parameters")

    @property
    def area(self):
        return self.peak * self.duration

    @property
    def decay(self):
        return 1 - Fraction(1, self.duration)

    def remaining(self, ticks):
        natural(ticks)
        return self.area * self.decay**ticks

    def trace(self, ticks, *, reported=False, interval=None):
        """Include the initial tick. Optional additive shocks every interval ticks."""
        natural(ticks)
        if interval is not None:
            natural(interval)
            if not interval:
                raise ValueError("positive interval required")
        x, rows = Fraction(0), []
        for t in range(ticks):
            if t == 0 or (interval is not None and t % interval == 0):
                x += self.peak
            rows.append(x * self.visibility if reported else x)
            x *= self.decay
        return tuple(rows)


@dataclass(frozen=True)
class Agency:
    warning_preserved: bool | None
    refusal_available: bool | None
    participant_control: bool | None
    authorship: bool | None
    exit_available: bool | None

    def __post_init__(self):
        if any(v is not None and type(v) is not bool for v in self.fields()):
            raise ValueError("expected separate evidence for each condition")

    def fields(self):
        return (self.warning_preserved, self.refusal_available, self.participant_control,
                self.authorship, self.exit_available)


def evaluate(before, supported, independent, agency):
    """Two synthetic counterfactuals relative to the same baseline.

    Independent means the relationship counterpart no longer supplies support.
    No withdrawal or exposure experiment is proposed.
    """
    if type(agency) is not Agency:
        raise ValueError("explicit agency evidence required")
    if False in agency.fields():
        return "agency-compromised"
    if None in agency.fields() or supported is None or independent is None or before is None:
        return "unresolved"

    def improved(after):
        return after.depth > before.depth and after.area < before.area

    if not improved(supported):
        return "no-joint-improvement"
    if not improved(independent):
        return "support-dependent"
    return "independent-improvement"


def bounded_response(t):
    """Even if peak tracks connection exactly, depth can grow as area falls."""
    natural(t)
    x = Fraction(1, 2**t)
    return Response(3 - x, 3 - x, 1 + x)
