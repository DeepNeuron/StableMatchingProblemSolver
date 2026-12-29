# Stable Matching Problem Solver · Mutual Choice

The original [January 2016 program](https://github.com/DeepNeuron/StableMatchingProblemSolver/tree/4becaac902c789f3b06e57cbdf995bba058ce07f)
asks which students and schools would prefer to switch. The new relationship
lab asks another question first. **What step, if any, would both participants
freely choose right now?**

Try a marriage check-in, a first date, a walking group, a professional
introduction, a human–AI collaboration or two simulated AI peers. Participant
IDs carry no gender, species, role or consciousness assumptions. The same
interface can represent other kinds of participants if there is a defensible
way to understand their choices. An unknown response stays unknown.

This is an offline research prototype with synthetic data. It sends no
invitations, assigns no relationships and makes no determination of a
participant's inner life. Keep private relationship histories out of this repo.

## Mutual Choice XIV · The Generativity of Being Understood

[Can someone help you surprise yourself?](Generativity.md)
Teach one swap, then leave. Watch the learner build a move independently.
Try the challenge that better targeting makes harder and see how to keep
every earlier success.

```sh
python3 -m relationships.generativity_lab > Mutual-Choice-XIV.html
python3 -m relationships.generativity_audit
python3 tests/verify_generativity.py  # Lean 4.19.0, Std only
```

## Mutual Choice XIII · The Freedom to Surprise

[Can we understand each other better while guessing wrong more often?](Surprise.md)
Switch learning and variation on separately. Compare three ways to produce
the same odds, then find the first sequence that breaks one person's reserve.

```sh
python3 -m relationships.surprise_lab > Mutual-Choice-XIII.html
python3 -m relationships.surprise_audit
python3 tests/verify_surprise.py  # Lean 4.19.0, Std only
```

## Mutual Choice XII · The Right to Remain Different

[Can understanding and difference grow together?](Difference.md)
Compare voluntary and forced convergence, test which offers expand a
person’s independent options, and look for a restriction that passes
every smaller test.

```sh
python3 -m relationships.difference_lab > Mutual-Choice-XII.html
python3 -m relationships.difference_audit
python3 tests/verify_difference.py  # Lean 4.19.0, Std only
```

## Mutual Choice XI · The Birth of a Shared World

[What can two agents represent together, and what can each keep on exit?](Shared.md)
Give each agent one live bit. Discover alternative axes for the same world,
try the cycle that breaks independent updates and explore which voluntary
questions or portable resources protect each person's distinctions.

```sh
python3 -m relationships.shared_lab > Mutual-Choice-XI.html
python3 -m relationships.shared_audit
python3 tests/verify_shared.py  # Lean 4.19.0, Std only
```

## Mutual Choice X · The Co-Evolution of Meaning

[Can a pair invent a distinction neither could identify alone?](Meaning.md)
Try two worlds with identical solo records. Hand control from one agent
to the other and see when a fifth category becomes necessary. Compare the
pair with a single operator who has both actions.

```sh
python3 -m relationships.meaning_lab > Mutual-Choice-X.html
python3 -m relationships.meaning_audit
python3 tests/verify_meaning.py  # Lean 4.19.0, Std only
```

## Mutual Choice IX · The Irreplaceability of the Other

[What can only be seen together?](Coupling.md) Separate the participants’
records, give substitutes the event alignment, and test a common-cause
replay. Edit all 256 three-person rules and let two observers discover
which distinctions they need to translate each other's predictions.

```sh
python3 -m relationships.coupling_lab > Mutual-Choice-IX.html
python3 -m relationships.coupling_audit
python3 tests/verify_coupling.py  # Lean 4.19.0, Std only
```

## Mutual Choice VIII · The Emergence of the Third Self

[Reciprocal teaching and independent use](Emergence.md) asks what each
agent can do after the other leaves. Try the disconnected prediction
test, vary both parties’ disclosure limits and compare with an informed
substitute.

```sh
python3 -m relationships.emergence_lab > Mutual-Choice-VIII.html
python3 -m relationships.emergence_audit
python3 tests/verify_emergence.py  # Lean 4.19.0, Std only
```

## Mutual Choice VII · The Geometry of Reintegration

[Former preferences and retained learning](Reintegration.md) asks when
old values fit new knowledge. Try three experiments on changing actions,
conflicting lessons and the ability to keep using knowledge along a route
back to the old ranking.

```sh
python3 -m relationships.reintegration_lab > Mutual-Choice-VII.html
python3 -m relationships.reintegration_audit
python3 -m relationships.reintegration_routes
python3 tests/verify_reintegration.py  # Lean 4.19.0, Std only
```

## Mutual Choice VI · The Sovereignty of Becoming

[Choosing change and keeping a way back](Sovereignty.md) asks how an agent
can freely choose to change and later decline an available return. Compare
identical answers across six histories, design a plan for two earlier
profiles, and test what a present refusal does to that plan.

```sh
python3 -m relationships.sovereignty_lab > Mutual-Choice-VI.html
python3 -m relationships.sovereignty_audit
python3 tests/verify_sovereignty.py  # Lean 4.19.0, Std only
```

## Mutual Choice V · The Paradox of Voluntary Interdependence

[Value, exit barriers and recovery](Interdependence.md) separates what
someone gives up by leaving from what makes leaving difficult. Try the
same reported recovery curve with two different underlying burdens.

```sh
python3 -m relationships.interdependence_lab > Mutual-Choice-V.html
python3 -m relationships.interdependence_audit
python3 tests/verify_interdependence.py  # Lean 4.19.0, Std only
```

## Mutual Choice IV · The Geometry of Becoming

[Disclosure, discovery and independent capabilities](Becoming.md) asks when
both people can be honest even under uncertainty. Switch between a missed
opportunity and a missed boundary, then compare what each collaborator
keeps after separation with what they could have learned alone.

```sh
python3 -m relationships.becoming_lab > Mutual-Choice-IV.html
python3 -m relationships.becoming_audit
python3 tests/verify_becoming.py  # Lean 4.19.0, Std only
```

## Mutual Choice III · The Endogeneity of Desire

[Origins, reciprocal growth and prediction](Desire.md) studies identical
post-release choices with different histories, then asks what a partnership
leaves each participant able to do independently. Explore the two-sided
outcome and compare synthetic forecasts under three environments.

```sh
python3 -m relationships.desire_lab > Mutual-Choice-III.html
python3 -m relationships.forecast
python3 tests/verify_desire.py  # Lean 4.19.0, Std only
```

## Try it

From the repository root, with Python 3.10+ and no third-party packages,

```sh
python3 -m relationships.playground > Mutual-Choice.html
python3 -m relationships
python3 -m relationships examples/circle.json
python3 -m unittest discover -s tests -v
```

Open the generated HTML locally. Its controls select precomputed engine
results. Changing a setting starts a separate hypothetical situation. The
template in the package needs the build command above.

1. **Next step.** Leave both answers at Yes and change the conditions to
   Pressure reported. Then try End dialogue. Talking about a move never
   implies agreeing to move.
2. **Pairing.** Three friends have cyclic first choices. Inspect all four
   feasible arrangements, then reverse one preference.
3. **Observers.** Vary the second observer's evidence and the behavior
   recorded after an incentive is removed. Neither measurement can grant
   permission.

## Work with an existing relationship

No ranking or matching pool is required. Each dialogue is between two
participants in one context. A step can be as small as revisiting a hard
conversation. A mutually available step is an option, never an instruction.

```python
from relationships.choice import Scope, Signal
from relationships.dialogue import Round, review

step = "discuss a move"
s = Scope("marriage", step, "week-1")
offers = (
    Signal(s, "Ash", "Sky", "yes", free_to_decline=True, exit_available=True, pressure=False),
    Signal(s, "Sky", "Ash", "yes", free_to_decline=True, exit_available=True, pressure=False),
)
print(review("marriage", "Ash", "Sky", [
    Round("week-1", (step, "agree to move"), offers),
    Round("week-2", (step,)),  # no new offer, so hold
    Round("week-3", (), exits=("Sky",)),  # ends this dialogue
]))
```

Each signal applies only to its actor, peer, context, step and round. A
participant may pause, refuse or withdraw a step without giving reasons.
Within the supplied round, repeated yeses cannot erase a refusal, pause,
unknown signal or adverse condition. Either participant can end the entire
dialogue. Replay stops there. A new round needs fresh signals from both.

**Limit of the guarantee.** Imagine two worlds with identical recorded yeses.
In one, refusal is easy. In the other, someone faces a hidden penalty for
declining. A function of those records must give the same answer in both.
The gates use declared conditions. They cannot detect concealed pressure,
authenticate an agent's authorship or make an exit safe. A caller can omit
events, reuse identifiers or supply false reports. There is no persistent
revocation service, private messaging, or automatic follow-up.

## Explore introductions

[The example input](examples/circle.json) describes one context, proposed
step and round. Each participant supplies a strict ordering of acceptable
peers and a nonnegative capacity for this step. Zero opts out. Use disjoint
preference lists across two sides for classical stable marriage, or arbitrary
peer lists for friendship and collaboration. A capacity above one allows
multiple independent pairs. Group decisions and constraints across different
rounds or contexts are outside the model.

* Keep a pair only if each lists the other, both have capacity, and both
  explicitly express interest with freedom to decline, an available exit
  and pressure reported absent. Silence and unknown conditions never qualify.
* Enumerate subsets of at most 16 eligible edges, pruning capacity violations.
  A missing eligible pair blocks a graph if each endpoint has room or would
  prefer the other to at least one current neighbor. This assumes independent
  choices among partners and that every listed eligible peer beats an empty
  slot. No participant is required to fill their capacity.
* The include/exclude branches visit each feasible graph once. The leaf check
  inspects every absent eligible edge. The result contains all stable graphs
  without selecting a winner. With explanations enabled, each discarded
  graph has a blocking witness. The search and the full witness output can
  grow exponentially. The JSON field `stable: []` means no solution, while
  `stable: [[]]` means the empty graph is stable.

**Small exhaustive check.** Four labeled participants, one slot each, all
peers eligible. Each has six strict rankings, giving 6⁴ = 1,296 profiles.
The test compares the general search with a second implementation that only
examines the three complete pairings. Any incomplete graph here leaves two
people who would both prefer to pair up.

| Stable pairings per profile | Profiles |
| --- | ---: |
| None | 48 |
| One | 1,098 |
| Two | 150 |

These are exact counts under the stated assumptions. They estimate no
population frequency, happiness or likelihood of relationship success.

## Observe without scoring people

[Open Recursion imports and license](relationships/upstream/README.md)
are pinned to a specific revision. The matching and dialogue functions
receive no fingerprints, observer votes or self-reports.

* [FLOURISH](relationships/observatory.py) preserves a voluntary self-report
  alongside observations of viability, option access, endorsed progress,
  authorship, refusal and recovery. A discrepancy invites review. Use one
  check-in per subject, peer, step and time. A check-in never settles a
  disagreement on the subject's behalf.
* For each indicator the **observer dependence index** here is the fraction
  of comparable unordered observer pairs that disagree. Report the actual
  pairs and coverage. With fewer than two known readings the fraction is
  undefined. Agreement can reflect a shared blind spot. This is a local
  descriptive definition, with no claim of independent observers.
* The optional **cognitive fingerprint** is a trace of coded behavior across
  baseline, perturbation and release. A pinned [exam](relationships/exam.json)
  fixes the probes, labels and comparisons. The imported counterfactual
  auditor compares observations with those expectations. Persistent absence
  can match an invariance expectation. Inspect the raw labels. Missing
  evidence is unresolved. A digest detects file drift, and cannot establish
  preregistration, independence or honest reporting. Freeze the questions
  for a comparison while allowing every participant to change their mind.

## Reproduce the Java baseline

Use a JDK (tested with 21). Build from source. The historical `bin/` classes
belong to the original revision.

```sh
sh tests/java.sh
java -cp build Pro5_prasadd5
```

Choose L, then schools5.txt and students5.txt. Choose M, D and X to match,
display and compare. The tests cover both proposing sides on 5, 100, 1,000
and 2,000 students. The original schools10.txt duplicates students10.txt,
so that fixture is left untouched and excluded. Equal school scores now
break ties in input order. This deterministic convention can affect outcomes.
Rank regret here measures summed rank offsets per participant in the school
exercise only.

## Mutual Choice II · The Identifiability of Voluntary Attachment

Can the same public history reflect a genuine preference to stay and a
decision to stay only because departure is penalized? [The second study](Attachment.md)
gives matched counterexamples, an exact observer analysis and a separate
review of rescue and last-provider obligations. It leaves the original
choice gates intact.

```sh
python3 -m relationships.attachment_lab > Mutual-Choice-II.html
python3 -m relationships.attachment
python3 tests/verify_lean.py  # Lean 4.19.0 on PATH, standard library only
```
