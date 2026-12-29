# Mutual Choice III · The Endogeneity of Desire

**A present preference can be sincerely held and causally shaped by a past
constraint.** Recovering the history and respecting today's choice are
different tasks. The positive counterpart is a relationship in which each
participant helps the other gain a capability they independently value.
Neither a history classification nor a growth forecast authorizes a
relationship. This module never changes the choice, exit or care gates.

## 1. Can we recover the origin?

Let i be the initial margin in favor of staying, u the change that would
have occurred without the historical constraint, e its presence (0 or 1)
and r its signed effect. At release every current penalty and ordinary exit
cost is zero. The observed margin is m = i + u + er. The unobserved
alternative is m₀ = i + u. All scores here are integers. Positive means
strictly prefers staying. At zero there is no strict preference to stay,
even though the separate MC II action rule renews at a tie.

| History | i | u | e | r | m | m₀ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Learning without exposure | −1 | 2 | 0 | 0 | 1 | 1 |
| Exposure without a response | −1 | 2 | 1 | 0 | 1 | 1 |
| Exposure changed the preference | −1 | 0 | 1 | 2 | 1 | −1 |
| Reinforcement without a flip | 1 | 0 | 1 | 2 | 3 | 1 |

The first three rows agree on the initial and final margins. Even a
perfect exposure log cannot distinguish the middle two. A change in the
score and a flip in strict preference are separate targets. A negative
response is possible too.

[Desire.lean](formal/Desire.lean) proves a no-decoder result for arbitrary
finite adaptive experiments that start at the current margin and share
the same post-release observation and transition functions. The observer
can choose the next query from the full transcript. If a genuine memory
trace affects recovery, this shared-state assumption can fail. The trace
control distinguishes the witness pair by exposing the response directly.
It makes no claim that such a trace is normally measurable. A learned
behavioral fingerprint computed from identical transcripts adds no information.

When the current preference is visible, a flip is identifiable **if and only
if** the sign class of the counterfactual preference is identifiable. This
pinpoints missing information. It does not supply it. The finite audit
enumerates 250 parameter settings. For initial −1, final +1 and confirmed
exposure, three settings survive. They disagree on whether pressure
changed the choice. Parameter count is not a probability.

Neither lack of an identified effect nor a changed preference establishes
freedom, authenticity, wrongdoing or a duty to leave. The model does not
cover all mechanisms of preference formation. It assumes a specified
alternative history, an additive decomposition and a fixed meaning for
the score. Never impose pressure, withdraw essential support or discredit
a present refusal to test a causal hypothesis.

## 2. The positive counterpart

Ari wants to edit audio. Noor wants to analyze survey data. Each can
teach what the other wants to learn. Compare performance at the same
horizon with the same resources under a matched solo alternative.
If both later perform their chosen tasks independently, retain their
previous options, and can decline further interaction, this is evidence
for reciprocal capability growth. Continued collaboration can be desirable.
Ending it is never a required test.

[Growth](relationships/desire.py) checks each direction separately.
A participant must retain every modeled solo option, gain a named,
self-chosen option beyond that baseline, and preserve refusal, exit,
authorship, viability and recovery. An unknown safeguard cannot generate
a pass. Losing one ability while gaining several others fails this strict
test. Borrowed capacity can be valuable while missing the portability
criterion. A shared improvement that solo participants would also enjoy
is not evidence of an additional partner effect. Some good relationships
provide comfort or sustained interdependence instead of portable skills.

[Reciprocity.lean](formal/Reciprocity.lean) treats a skill as transferable
when the partner possesses it and the interface lets the learner retain it.
For nonrival teaching, the exact condition for reciprocal expansion is
a goal missing on each side, present on the other, transferable in each
direction. This is a theorem about the declared set operation. It does
not establish which real skills transfer. The simulator also allows joint
discovery. The forecasts estimate the narrower growth event, not flourishing
or well-being. Preserve each participant's optional self-report and
conflicting observer evidence separately via [check_in](relationships/observatory.py).

### Why separate predictions are insufficient

With n pairs, if a first partners and b second partners benefit, the
exact possible number k benefiting together is

    max(0, a + b − n) ≤ k ≤ min(a, b).

The four cells are k, a−k, b−k and n+k−a−b. Lean proves necessity and
sufficiency. Two 50% directional rates allow 0% through 50% mutual growth.
The 25% product assumes independence. The same bound applies to potential
preference states on a common population when only their margins are known.
For example, let A mean prefers staying under exposure and B mean would
not prefer staying without it. Separate group rates alone generally leave
the fraction flipped unresolved, even if the rates were known exactly.

## 3. Forecast before contact, then update

The [exam](relationships/desire_exam.json) pinned the panel, seeds, feature
menus, shrinkage weight, loss and adverse conditions before evaluation.
This is an internal design checkpoint. It did not freeze all generator
coefficients or constitute external preregistration. Treat every outcome as
a property of the synthetic design.

* **H** records a noisy teaching history for both agents.
* **G** is a simulated shared training origin correlated with latent pair
  ease. It has no direct causal term. It is neither human ancestry nor a
  license to sort people by lineage.
