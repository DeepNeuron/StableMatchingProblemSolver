# Mutual Choice XI · The Birth of a Shared World

**Can a pair express a concept that neither can express individually, even
with all the evidence?** Yes, for a precise meaning of expression. The pair
can maintain a predictive distinction in real time that neither can maintain
in one bit of working memory. Their ability to name or imagine the distinction
is a separate question.

The harder result concerns separation. Sharing the work of remembering can
leave one person without a distinction they need. In the smallest example
we can detect that risk **before** asking either participant for an answer,
exhibit the exact pair of situations at risk and compare repairs.

## 1 · Give everyone the evidence

[X](Meaning.md) studied access to experiments. Here the examiner uses X's
terminal-cue learner to build the complete predictive model. Both participants
may inspect the evidence, learn the rules and use arbitrary fixed tables.
Training and compilation are unrestricted. Every state denotes a distinct
profile of responses to future action sequences. Equivalent starts are merged.

During use, a known start initializes the registers once. After each public
action, each register updates from its own old bit and the action. A fixed
decoder reads the two current bits. There is no feedback from the decoder,
history, clock, readable start ID or external scratch space. The target is
the correct cue after **every finite sequence**, including the empty one.
Reopening a transcript, asking the examiner or using extra live memory changes
the resource budget. A single two-bit controller is a matched control.

Consider a square of four starts. A flips the column. B flips the row.
The light is on only at 0.

| Start | Row | Column | Diagonal | Light now |
|---|---:|---:|---:|---|
| 0 | 0 | 0 | 0 | On |
| 1 | 0 | 1 | 1 | Off |
| 2 | 1 | 0 | 1 | Off |
| 3 | 1 | 1 | 0 | Off |

For any two distinct starts, apply exactly the flips that take the first
to 0. The other stays dark. All four starts therefore require different
live codes. Even an arbitrary predictor of the future word given one
initial bit fails on some pair. The two coordinate bits succeed together.
Each agent could describe the whole square on paper.

## 2 · Leave room for other axes

An axis is a binary grouping of predictive states. The [compiler](relationships/shared.py)
enumerates the groupings modulo label inversion, without assigning meanings
to them. In this model we seek a fixed pair of encodings of the minimal
states. There is an exact test.

1. **Local update.** If two starts agree on an axis, applying the same
   action must leave their successors equal on that axis. Otherwise record
   the two starts and the action as a counterexample.
2. **Joint resolution.** Every pair of distinct predictive states must
   differ on at least one axis.

The first condition defines a local update function. The second defines
the joint readout. Induction proves correctness for all future words.
Conversely, maintaining these fixed axes requires the first condition and
exact prediction on minimal states requires the second. The theorem covers
state-based encodings. It leaves open more general protocols with auxiliary
or history-dependent encodings.

**Meta-ontology in this lab** means the family of viable ways to divide
the same predictive distinctions. On the square, the search finds row,
column and a third axis, the diagonal, which tracks whether the coordinates
differ. Either action flips that third bit. Any two different axes suffice.
Six ordered assignments survive. Requiring A to distinguish 0 from 1 on
their own leaves four. A new preference or counterexample can narrow the
family. Preserve multiple candidates when the evidence permits them.

BRIDGE compares the partitions on aligned starts. The CYBERAN-style word
and terminal-cue records from X supply the learning evidence. Local names,
felt meanings and permission to act remain separate. Put differently, the
experiment identifies which distinctions work under which actions.

### Attack the total-memory explanation

Replace both actions with the same tick around a four-cycle. Both games
have four distinct predictive states. The central two-bit controller can
track either one. Every deterministic unary Boolean update satisfies
f³ = f. After three identical ticks each independent register must have
the value it had after one. The cycle can give opposite lights at these
times. This obstruction even covers arbitrary initial encodings.

Sending the **previous** low bit to the high register each tick restores
the counter. The low bit flips and the high bit flips exactly on a carry.
This is a channel with an explicit cost. Zero communication fails and
one bit per tick suffices. We make no claim of minimum average message
rate. Five distinct profiles break even the two-bit central budget.

## 3 · The independence problem

Before choosing an axis, ask separately **“If the shared tool disappeared,
which two situations would you still need to tell apart?”** A requirement is
a binary distinction on the known starts. BRIDGE checks whether the retained
local bit can decode it. A failure returns a particular pair with the same
retained label but opposite required labels. This is a prospective warning,
with no need to wait for an actual separation.

A nonconstant binary requirement uses up a one-bit register if it must be
independently recoverable. If both agents must recover the same such
requirement, both bits collapse every pair that the requirement merges.
That contradicts joint resolution whenever there is such a distinct pair.
This is a hard limit even if both sincerely want to help.

The [exit planner](relationships/shared_exit.py) starts with two possible
needs per person, row or column. Unknown leaves both possible, including
the possibility that their needs coincide. The code can also consider
diagonal requests. The following sharp counts concern the two-coordinate
game with available voluntary answers, verified portable storage and
default cost limits.

| Evidence before assignment | Minimum additional bits for a guarantee |
|---|---:|
| Neither need known, no questions | 2 |
| One person's need known, other unknown | 1 |
| Both known and different | 0 |
| Both known and identical | 1 |

