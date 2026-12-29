# Mutual Choice V · The Paradox of Voluntary Interdependence

Imagine two collaborators whose joint work improves every year. Each keeps
their skills, access to tools and independent support. They can leave
more easily than before, and they have more to miss.

**Yes for practical barriers. For total loss, the answer depends on whether
the advantage of staying has a ceiling.** There is a second distinction
inside the person. A large initial response to loss can coexist with fast
recovery. A low reported response can also conceal harm.

These are possibility results in two synthetic models. Neither derives
consent from payoffs, behavior or neural activity. Neither requires
changing anyone's nervous system.

## 1 · What is getting more valuable?

For each participant compare the same decision horizon and units over
time. O is the value of the independent alternative before switching
costs. R is the premium of working together over that alternative.
B is the practical barrier to switching. In this exercise all three are
nonnegative. Someone who prefers leaving is outside this positive example.

| Quantity | Definition |
| --- | --- |
| Stay | O + R |
| Leave after paying switching costs | O − B |
| Total loss from leaving | R + B |

R measures the extra value of being together. Rising absolute value O + R
alone would also count improvements both alternatives share. The example
holds the premium equal across participants and tracks each barrier
separately. It assumes both benefit from each joint unit. Real asymmetric
benefits would need their own evidence. A high premium creates no duty.

### A shared budget

Spend at most H integer units per round. Put j into the joint project and
pᵢ into each person's independent skills, transferable tools or alternative
support. A unit of joint work creates dᵢ units of fresh dependence for
person i. The [model](relationships/interdependence.py) assumes the following
returns, including an idealized division of switching costs.

```text
j + pA + pB ≤ H
R' = R + j
Oᵢ' = Oᵢ + pᵢ
Bᵢ' = (Bᵢ + dᵢ j) / (1 + pᵢ)
```

One condition per person is enough to check any fixed split forever.
For j > 0 the barrier strictly falls every round exactly when
**pᵢ Bᵢ(0) > dᵢ j**. The gap after each step equals the previous gap
divided by 1 + pᵢ, so its sign persists. Equality gives a plateau.

For positive integer starting barriers the least shared budget is

**H_min = 3 + floor(dA / BA(0)) + floor(dB / BB(0)).**

Take j = 1 and the smallest portable allocations meeting each strict
inequality. Larger joint allocations can only make the first round harder.
An adaptive schedule cannot beat that first-round bound. A barrier
already at zero cannot strictly decrease. This strict test gives no further credit
once a barrier is gone.

With zero drag, j = pA = pB = 1, R(0) = 1 and each B(0) = 4, we have
R(t) = 1 + t and B(t) = 4 / 2ᵗ. The premium is unbounded. Both barriers
approach zero. This assumes a continuing flow of effort, no depreciation
of the premium and arbitrarily fine cost units. It makes no claim about
unlimited human utility.

**Strictly decreasing does not imply vanishing.** With positive drag and
fixed p, B approaches d j / p. Even under adaptive allocations, at any
successful step pᵢ ≤ H − 2, so Bᵢ > dᵢ / (H − 2). If every new project
recreates dependence, a fixed effort budget imposes a floor.

### Change the meaning of cost

In the zero-drag example total loss starts at 5, then 4, then 4, then
4.5. For any nonnegative B, total loss is at least R. An unbounded
premium therefore rules out forever-decreasing total loss regardless
of the mechanism.

A premium can increase at every finite step while remaining bounded.
Take x = 2⁻ᵗ, R = 3 − x and B = 2x. Total loss is 3 + x, strictly
decreasing forever. This is a different growth law. See the
[Lean proofs](formal/Interdependence.lean) for the fixed policy,
adaptive floor, unboundedness and bounded counterexample.

## 2 · How much recovery capacity is needed?

Use separate variables for depth of connection, initial shock P and
duration factor D ≥ 1. Depth never enters the shock equation unless
we explicitly couple it to P. Following a single event the
[response model](relationships/recovery.py) at tick k is
P(1 − 1/D)ᵏ. Total disruption A, summed from tick zero, is **P D**.
The [Lean model](formal/Recovery.lean) proves finite mass conservation
and an arbitrarily small remaining fraction for rational durations.
It also proves the comparison inequalities using common positive scales.

At a higher peak P′, reducing total disruption requires **D′ < A / P′**.
For example, moving from peak 2 and duration 4 to peak 3 demands a duration
below 8/3. Duration 2 works. Total disruption falls from 8 to 6. If the
shortest achievable duration is D_min, the target is feasible exactly
when P′ D_min < A, assuming that minimum can be attained. No claim is made
about what a particular human, AI system or technology can achieve.

