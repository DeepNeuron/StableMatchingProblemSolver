# Mutual Choice X · The Co-Evolution of Meaning

Two collaborators have a name for “quiet.” They wonder whether it hides
two situations. In one, a question followed by a demonstration would
produce a response. In the other, the same sequence would leave things
quiet. Neither person can perform the whole sequence alone.

What would justify inventing two names? This chapter answers a narrow,
testable version with switches and lamps. The opening analogy gives no
grounds to interpret a person's silence or to probe them.

**Yes, a pair can learn a distinction that even the complete archive of
both agents' separate experiments cannot identify.** The resource in this
model is the ability to compose actions on the same evolving situation.
A single controller with both actions can do just as well.

## A distinction worth naming

[IX](Coupling.md) started from a complete table and known switch dynamics.
Here the transition maps are hidden. Each agent owns one action. They can
reset to any of the same labelled starts and see a binary cue at the end of
an experiment. The label permits alignment and repetition. It is never an
input feature for forming the categories.

In the linked world, A flips the low bit of an eight-state index, B flips
the next bit, and only state 0 lights the lamp. In the isolated twin, remove
the two edges incident on state 3, leaving their endpoints fixed for those
actions. The examiner knows the world. The learners receive only terminal cues.

| Experiment | Linked, start 3 | Linked, start 7 | Twin, start 3 | Twin, start 7 |
|---|---|---|---|---|
| Observe now | Off | Off | Off | Off |
| Any number of A actions | Off | Off | Off | Off |
| Any number of B actions | Off | Off | Off | Off |
| B then A | **On** | Off | Off | Off |

In the linked world B takes 3 to 1 and A takes 1 to 0. Starting at 7
gives 5 then 4. The new category means **dark now, reachable by this
handoff**. It makes a prediction that “dark” could not.

The two worlds have identical solo archives at **all eight starts**. Each
action is its own inverse in both worlds and agrees on the one-step cue.
Every repetition therefore reduces to zero or one step. In the isolated
world 3 and 7 agree under every joint action sequence. A classifier given
every aligned solo history in the world must give the same answer about this
pair in both worlds, so it must be wrong in at least one. This rules out
guaranteed identification even if the classifier can inspect all the start
names. An agent can still imagine a lucky hypothesis. Prior knowledge of
the hidden mechanism would change the question.

| World | A alone | B alone | Pooled categories | Joint categories | Reset trials | Primitive actions |
|---|---:|---:|---:|---:|---:|---:|
| Linked | 3 | 3 | 4 | **5** | 72 | 128 |
| Isolated twin | 3 | 3 | 4 | **4** | 56 | 80 |

The solo ceiling allows unlimited repetitions and free alignment. The last
two columns count the joint learner's full cost, including unproductive
checks. The matched single controller repeats the same queries at the same
cost. It ties the pair in both worlds. The simulator models separate control
of actions with a shared scheduling algorithm. It makes no claim about
which partner deserves creative credit.

## Exact criterion

A vocabulary is a partition of starts by what experiments can distinguish.
Let P identify starts with the same response to every A-only and B-only
word, including the empty word. Let J use every finite word over both
actions. J always preserves P. Mere pooling may already expand both agents'
vocabularies. X requires that J split at least one class of P.

**Joint gain occurs exactly when a single action can take two P-equivalent
starts to different P-classes.** If both actions preserve P, induction on
words preserves equality of the terminal cue. If one action breaks P, a
solo experiment can distinguish its two successors. That experiment must
use the other action at least once, since repeating the first action was
already covered by P.

This gives two distinct bounds.

* **Detection somewhere in the system.** One change of operator suffices
  for some pair. The second operator might need several repetitions.
* **Resolution of a specified pair.** There is no uniform depth bound.
  Take starts d and d+1, with d ≥ 2. A lowers a positive even counter by
  one and B lowers an odd one by one. Other actions do nothing. Only zero
  lights the lamp. Either action alone stalls after at most one decrement.
  Every word shorter than d leaves both dark. The alternating sequence
  starting with the parity of d separates them in exactly d turns. The
  theorem uses natural numbers, and the reachable subsystem through d+1
  is finite.

## How the agents learn

The [protocol](relationships/meaning.py) starts with one test, the current
cue. For every retained test, each operator proposes its own action as a
prefix. They run the resulting word from every aligned start and exchange
a column of terminal cues. Keep a test only when its column splits an
existing category. In the linked case A contributes a useful test and B
prefixes it to discover BA. Reversing proposal order discovers AB instead.

Every new test increases the class count. The queue empties after at most
n retained tests on n starts, including the initial observation. To see why
discarding a redundant test is safe, consider two starts still together at
termination. Each action prefixed to each retained test was checked. Thus
the successors agree on every retained test, including the current cue.
Induction gives agreement on every future word. Conversely, each split
has an actual distinguishing word. The result is exactly J.