* **E** is environmental time and resource slack.
* **S** is a compatible transfer interface. A substrate might affect memory
  persistence, communication or portability. These functional differences
  need direct tests. A substrate label alone is outside the model.
* **K** says that each partner can teach the other's chosen skill.
* **P** is a separate, earlier, low-stakes transfer and refusal exercise.
  It becomes available only after interaction.

[The simulator](relationships/forecast.py) samples teaching reliability,
pair ease, environment, interface and two directional fits. Training uses
4,096 independent synthetic pairs. Each cell frequency is shrunk toward
the training mean with weight 16. All weights stay fixed for three new
2,048-pair samples. Two controls invert one proxy while preserving the
outcome mechanism. Inverting the pilot bit is deliberately extreme.
Every model sees the same rows within a comparison. Lower Brier error
is better. The CLI prints all 12 models and five-bin calibration counts.

| Evidence | Fresh | Lineage reversed | Pilot reversed |
| --- | ---: | ---: | ---: |
| Training mean | .19941 | .20110 | .20405 |
| H | .19791 | .20092 | .20246 |
| G | .19489 | .21936 | .19983 |
| E | .18837 | .19339 | .19616 |
| S | .19605 | .19538 | .20041 |
| K | .19675 | .19595 | .19953 |
| HG | .19325 | .21900 | .19817 |
| HESK | .18064 | .18119 | .18584 |
| HGESK | .17495 | .19936 | .18138 |
| P | .19578 | .19857 | .21930 |
| HESKP | .17773 | .17899 | .19824 |
| HGESKP | .17445 | .19241 | .18921 |

In the fresh sample adding the pilot to all pre-contact evidence changes
loss by −.00050 (paired standard error .00090). Under pilot reversal it
changes loss by +.00783 (.00125). These exploratory differences are
conditional on one fitted training set. They do not include training
variation or adjust for model selection. A proxy can be useful in one
environment and actively misleading elsewhere.

As a post-hoc cross-check, [oracle.py](relationships/oracle.py) enumerates
1,024 latent and measurement combinations without sampling. It uses the
original simulator's conditional probability in each cell, which minimizes
expected squared loss there, and holds that predictor fixed under shifts.
Fresh population loss is .176310 before contact with all five signals and
.174525 after the pilot. Knowing the data-generating law is a privilege
of the simulation. The Lean Brier bound is separate. For two equally
weighted cases with identical visible features and opposite outcomes,
the minimum mean loss is .25, attained at one half.

## 4. What to measure next

Human studies motivate questions rather than the simulator's coefficients.
[Joel et al. (2017)](https://doi.org/10.1177/0956797617714580) found that
pre-date attributes failed to predict distinctive attraction to a specific
partner in two speed-dating samples. [Joel et al. (2020)](https://doi.org/10.1073/pnas.1917036117)
found prediction of change in relationship quality difficult in a large
longitudinal analysis. [Vowels and Carnelley (2022)](https://doi.org/10.1002/ejsp.2846)
report an association between support and goal outcomes.
[Feeney and Thrush (2010)](https://doi.org/10.1037/a0016961) studied
availability, noninterference and encouragement during exploration.
These outcomes differ from this study's two-sided capability criterion.

A prospective evaluation could start with consenting adult collaborators
or separately evaluated synthetic agents.

1. Let each privately name a desired capability, what they want to retain
   and a boundary they can revise. Collect a baseline task and a separate
   well-being report. An opt-out needs no explanation.
2. Freeze forecasts before contact. Use a time-matched solo task and,
   where feasible, another willing partner to separate generic practice
   from pair-specific effects. Randomize eligible task order or support
   access only when appropriate. Do not randomize coercion or relationships.
3. Update once after a short joint task with a genuine opportunity to
   decline. Measure what each can independently explain, reuse and adapt
   on a different task. Record transfer, recovery after disagreement and
   burdens on each side. Do not recycle the pilot task as the outcome.
4. Reassess privately at one and six weeks. Preserve revised goals,
   adverse outcomes, attrition and unknowns. Measure mandatory dependence,
   refusal costs and self-reported flourishing separately. One-sided
   improvement must remain visible.
5. Hold out whole people, related training families and later environments.
   Compare calibration, incremental Brier loss and high-confidence failures
   across contexts. Report uncertainty clustered by shared participants.
   Forecast actual observed outcomes separately from causal effects. Real
   paired and solo counterfactuals rarely coexist for the same task. Use
   design-based comparisons or bounds and leave individual effects unresolved
   where the design cannot identify them.

## Reproduction

Python 3.10+ and Lean 4.19.0 with Std. No third-party Python dependencies.

```sh
python3 -m relationships.desire_lab > Mutual-Choice-III.html
python3 -m relationships.forecast
python3 -m relationships.oracle
python3 -m unittest discover -s tests
python3 tests/verify_desire.py
```

The last command checks both Lean files, prints theorem dependencies and
compares 250 history rows and eight transfer masks with Python. Tests also
enumerate all four-cell assignments through seven pairs and check
state-changing query sequences. These are same-author checks, with no
external replication or real participant evidence.