Even under the strong assumption that depth equals peak, take x = 2⁻ᵗ,
P = 3 − x and D = 1 + x. Depth and peak rise while A = 3 + 2x − x² falls.
This path can coexist with falling practical barriers and an unbounded
economic premium. It does not require unbounded emotional intensity.
The first tick alone costs P, so an unbounded peak precludes indefinitely
falling disruption in this discrete model. Changing the sampling interval
or the response law changes the bound.

**Recovery is only one axis.** The lab compares each synthetic case with
its baseline, with and without support supplied by the other participant.
The modeled improvement requires higher depth and lower disruption in
both worlds. Preserved warnings, refusal, participant control, authorship
and practical exit are independent requirements. Missing evidence stays
unresolved. Support dependence merits continuity planning. It does not
establish coercion or justify withdrawing support.

### Why a neural interface cannot settle the question

These sources address different capabilities. None tests the joint goal
of deeper attachment, easier voluntary separation and preserved agency.

- [Neuralink UAE-PRIME, NCT06992596](https://clinicaltrials.gov/study/NCT06992596)
  studies the safety and function of an implanted interface for controlling
  external devices in people with severe motor impairment.
- [SWITCH](https://pubmed.ncbi.nlm.nih.gov/36622685/) assessed an endovascular
  recording implant for computer control in four analyzed participants
  with severe paralysis. Endovascular access here involves an implanted
  device within a blood vessel. It is distinct from an intravenous infusion.
- [A 27-study meta-analysis of TMS and tDCS](https://pmc.ncbi.nlm.nih.gov/articles/PMC10510188/)
  reported effects on deliberate down-regulation of emotion. It found no
  significant corresponding effect for implicit regulation.

The model has no stimulation settings or intervention recommendations.
A participant may want recovery support, a different environment, both
or neither. No partner may demand an alteration as a condition of exit.
The support comparison is counterfactual. Do not induce distress, interrupt
care or remove assistive technology to run a test.

## 3 · Adversarial checks

| Tempting inference | Counterexample or control |
| --- | --- |
| Lower average barriers imply mutual gain | A goes from 4 to 2 while B goes from 1 to 2. |
| A good history guarantees the next step | A policy switch after eight identical rounds reverses the decline. |
| Renewal identifies voluntary attachment | Identical [MC II](Attachment.md) transcripts occur with and without a pivotal penalty. |
| Support obligates continued attachment | Last-provider review continues separately after either person exits. |
| A quieter report proves recovery | Peak 3 at full visibility and peak 6 at half visibility produce the same reported trace when both durations are 2. Their areas are 6 and 12. |
| Less disruption suffices | Blunted depth, suppressed warnings and outside control each defeat the joint criterion. |
| One fast recovery makes repeated harm benign | A train of shocks accumulates residual disruption even when each response decays quickly. |

The practical barrier, emotional burden and foregone premium stay visible
separately. There is no conversion rate between emotional and economic
units and no combined relationship score.

## Reproduce

The [economic grid](relationships/interdependence_exam.json) and the
[recovery extension](relationships/recovery_exam.json) were pinned before
implementation. Run from the repository root with Python 3.10+ and
Lean 4.19.0, Std only.

```sh
python3 -m relationships.interdependence_lab > Mutual-Choice-V.html
python3 -m relationships.interdependence_audit
python3 -m unittest discover -s tests
python3 tests/verify_interdependence.py
```

| Synthetic grid | Count |
| --- | ---: |
| Budgets and ordered pairs admitting a sustained split | 411 / 1,008 |
| Cases also permitting both barriers to approach zero | 45 / 1,008 |
| Successful fixed splits across cases, including idle options in denominator | 2,978 / 47,376 |
| Rising premium and falling pooled barrier that fail the individual test | 5,014 / 47,376 |
| Ordered response pairs with higher depth and peak | 576 / 4,096 |
| Of those, lower total disruption | 84 / 576 |

All 84 had shorter duration. The counts reflect chosen ranges and equal
enumeration, with no population interpretation. Exact rational replay,
a separate geometric sum, agent swaps and exhaustive budget search test
the formulas. Lean and Python compare 1,008 budget rows, 3,888 trajectory
rows and 130 recovery mass rows. The formal results concern the equations.
The assumptions, agency evidence and empirical relevance remain open.
