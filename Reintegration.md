# Mutual Choice VII · The Geometry of Reintegration

**Can an agent recover its former preferences while retaining everything
it learned as someone else?** Yes in some worlds. The important questions
are what counts as a preference, which lessons the agent still endorses,
and whether the combined state can actually be reached.

## A test that rewards changing your mind

Ari values shared authorship above private practice, public credit and
speed, in that order. In a different studio Ari develops a passion for
a new craft and tries all four actions. The lab treats the observed
outcomes as deterministic and stable through the final review.

| Action | Former prediction | Learned prediction |
| --- | --- | --- |
| Co-design | Shared authorship | Private practice |
| Rehearse | Private practice | Shared authorship |
| Publish | Public credit | A new craft |
| Rush | Speed | Speed |

At first Ari chooses co-design. During the change Ari ranks the craft
first and chooses to publish. Later Ari recovers all six former pairwise
comparisons and places the new craft between private practice and public
credit. Ari chooses to rehearse.

**Three distinct decision policies, with the first and third agreeing
on every old value comparison.** The third uses everything learned about
the four actions. Its choices differ from the first on four of the 15
nonempty menus. An archive-only control can recall every revised prediction
yet repeat all 15 former choices by consulting the stale model. A further
control swaps both predictions and preferences, hiding both changes from
an observer who sees only choices.

Use **Choices** in the [offline lab](relationships/reintegration_lab.py)
to compare these stages and restrict the available actions. **Lessons**
uses a separate pair of potentially conflicting commitments. **Routes**
tests the assumption that value and prediction updates can be separated.

## What counts as everything?

This is a finite, explicit contract. The former preferences are a strict
ordinal ranking of the four old outcomes. Memory includes every observed
action result and every recorded comparison involving the new outcome.
The agent must recall the results and use them to evaluate actions.
Recorded comparisons remain in memory even if the agent no longer endorses
them. Every comparison the agent currently endorses must hold.

The [engine](relationships/reintegration.py) tests these conditions
separately. Its demonstration learns a table from four trials and uses
it on every menu. Missing or contradictory observations leave this
learning procedure unresolved. The grid assumes complete, injective
forecasts, a common meaning for old outcomes and no ties. It assumes
that a preference can be applied to different predictions. Learning
about how to accomplish a goal is distinct from revising the goal itself.

No claim extends to preserving all lived experience, tacit skills, every
aspect of a trained system or personal identity. If the meaning of an old
outcome has changed, the former ranking needs a correspondence between
meanings before this test applies.

## 1 · When is exact reintegration possible?

Index familiar outcomes from 0 (best) to 3 (worst). Place the new outcome
X after k old ones. There are five possible slots. Each active comparison
imposes one condition.

| Required comparison | Constraint |
| --- | --- |
| Old i above X | k ≥ i + 1 |
| X above old i | k ≤ i |
| Old i above old j | i < j |
| Any item strictly above itself | Impossible |

The lower endpoint is the largest required lower bound, starting at zero.
The upper endpoint is the smallest required upper bound, starting at four.
Exact reintegration exists **if and only if** the interval is nonempty
and all old comparisons are compatible. For sufficiency, place X at the
lower endpoint and copy the learned table into both recall and use.
For necessity, any ranking preserving the old order has to respect every
lower and upper bound. [Lean](formal/Reintegration.lean) proves the
canonical construction for finite lists of requirements over indexed old
outcomes and one new outcome, independent of the numerical rank scale.

To also reproduce the original full-menu winner, require its learned
outcome to outrank each alternative. To reproduce every menu choice,
require this for every old winning pair. Binary menus expose any reversal.
Preserving all pairs suffices because a winner beats every other available
action. When two actions swap their old consequences, strict preservation
of the old ranking forces the choice between those actions to switch.

## 2 · How far away is the nearest compatible ranking?

