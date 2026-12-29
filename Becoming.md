# Mutual Choice IV · The Geometry of Becoming

Ari and Noor have ten minutes. Each wants to learn a technique the other
could teach. Neither wants to share work publicly yet. How might they find
out whether a collaboration is worth trying?

Try asking **"Would it be useful to talk about how we each like to learn?
We can skip it."** Either can mark the topic important without giving an
answer. They might discover a perfect exchange. Or one might require public
demos while the other needs privacy. Finding that out early can be valuable
to both, even if they never work together.

This offline lab asks three separate questions. Can both answer without
a strategic need to mislead? Will a decisive topic come up in time? If
they choose to collaborate, what can each do independently afterward?
No score from one question supplies consent or a prediction for the next.

## 1 · When is honesty tenable?

Use a separate payoff table for each agent. Repeat with the conditions
they **believe** they face. The simulator supplies both tables. An observer
with only a reassuring statement cannot fill in the actual costs.

| Own move / peer move | Truth | Pass | Bluff |
| --- | ---: | ---: | ---: |
| Truth | V − c | −c direct, 0 conditional | −c − h |
| Pass | 0 | 0 | 0 |
| Bluff | g | −1 | −1 |

V values an accurate exchange, including avoiding an incompatible plan.
c covers exposure, including possible embarrassment, retaliation or loss
of privacy. h is extra harm from relying on a false reply. g is the net
return to misleading a truthful peer relative to passing. Payoffs are
integers, c ≥ 0 and h ≥ 1. A bluff that meets a pass or bluff costs one
unit of effort. This normalization and the zero cost of passing matter.
If saying "pass" itself triggers punishment, this model's premise has
failed. Preserve viable refusal and independent support first.

Direct release exposes an unanswered truth. Ideal conditional release
withholds both answers if either passes. It still costs effort to prepare
a bluff and offers no protection against false content. This is a payoff
comparison only. The lab sends no messages.

[The Lean proofs](formal/Disclosure.lean) give distinct tests.

* **Mutual truth is a Nash equilibrium** exactly when each side has
  V − c ≥ max(0, g). Each can tie. Evaluate this in both tables. Separately
  check that each person's felt and actual costs stay within their own
  ceiling. Even zero cost fails the equilibrium test when g > V.
* **Silence is also an equilibrium.** With positive direct costs on both
  sides, it is strict. Conditional release makes truth tie with passing
  against a pass. It cannot make people speak.
* **Bluffing never strictly beats both alternatives under any rational
  belief about the peer** exactly when g ≤ 0 or V − c ≥ (c + h)g.
  Check this for each person in each table. The better alternative can
  change with the belief. Truth need not be dominant.

### Why checking each known peer move fails

Set V = 6, c = 1, h = 2 and g = 4. Against truth, truth earns 5 and
bluffing earns 4. Against either other move, passing beats bluffing.
But if the peer is equally likely to tell the truth or bluff, the best
reply flips.

| Move | Expected return |
| --- | ---: |
| Truth | (5 − 3) / 2 = 1 |
| Pass | 0 |
| Bluff | (4 − 1) / 2 = 1.5 |

This extra example probes the theorem outside the frozen grid.
For a quantitative design target, [worst_bluff](relationships/disclosure.py)
computes the maximum positive advantage over the better of truth and pass.
At fixed probability of peer truth, replacing all passes with bluffs can
only hurt the honest reply. The gap on this edge is piecewise linear, so
check both ends and the point where truth ties passing. Here the maximum
is **7/8** at peer weights 3 truth to 5 bluff. The calculation uses exact
fractions in Python. Lean proves the zero-gap criterion for the payoff
table via arbitrary nonnegative integer weights.

In this example cutting c to zero alone still fails the stronger test.
Reducing g to 1 at the original costs passes it. A practical design can
limit what a claim unlocks, offer a small reversible trial, and limit the
harm of relying on an inaccurate answer. Keep the right to pass. Never
manufacture a lower felt cost by concealing real exposure.

Recheck at each change of stakes. A later decision about credit, finances
or dependence may make a misleading answer more lucrative. These are
one-round comparisons. They leave learning, retaliation over time, unknown
payoffs and strategic manipulation of belief reports open.

## 2 · Which questions stay invisible?