For example, ask A whether starts 0 and 1 must remain distinguishable
offline. Within the two-coordinate menu, yes selects column and no selects
row. Give that axis to A and the complementary one to B. An independently
controlled supplemental bit allows B to recover either coordinate. The
inverse protocol works if B volunteers instead. Without an answer or a
prior fact, either person's assigned bit could be the wrong one. If
diagonal is possible, one answer may leave multiple hypotheses. Never
infer a unique need outside the stated menu.

A supplemental bit is a **separately provisioned and independently updated**
copy of the missing coordinate, accessible without further contact. The
additional capacity enables full recovery for its holder and may therefore
reveal more than necessary. Treat permission to maintain it, privacy,
continued operation and actual independent control as conditions to verify.
A revocable service run by the person leaving fails the fallback test.
No data is copied by the planner.

### Protect each participant before optimizing

* Keep all evidence-consistent worlds. Do not delete a possibility without
  a fact or answer. A missing answer gives no information. Empty or
  contradictory evidence cannot certify a plan.
* Check each person's exit requirement in every surviving world. A gain
  to one cannot cancel the other's loss. Track prior costs, separate caps
  and the maximum allowed cost difference after each question and at the
  final assignment. One question costs its respondent 1, a supplemental
  bit costs its holder 2, default caps are 3 each and the gap limit is 2.
  These are synthetic units with an assumed common scale.
* Reject frames calling for avoidable copies before checking equality.
  The first implementation could choose a worse representation so both
  people paid 2 when only one needed a copy. The regression test now
  requires a pause under a zero-gap constraint in that case.
* Search informative comparisons up to the allowed horizon. Both yes
  and no branches must work. At each choice prefer a smaller worst
  individual burden, then worst total burden, then depth. This is a
  recursive local tie-break, with no global optimality claim. Review a
  refusal or an unknown answer afresh with the original possibilities.
  A refusal can leave the exercise in the sandbox.
* When no plan works, distinguish worlds that fail even with full
  information from uncertainty about which plan fits. Show minimal
  increases in hypothetical tools or optional questions, holding limits
  and willingness fixed. Extra questions cannot repair a genuine
  capacity deficit.

Planning grants no authority. Review requires current reciprocal signals
for the trial, round, possible worlds, costs and proposal. A veto blocks
the review. A new answer, expenditure or round requires fresh review.
The code assumes trustworthy current signals. It performs no monitoring,
invitation, disclosure or intervention. It cannot guarantee safety against
unlisted harms, inaccurate reports or coercion. The forecast describes
possibilities and counterexamples, without estimating real-world odds.

## 4 · Play without making agreement the goal

Use invented situations. Let each person pass, name an axis, challenge
one or choose a new example. Three questions connect this to relationships.

| Question someone could ask | Fact that would change the model | Reversible next step |
|---|---|---|
| “Are there two kinds of quiet we keep treating as the same?” | Wanting time to think and wanting a conversation to end call for different responses. | Leave both interpretations open and invite a preference without assuming consent. |
| “Who does the extra work when we misunderstand each other?” | Switching roles reveals that one person does all the translating. | Shorten the exercise, rotate a voluntary role or stop. |
| “What would remain available if I were unreachable tomorrow?” | A supposedly independent resource still requires the other person's approval. | Test with a fictional record and mark the fallback unverified until independent access works. |

The offline lab includes additional prompts. It collects no personal answers.

## 5 · Reproduce and challenge

The [design](relationships/shared_exam.json) was committed before the
implementation. The [audit](relationships/shared_audit.py) exhausts all
ordered pairs of deterministic maps and all binary cues on four labelled
starts. A second construction enumerates every pair of unary updates per
action under all 24 bijections of four codes. Its full-capacity counts agree
with the partition test after removing the four polarity variants.

| Predictive classes | Labelled systems | With an exact autonomous pair |
|---:|---:|---:|
| 1 | 131,072 | 131,072 |
| 2 | 124,928 | 124,928 |
| 3 | 205,824 | 28,320 |
| 4 | 586,752 | 1,968 |

Of the 1,968 full-capacity successes, 1,920 allow two ordered assignments
and 48 allow six. These are counts under a labelling convention, with no
population interpretation.

For exit protection, an independent search over raw codebooks, decoders
and question branches agreed on feasibility for all 135 combinations of
15 nonempty information sets, three copy limits and three question limits
under default burdens. With one copy, 8 of 15 information sets admit a
fixed plan and all 15 admit one with a voluntary question available.

[Lean](formal/Shared.lean) covers the encoding criterion, capacity examples,
cycle obstruction and repair, common exit impossibility, coordinate game
and branching rule. The finite counts, ranking rule, general planner, user
interface and consent checks are executable tests. The [comparison runner](tests/verify_shared.py)
checks 1,020 action rows and 32 exit rows. From the repository root with
Python 3.10+ and Lean 4.19.0 (Std only) run

```sh
python3 -m relationships.shared_audit
python3 -m unittest discover -s tests
python3 tests/verify_shared.py
python3 -m relationships.shared_lab > Mutual-Choice-XI.html
```
