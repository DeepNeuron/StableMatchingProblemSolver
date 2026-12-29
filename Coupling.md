# Mutual Choice IX · The Irreplaceability of the Other

Two collaborators invent a signal. An understudy gets every participant's individual
record, the same number of trials, the same switches and the same computing budget.
Can the understudy recover the signal?

**Sometimes the missing resource is which actions occurred together.** Give the
understudy that correspondence and the advantage can disappear. A relationship
can contain information absent from all separate summaries. This experiment
cannot establish that a particular person is irreplaceable.

[Mutual Choice VIII](Emergence.md) asks what each person can still do alone.
Here we let the group itself build a measuring instrument. It can ask for one
informative observation, find two situations its vocabulary confuses, and
propose an experiment that would tell them apart.

## 1 · What can the observer identify?

Freeze the participants, meanings of the switches, setting order, cue, trial,
and permitted actions. Each of n participants contributes one bit. There is
one recorded binary cue for each of the 2ⁿ settings, from a deterministic
table f. A setting is a vector of switches. A rule gives the cue at each
setting. In the lab, A is the leftmost digit and the least significant bit
in the implementation.

An order-k observer gets **all** k-person subsets. For each subset and each
local setting it sees the number of positive cues. Totals are fixed, so this
also determines negative counts. No event keys link the subsets. Order zero
gets only the grand total. Each higher order determines the lower orders by
summing. A single subset alone would be weaker.

For a dyad, each switch value paired with either participant's record shows
one success in two trials in both worlds below.

| A | B | Odd rule | Even rule |
|---|---|---|---|
| 0 | 0 | 0 | 1 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |

**Sharp boundary for every n ≥ 2.** Suppose f and g agree on every order-(n−1)
count. Each such count is a sum over the two endpoints of a cube edge. If
f and g differ at one endpoint, equality of sums forces the opposite
difference at the other endpoint. Connectivity propagates disagreement to
every vertex. The only binary functions that alternate across every edge
are odd parity and its complement. Conversely, that pair agrees on every
edge sum. See [the Lean proof](formal/Coupling.lean).

Thus a predictor using only those counts must give the same answer in the
two worlds and must fail in at least one at any given setting. With equal
prior weight the best possible average accuracy on a fixed setting is 1/2,
even with internal randomness independent of the world. **One trustworthy
fully aligned setting is sufficient and, in the ambiguous case, necessary**
among such queries. This may be a recovered event key or one new measurement.
The bound assumes all the specified counts are already available.

The executable instrument enumerates compatible tables. It chooses a setting
minimizing the larger surviving bucket after either possible answer. Zero
survivors means inconsistent evidence. It never treats that as identification.

| n | All rules | Minimum order 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 16 | 2 | 12 | 2 | — | — |
| 3 | 256 | 2 | 102 | 150 | 2 | — |
| 4 | 65,536 | 2 | 1,880 | 56,204 | 7,448 | 2 |

The [audit](relationships/coupling_audit.py) checks the last unresolved
bucket independently by directly summing both completions of every partial
setting without the mask counter or its pruning. These counts describe a
complete function space. They give no population frequencies for relationships.

## 2 · Try to destroy the advantage

* **Replace the participants.** Across n = 2 through 6, new names and the same
  aligned local records recover every cue. Misalign one column by swapping
  opposite-switch events and the reconstructed table reverses every cue.
  Equal trial counts alone do not match the information budget.
* **Replace the mechanism.** If a state map preserves initial correspondence,
  every action transition and the readout, a substitute reproduces the
  response to every finite action sequence by induction. Existence, cost and
  permission to implement such a substitute remain open.
* **Replace interaction with a common source.** Draw a latent setting u and
  record x = u. One model outputs f(x), the other plays back f(u). Even the
  full passive record agrees. Holding u fixed and flipping any one switch
  separates them on all 640 single-switch tests for the parity examples.
  This differentiates two specified models under a valid intervention.
  Other hidden mechanisms may survive it. A passive anchor identifies the
  table, leaving causal origin open.

## 3 · When does a new concept earn its place?

An operational ontology here is a partition of the settings. Start with
the current cue. In each round, give a setting a signature consisting of
its old class and the classes reached by flipping A, B, and so on, in order.
Split by distinct signatures. The agents can compute this from the complete
aligned table and the stipulated switch dynamics without receiving a rule
name. A split that separates two old equals cannot be produced by any
deterministic relabeling or reweighting of their old label alone.