The [agenda](relationships/disclosure.py) accepts topic names, two opt-ins
and two relevance ratings. It ranks mutually invited topics by higher
rating first, then the other rating, then name. One participant can flag
high stakes even if the other sees little relevance. Neither the private
answer nor its direction enters the ranking. A rating or invitation can
itself reveal information. The simulation assumes voluntary inputs and
does not provide a private communication channel.

* **Private or skipped.** Leave the answer unresolved. Identical public
  observations can hide opposite outcomes. No binary rule on those
  observations can be correct in both worlds.
* **Incidental.** Pause and contain further use for either direction.
  Someone can decline based on what they have learned. There is no
  obligation to forget, confirm, explain or continue. Do not circulate
  the information or use an accidental discovery to initiate a new step.
* **Voluntary.** Require two current, freely given signals for this scope.
  A confirmed conflict stops this proposal. A shared opportunity allows
  consideration of a separate invitation. [The studio example](relationships/becoming.py)
  requires fresh agreement to exchange skills. Withdrawal or pressure
  blocks the step.

With two slots and six eligible topics, place one decisive answer in each
possible topic in turn. Underestimating its relevance misses all six for
each direction. Tied ratings reach two. When one participant recognizes
the decisive topic and ranks it above the rest, all six reach the agenda
for each direction by construction. This measures access to a question,
assuming voluntary answers when selected. It cannot discover hidden
importance unaided. Inflated ratings can crowd out other topics.

## 3 · What can each do after separation?

Ari controls sound and Noor controls light. Learning the other technique
alone takes s rounds. Exchanging techniques occupies both for e rounds.
After learning, either path takes one more round to synthesize a third
control, touch. Retention of touch after exchange is specified separately
for each person. Teaching speed and retention are assumptions to challenge.

Measure the largest subset of binary controls on which every joint setting
is reachable. Four outputs can mean a square of two independent controls
or just the empty setting plus three singletons, with dimension one.
The studio generates full cubes. Python compares actual sets of settings.
[Lean](formal/Becoming.lean) proves the corresponding dimension thresholds
for these cubes.

Give each person T rounds. Compare with independent work for T rounds
each, free overlay of those independent outputs, and either solo learner
given the entire 2T budget. Each participant after separation must
strictly extend the union of the comparison sets. This happens exactly
when **both retain touch and e < T and 2T ≤ s**. Such a time window
exists with retention exactly when **2(e + 1) ≤ s**.

At T = 2, e = 1 and s = 4 each keeps eight settings. Pooled output
reaches four and double-time solo reaches four. At T = 3 the solo learner
with double time catches up. An enduring skill can coexist with a temporary
lead. The example assumes both chose touch as a goal and all five
[Mutual Choice III safeguards](Desire.md) hold. It cannot establish
well-being, identify consciousness or justify keeping a relationship going.

## Reproduce

From the repository root with Python 3.10+ and Lean 4.19.0 (Std only)

```sh
python3 -m relationships.becoming_lab > Mutual-Choice-IV.html
python3 -m relationships.becoming_audit
python3 -m unittest discover -s tests
python3 tests/verify_becoming.py
```

The [pinned design](relationships/becoming_exam.json) precedes the
implementation. Counts describe the synthetic grid only.

| Check | Result |
| --- | ---: |
| Ordered pairs of payoff tables, one per side | 1,296 |
| Mutual truth is an equilibrium | 225 |
| Of those, both costs at most one | 144 |
| Of those 144, both also pass the all-beliefs test | 121 |
| Of the original 225, strict mutual silence under direct release | 64 |
| Bluff uniquely best, direct / conditional, each out of 2,376 | 646 / 630 |
| Both retain an extra goal versus same-time solo | 28 / 432 |
| Both also beat pooling and double-time solo | 5 / 432 |

The belief grid uses 36 tables and 66 weight triples summing to ten.
Separate tests vary felt and actual payoffs, later incentives, scope,
withdrawal, priority inflation and retention. An independent tick-by-tick
simulation checks the studio thresholds. The Lean cross-check evaluates
648 payoff cells with margins and robustness flags and 432 studio rows.
The proofs cover the specified mathematics. The agenda policy, protocol
implementation and relevance estimates remain empirical or design questions.
