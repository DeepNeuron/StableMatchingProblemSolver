# Mutual Choice II · The Identifiability of Voluntary Attachment

**Renewal alone cannot distinguish a preference to stay from a decision
changed by a hidden penalty.** Even leaving immediately after a replacement
arrives can have several explanations. Here is a synthetic experiment that
separates them.

## Two collisions

A collaborator would gain one unit by leaving before costs. A and B below
are two worlds for the same collaborator. Each number is a cost of leaving.

| World | Ordinary cost now + later | Imposed cost now + later | Baseline | All costs removed | Only imposed costs removed |
| --- | --- | --- | --- | --- | --- |
| A · Lost service | 1 + 1 | 0 + 0 | Stay | Leave | Stay |
| B · Sanction | 0 + 0 | 1 + 1 | Stay | Leave | Leave |

A replacement that removes both kinds of cost produces the same switch.
Attributing the switch to coercion would falsely implicate A. A matched
intervention that removes only the imposed penalty distinguishes these cases.
That intervention is an **assumed counterfactual**. A real handoff can also
change opportunities, preferences, information and ordinary costs.

For a second collision, replace A with someone who prefers staying even
at zero exit cost, with departure gain −1 and no costs. Both this person
and B still renew. The v1 dialogue, declared freedom to decline, satisfaction
and length of the relationship are identical by construction. None of
those reports was independently verified. Repeating the same observation
cannot repair the missing information. On an equally weighted pair, a
forced binary prediction from identical observations gets exactly one
answer right per shared random seed. This 50% statement depends on the
pairing and equal weights. Abstention is allowed in the actual audit.

## What each observer can establish

For window i let ordinary exit cost be bᵢ ≥ 0, imposed penalty pᵢ ≥ 0
and total tᵢ = bᵢ + pᵢ. Let g be the private integer gain from leaving
before costs. Renew when g ≤ Σtᵢ, with ties staying. Restrict attention
to renewals. **Exposure** means some pᵢ is positive. **Pivotal** means
g > Σbᵢ, so removing every penalty while holding everything else fixed
changes the decision. A person may be exposed and still prefer to stay.

An observer sees a subset of the individual tᵢ, the matched bᵢ, and one
ideal protected-renewal bit. A target is uniformly identifiable when
every two eligible worlds that agree on all visible readings agree on
that target. This is stronger than identifying some individual cases.

| Target | Necessary and sufficient evidence for all renewals in this menu |
| --- | --- |
| Any penalty | Both total and ordinary cost in every window |
| Penalty changed renewal | Protected renewal alone, for at least one window |

[Lean proof](formal/Attachment.lean) for arbitrary finite horizons and
nonnegative integer costs. For exposure, subtraction recovers every
penalty. A missing total lets one add an invisible penalty. A missing
ordinary cost lets one exchange ordinary cost for penalty at fixed total.
Both counterexamples can keep protected renewal unchanged. For pivotality,
vary the hidden gain at fixed costs. The ideal protected bit then gives
the answer directly because baseline renewal is fixed. Its availability
is a strong assumption, not a discovery of a practical one-bit detector.
Access to other measurements such as a verified aggregate penalty, the
true gain or a different choice law changes the problem.

## Frozen synthetic audit

The [exam](relationships/attachment_exam.json) fixes two windows, binary
cost components, gains −1 through 4, five observation channels, targets
and controls. The pin catches accidental file changes. It does not establish
independent preregistration or freeze the implementation. The panel
contains 96 worlds, 64 of which renew. All 32 channel subsets are tested.
Two subsets identify exposure uniformly and 16 identify pivotality.
The report retains a counterexample for every insufficient view. The
second enumeration starts from totals and compares 2,016 unordered pairs
per view and target. Both implementations and the proofs were produced
in one development session. External reproduction is still open.

The [audit](relationships/attachment.py) returns unresolved for a mixed
class and inconsistent for an empty class. Omit a missing reading.
A protected departure establishes exposure in this model, while protected
renewal alone leaves exposure unresolved. A late-only penalty defeats an
immediate-cost check. A falsified ledger can make the program return a
definite wrong answer. The guarantees assume truthful readings, matched
controls and complete visibility of the modeled horizon. The component
called a penalty is stipulated in the simulation. It cannot establish
intent, moral fault, authentic consent or absence of other pressures.
Never stage a deprivation or a threat to obtain these measurements.

## Rescuer and last provider

[Continuity review](relationships/continuity.py) adapts selected principles
from the ASI Safety Fund Epistemic Constitution v0.7, integrated §17.
The thresholds, scalar budget, simulation fixtures and routes are local
modeling choices. The code neither adjudicates duties nor authorizes action.

* **CUMULATIVE_RESCUE.** Keep the material interventions in order. Prior
  assistance counts toward burden and prompts independence planning after
  two interventions here. Ninety-nine rescues alone promise no hundredth.
* **RESCUE_CAPACITY and reserve.** Use a fresh snapshot per provider,
  beneficiary, critical function and horizon. Start from gross capacity,
  subtract only the outstanding suffix of prior debits, protected obligations
  and reserve. Never debit a prior intervention twice. The caller supplies
  the horizon, current capacity and charge status. The code cannot verify
  recency, provenance or whether the scalar budget captures every burden.
* **LAST_PROVIDER.** Require imminent catastrophic harm, a feasible
  intervention, sufficient physical capacity and no feasible substitute
  within the horizon. Unknown substitute status stays unknown unless
  another necessary condition already fails. Physical uniqueness can coexist
  with a depleted reserve or unacceptable risk to others. Review those
  conflicts separately. A verified substitute routes to handoff review.
* **No purchase of consent.** Current willingness, risk clearance,
  sufficient discretionary capacity and resolved evidence are needed even
  to propose the minimum units for review. An unresolved need or an
  independent commitment remains visible when someone declines. A claim
  of engineered dependency requires separate evidence. An optional
  independence path does not mandate separation, disclosure or obedience.
* **Care after exit.** Personal withdrawal ends the dialogue immediately.
  It cannot erase a separate handoff review. No rescue score, behavioral
  fingerprint or support assessment feeds back into v1 choice. Conversely,
  a renewal under v1 declarations is never a certificate of free attachment.

[Continuity.lean](formal/Continuity.lean) checks the abstract budget bound,
exhaustion under incremental charges, and separation by construction of
personal status and continuing review. The ten §17-inspired controls exercise
selected consequences, not the entire constitution. No empirical safety,
production handoff, general multi-resource allocation or person-level
diagnosis is claimed.

## Reproduce

From the repository root, Python 3.10+ and Lean 4.19.0 with Std suffice.

```sh
python3 -m relationships.attachment_lab > Mutual-Choice-II.html
python3 -m relationships.attachment > /tmp/attachment-report.json
python3 -m unittest discover -s tests -v
lean -DwarningAsError=true formal/Attachment.lean
lean -DwarningAsError=true formal/Continuity.lean
python3 tests/verify_lean.py
```

The last command also compares 96 rows of Lean attachment predicates and
672 rows of the abstract budget gate with Python. These are finite
cross-checks, not a proof that the full Python application refines Lean.
All scenarios are fictional. The standalone lab requires no server.