Each observer compiles a local transition table from the retained columns
and their tested prefixes. They use different signature orderings and local
names. After disconnection, each model predicts the cue given a **known**
start and a hypothetical word. Neither model acquires the partner's actuator
or a way to recognize an unseen start.

The independent control checks all words of lengths 3–6 on all eight starts
in each world. Both local models and the matched operator matched all 1,920
answers per model. Some length-three words were used to test stability.
All 1,792 cases at lengths 4–6 across both worlds use longer words than
training. The dynamics and the set of starting situations remain fixed.

## What agreement can hide

The BRIDGE check from IX tests whether one system of labels determines
another on matched starts. X checks retention first, then both translation
directions, then whether the pool could already supply the result.

| Observation | Classification |
|---|---|
| An agent loses an old distinction, even if both now agree | Loss |
| Both retain their old distinctions but translation fails in some direction | Asymmetric |
| Both already had the final partition | Renaming |
| One agent already had the final partition | One-way transfer |
| Both expand, with every distinction already available in the pool | Pooling |
| Both expand beyond the pool and agree on the resulting partition | Joint gain |

These comparisons assume complete aligned domains. Reversing every cue
preserves the partition while reversing the predictions. Inspect the original
records and the readouts as well as the dictionary. Even perfect agreement
on all these observables leaves subjective meaning open.

The CYBERAN-style record contains a word and aligned terminal cues. The
scoped exchange checks both participants' current signals before every
atomic reset-and-run trial and again before releasing the result. Withdrawal
or missing evidence withholds the model. The simulator assumes a trusted
complete signal snapshot, unique trial and round identifiers, reliable
alignment, noiseless cues and valid resets. It cannot revoke earlier copies,
detect all pressure, or authorize action outside this trial. Real relationships
do not generally permit resets. This is a synthetic experiment.

## Independent attack

The [frozen design](relationships/meaning_exam.json) specifies all ordered
pairs of deterministic maps on n labelled starts and every binary cue,
including degenerate maps. One counter enumerates distinct observable
subsets by pulling tests back along the maps. Another propagates distinguishable
unordered pairs backwards from cue disagreements. Both methods compare
the actual pairs lost under pooling. The audit also checks the one-handoff
criterion on every system, and the observation-only learner through n = 3.

| Starts | Systems | Order independent | Gain among order independent | Gain among order dependent |
|---|---:|---:|---:|---:|
| 1 | 2 | 2 | 0 | 0 |
| 2 | 64 | 40 | 0 | 0 |
| 3 | 5,832 | 1,128 | 0 | 0 |
| 4 | 1,048,576 | 45,184 | 0 | 92,160 |

Both counts agreed across **1,054,474** systems. These are labelled
combinatorial counts. They give no prevalence estimate for human relationships.

### Follow-up theorem prompted by the audit

**Four starts are necessary and sufficient in general. Five are necessary
and sufficient if the actions commute.** The minimum-size result was derived
after examining the enumerated strata.

A gain witness needs two successor classes with the same current cue but
different solo futures. Some third class has a different cue, since gain
requires a nonconstant cue. At least one pooled class splits under joint
tests, so three pooled classes require at least four starts. The countdown
restricted to 0 through 3 attains this bound.

For commuting actions, take a witness consisting of one A followed by k
copies of B, swapping names if necessary. After the A, the two successors
have identical A histories and distinct B histories. Move A to the end.
After the k copies of B, the two successors have identical B histories
and distinct A histories. The two pairs of pooled classes can share at most
one endpoint. If they share none, there are at least four classes. If they
share one, all three classes have the same present cue, and a fourth must
supply a different cue. The split requires at least five starts.

For sharpness use two initially unset flags and a fifth, permanently dark
start. A sets the first flag, B the second. Both must be set for light.
The unset and permanently dark starts match on every solo history and
separate after either order of the two actions.

## Verification

[Lean](formal/Meaning.lean) proves the criterion, handoff bound, delay
family, archive obstruction, class lower bounds and sharp witnesses. The
count of starts follows from splitting a pooled class. The Python learner,
enumerators and consent simulation are tested separately. The
[comparison runner](tests/verify_meaning.py) evaluates Lean responses on
both twins, both minimum examples and delays 2 through 32, comparing 158
rows to the Python world and again to each detached model.

From the repository root with Python 3.10+ and Lean 4.19.0 (Std only) run

```sh
python3 -m relationships.meaning_audit
python3 -m unittest discover -s tests
python3 tests/verify_meaning.py
python3 -m relationships.meaning_lab > Mutual-Choice-X.html
```
