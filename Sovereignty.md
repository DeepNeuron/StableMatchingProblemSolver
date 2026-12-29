# Mutual Choice VI · The Sovereignty of Becoming

> Can I freely choose to become someone who would refuse to become my former self?

**Yes, within a model that lets a person value both a destination and the
experience of getting there.** Keeping a way back is a different objective
from predicting whether the person will take it.

Try the [offline lab](relationships/sovereignty_lab.py). Under **Choice**,
switch between *A change of mind*, *The same preference twice* and
*A costly return*. Under **Return plan**, raise the budget from five to
seven, then delete the original pace record. Under **Consent**, see what
remains possible without a fresh request from the person concerned.

## Who decides?

The proposed governance rule gives each decision to the agent facing it.
The earlier agent chooses whether to enter and which records may be kept.
The later agent can choose to stay changed, consider a specific return,
ask for time, or revisit retention. A past request cannot compel today's
return. Today's endorsement cannot establish that yesterday's change was
free. Declining a return leaves the option open unless conditions change.

This is a design choice for the simulator. It assumes continuity of the
decision maker. Disputed identity, branching copies, incapacity and
conflicting claims of succession remain open questions. A working profile
is a small projection of a person or agent. Recovering settings cannot
undo lived experience or establish literal identity.

## 1 · A constructive example and its rivals

For two profiles A and B, let u and v be the earlier and later margins
for B over A. The earlier agent attaches extra value J ≥ 0 to undergoing
the experience. Returning later costs C ≥ 0. The two strict reports are
modeled by u + J > 0 and v + C > 0. A tie yields no positive evidence
of either strict report. Scores are compared within a time, never added
across selves.

| World | u | J | v | C | Interpretation |
| --- | ---: | ---: | ---: | ---: | --- |
| Reversal | −1 | 2 | 1 | 0 | Prefers A as an endpoint at entry, later prefers B |
| Stable ranking | 1 | 0 | 1 | 0 | Prefers B at both times |
| Costly return | −1 | 2 | −1 | 3 | Would prefer A if return were free |

All three produce the same two reports. Other worlds preserve those reports
while changing whether the agent could decline entry, review independently
or actually return. The [Lean witnesses](formal/Sovereignty.lean) rule out
a universal decoder of free choice from the two answers alone.

The stronger case requires three **assumed** conditions. Entry was informed
and voluntary, review remains independent, and a real return is available.
Given those conditions, its exact criterion is

**−J < u < 0 < v.**

The earlier agent values the opportunity enough to offset the initial
disadvantage. The later refusal survives removal of every nonnegative
return cost. For integer scores J must be at least two. Without a separate
reason to choose the path, someone initially preferring A cannot strictly
choose B in this particular deterministic model. A change in ranking
alone never establishes manipulation or freedom.

The [pinned panel](relationships/sovereignty_exam.json) has 2,400 synthetic
worlds. 1,120 yield the two strict reports. Of those, 84 meet the freedom,
availability and cost-neutral preference test. Only 18 also strictly
reverse the ranking. These are counts of parameter settings. They are
neither prevalence estimates nor a test of a person's authenticity.
The [observer](relationships/sovereignty.py) can abstain on incomplete
evidence and flags observations inconsistent with this finite panel.

## 2 · Preserve the option before information disappears

Ari works in a studio. The first change replaces pace and feedback.
The second replaces pace again and changes workspace. There are four
independently varying binary settings that get overwritten. New feedback
remains available at the second stage. The final pace and workspace are
fixed in the synthetic fixture.

| Return target | Records needed | Still available directly |
| --- | --- | --- |
| Origin after first change | 1 original pace, 2 original feedback | Original workspace |
| Origin after second change | 1 original pace, 2 original feedback, 4 original workspace | None of the original fields guaranteed |
| Middle after second change | 3 middle pace, 4 original workspace | Middle feedback |

A record belongs to a **version**. Keeping the latest pace alone cannot
recover an earlier pace reliably. The model assumes an authorized copy
can be made just before each overwrite. It never reads future settings
at an earlier stage.