After d rounds, equality means agreement on every word of at most d flips.
The empty word gives the base case. Prefixing each possible first action
gives the induction step. A strict split increases the number of classes,
so the finite procedure stops. At stability every class has a well-defined
cue and one successor class per action. The [general Lean result](formal/Distinctions.lean)
shows that agreement on every finite future is the coarsest stable partition
preserving the cue. The algorithm and its finite tests instantiate this
criterion. Lean does not verify the Python implementation.

The gap counts **ordered pairs of different settings** which still have one
label but differ under some finite action word. A separate breadth-first
search finds a shortest separating word. In the three-person “any switch on”
example, 110 and 111 both light the cue. Neither single flip separates them.
Flip A then B and they become 000 and 001.

| Round | Categories | Missed pairs |
|---|---:|---:|
| Current cue | 2 | 42 |
| One flip | 5 | 12 |
| Two flips | 8 | 0 |

Parity already has two sufficient categories and zero missed pairs despite
its maximal required observer order in the worst case. Measuring a coupling
and describing its future behavior are distinct problems.

| Panel | Longer sequences tested across rules and starts | Class model errors | Repeat-current-cue errors |
|---|---:|---:|---:|
| Dyads, lengths 3–4 | 1,536 | 0 | 512 |
| Triads, lengths 4–6 | 2,156,544 | 0 | 869,376 |

These are composition checks on known dynamics. Every endpoint was present
in the table. There are no unseen populations, noisy trials or novel actions.

## 4 · BRIDGE and CYBERAN

We follow the division in [Open Recursion's architecture](https://github.com/DeepNeuron/open-recursion/blob/ec226ba35604a23f226e6dbb2c0f888fec49b38f/docs/ECOSYSTEM_ARCHITECTURE.md#L70).
These are local research prototypes with an experimental packet format.

**CYBERAN** transports scoped observations, local tokens, event keys and cues.
The [join](relationships/interchange.py) checks all directed choices for the
specific roster, alphabet, round and trial before reading packets. One refusal
closes it. A missing signal stays unresolved. A packet conveys no authority.
The model trusts the supplied current signals and event keys. It cannot
authenticate them, detect every coordinated mislabeling, prove freedom from
coercion or revoke copies already held. No real participants or private traces
belong in this exercise.

**BRIDGE** asks whether the target's label is determined by the source's
on explicitly matched settings. Exact translation exists iff every pair
merged by the source is also merged by the target. For two-way translation
test both directions. Consistent translations compose on the same domain.
Incomplete or conflicting correspondence stops the check. With full coverage,
a failed translation returns two witnesses. The repair loop rotates each
observer's coordinates, learns local names independently from the same joined
record, and exhibits a shortest action sequence before refining. Shared
coordinates and switch meanings are assumptions. The gap here concerns
observable behavior, leaving subjective experience unmeasured.

**Meta-ontology.** Group rules by which aligned settings their final
vocabularies distinguish, ignoring names. There are 5 such partitions across
16 dyad rules and 16 across 256 triad rules. One triad class includes 184
rules that distinguish all eight settings. Reverse every output and exactly
the same partition survives. Keep the original observations, label maps and
cue polarity separately. Structure alone cannot recover meaning.

The next test would give observers different action sets and independently
collected, incomplete records. A credible instrument should be able to report
which distinctions cannot be tested from either side and which extra shared
experiment would make a translation possible. The complete binary panel is
a controlled starting point for that question.

## Reproduce

The [design](relationships/coupling_exam.json) was committed separately before
the implementation. Its digest is checked by the audit and renderer. Use
Python 3.10+ and Lean 4.19.0 with Std from the repository root.

```sh
python3 -m relationships.coupling_audit
python3 -m unittest discover -s tests
python3 tests/verify_coupling.py
python3 -m relationships.coupling_lab > Mutual-Choice-IX.html
```

The Lean runner rejects proof placeholders and compares 124 parity rows
plus 2,112 rows of behavioral equivalences against Python. Every flip word
reduces to the subset of coordinates flipped an odd number of times.
The cross-check therefore uses one word for each subset.