Consider two commitments. The first puts the new craft above shared
authorship. The second puts speed above the craft. Either fits alone.
Together they imply speed outranks shared authorship. Moving the former
last outcome ahead of the former first reverses at least **three** old
pairs. Each intervening outcome must also change its relation to at least
one endpoint. Putting speed first, then the craft, then the others in
their former order attains three.

For the general distance calculation, assign each old item to one side of
X. Retain the former order within each side. Every earlier item below X
paired with a later item above X forces one reversal. Stable ordering
within each side realizes exactly those reversals. A scan through the
old list remembers how many preceding items have been placed below X.
Placing the next item above X costs that count. Placing it below adds one
to the count. When both are permitted the solver takes the cheaper
completion. [Lean](formal/PreferenceDistance.lean) proves the recurrence's
lower bound, attainability, relation to crossing counts and the stable
ordering rule. An independent search tries all 120 full rankings.

The cost is a count of changed comparisons. An agent could reasonably
care more about a single boundary than about all others combined. The
closest ranking is an illustration only. Contradictory active requirements
on one pair admit no strict order at any cost. The system never silently
drops a commitment, deletes a lesson or substitutes an approximation.

## 3 · Can the agent get there?

The [exploratory extension](relationships/reintegration_routes.json) was
added after the main panel to challenge the independent-control assumption.
It gives a coherent combined state no special accessibility. States vary
on two binary dimensions, former versus changed values and old versus
learned predictions in use. The starting state has changed values and
learned predictions. The destination has former values and learned
predictions.

| Directed graphs on these four states | Count |
| --- | ---: |
| Learned predictions usable continuously | 2,048 |
| Reachable only with an interruption | 1,024 |
| Unreachable | 1,024 |

In this coarse model only the starting and destination states use the
learned predictions. A continuous route therefore exists exactly when
there is a direct edge. With more states there could be longer continuous
routes. An interruption here means temporary loss of use. The model does
not infer memory erasure from it. The [route proofs](formal/ReintegrationRoutes.lean)
characterize arbitrary finite paths. [Breadth-first search](relationships/reintegration_routes.py)
is checked against independent simple path enumeration.

## 4 · Evidence and authority

[Mutual Choice VI](Sovereignty.md) asks whether the former profile is
recoverable. This installment assumes the target ranking is known in the
mathematical panel. A review requires separate evidence for that premise,
a feasible route, the five [MC V safeguards](Interdependence.md) and a
current request bound to the exact proposed order, facts, memory,
endorsements and round. A different slot or a changed endorsement needs a
new review. Withdrawal takes priority. The highest disposition is review
only. No change is executed and no relationship decision follows.

## Reproduce

The [main design](relationships/reintegration_exam.json) was pinned before
implementation. Each of four old outcomes can have neither comparison
with X, either direction or both. Of 256 combinations, 175 intentionally
contain a direct contradiction. Of the 81 consistent combinations, 48
preserve the entire old order. The other 33 require changing one to four
old pairs. Each rule set is crossed with 120 learned forecasts.

| Nested requirements | Worlds passing out of 30,720 |
| --- | ---: |
| Restore values, remember and apply learning, honor active comparisons | 5,760 |
| Also match the former winner when all actions are available | 1,632 |
| Also match every old menu choice | 336 |

These frequencies reflect the constructed grid. They cannot estimate
the likelihood of successful reintegration in a population. The
[independent oracle](relationships/reintegration_audit.py) compares the
actual sets of valid rankings, including every permitted slot. The Lean
cross-check compares feasibility for all 30,720 worlds, minimum distances
for 81 consistent rule sets and reachability on all 4,096 graphs.

Run from the repository root with Python 3.10+ and Lean 4.19.0 (Std only).

```sh
python3 -m relationships.reintegration_lab > Mutual-Choice-VII.html
python3 -m relationships.reintegration_audit
python3 -m relationships.reintegration_routes
python3 -m unittest discover -s tests
python3 tests/verify_reintegration.py
```