### What information suffices?

Let O(h) be surviving evidence and T(h) a chosen target for history h.
[Lean proves](formal/ReturnOption.lean) that an exact decoder exists on
all modeled histories if and only if

**O(x) = O(y) implies T(x) = T(y).**

A single pair of surviving histories that disagree on the target defeats
a guarantee. This is a logical existence result. It does not give a
practical intervention. The finite [decoder](relationships/return_option.py)
uses only the surviving view, returning unknown for missing fields.

For a **fixed** observation, preserving each target is equivalent to
preserving the entire menu. Changing the layout between questions breaks
that inference. It is easy to find a different plan for each target and
mistake this for one plan that keeps tomorrow's decision open.

### What is the least cost of deferring the choice?

Assume each authorized copy holds one whole field and costs one unit.
There are L independently controlled local slots and two external
providers. Local copies survive the modeled outages. No relationship
partner's permission or presence is needed. To withstand losing either
one provider, each required field needs a local copy or a copy at both
providers. For n distinct required fields, the exact minimum is

**2n − min(L, n).**

The bound follows by counting two copies per field, saving at most one
per local slot. Assign as many fields locally as possible and duplicate
the rest to attain it. The proof concerns independent whole-field copies
under these particular failures. It excludes loss of the local store,
corruption, inaccessible formats and shared control of ostensibly separate
providers.

| With one local slot | Both online | Either provider lost | Both lost |
| --- | ---: | ---: | ---: |
| Origin after edit 1 | 2 | 3 | Impossible |
| Origin after edit 2 | 3 | 5 | Impossible |
| Middle after edit 2 | 2 | 3 | Impossible |
| All options with one plan | 4 | 7 | Impossible |

Five units suffice for **any one** target selected in advance under a
single outage. **Seven** buy the freedom to decide later. Under a shared
outage every required record needs an independent local slot. The
extension beyond the pinned one-slot grid varies local capacity from zero
to four and adds budget eight. Four local slots and four copies suffice
for every target even with both providers gone.

The planner enumerates all 4,096 layouts, 1,280 within the original
one-slot limit. It returns one least-cost layout for every maximal set
of protected records. No alternative can protect a strict superset at
that budget. It never averages away a person's priorities. If a record
is disallowed, the planner must exclude it. The demo assumes initial
permission for all four fictional records. Deletion removes every modeled
copy of the chosen record from the selected plan. It does not magically
reallocate effort before the overwrite. Changing design controls starts
another hypothetical history.

## 3 · Keep technical capability separate from standing

The [review rule](relationships/sovereignty.py) checks who is asking,
the context, exact version, current round, withdrawal, evidence for
restoration, practical feasibility and the five [MC V](Interdependence.md)
agency conditions. A no or withdrawal stops the review. Silence, stale
permission, a partner's request or missing evidence cannot authorize a
return. A later fresh choice can reopen review. The strongest result is
**review only**. The code has no execution, retention or contact channel.

The return capability is an input to the choice model. In the lab the
planner supplies the record guarantee to the review rule. The planner
alone cannot establish free entry, practicality, present authorship or
physical reversibility. No partial profile is substituted for a requested
whole. Restoring settings supplies no consent to renew a relationship.
Exit and support review remain separate under [MC II](Attachment.md).

## Reproduce and attack

Use Python 3.10+ and Lean 4.19.0 with Std from the repository root.

```sh
python3 -m relationships.sovereignty_lab > Mutual-Choice-VI.html
python3 -m relationships.sovereignty_audit
python3 -m unittest discover -s tests
python3 tests/verify_sovereignty.py
```

An independent check groups all 16 hidden histories by surviving view,
examines agreement on each target, and compares the result to the planner
and explicit reconstruction. The test suite challenges ties, friction,
pressure, erased records, mismatched stages, common outages, stale
requests, veto ordering and unknown agency. Lean and Python compare
2,400 preference worlds, 160 scoped review cases and 4,096 layouts.
The Lean proofs concern the mathematical predicates. They do not certify
the Python implementation in general or resolve questions of personal
identity.
