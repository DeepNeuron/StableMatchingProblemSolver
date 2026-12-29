# Mutual Choice VIII · The Emergence of the Third Self

**Can two agents give each other a capability neither could exercise alone,
then leave with both the skill and control over its use?** In this finite
model, yes. The strongest control also succeeds. An informed substitute
can supply the same missing evidence. The gain comes from the exchange
of complementary information before measurement. The original partner
need never become indispensable.

[IV](Becoming.md) assumed a rule that synthesizes a new skill. Here the
skill must pass a prediction test with both workshops disconnected.
[VII](Reintegration.md) separated recall from use. Here each learner
must apply its own learned model to new inputs. The experiment assumes
a known family of laws and an existing ability to fit a line. It tests
whether each agent can now reliably solve its specific calibration problem.
It makes no claim about inventing the fitting algorithm or the emergence
of a new conscious entity.

## 1 · What each person brings

Ari and Noor have separate sensors with affine responses. Each knows their
own reading at input 1 and the index of the instrument in the **other**
workshop that can measure their missing reading at input 0. Each workshop
has four instruments. The two private indices, the two local readings
(2 or 3) and the eight binary instrument readings vary independently.

| Learner | Own reading at 1 | Partner supplies at 0 | Locally fitted rule | Answer at 4 |
| --- | ---: | ---: | --- | ---: |
| Ari | 3 | 1 | 2x + 1 | 9 |
| Noor | 2 | 0 | 2x | 8 |

Before the exchange, even unlimited inspection of their own workshop
leaves two possible readings at zero. These produce different answers
at input 2. The teacher knows the requested reading but lacks the
learner's observation at 1. The teacher cannot reliably answer the
learner's test either. Guessing correctly in a particular world remains
possible. The claim is a change in what can be guaranteed across worlds.

With y(1) = a and y(0) = b, the unique affine response is

**y(x) = (a − b)x + b.**

Each teacher supplies observations only. Each learner fits two coefficients.
The returned predictor contains no table, peer, network handle or test
answers. In the [audit](relationships/emergence_audit.py) both benches
disconnect before the evaluator checks x = 2, 3, 4, 5 with its own
ground truth. It separately checks preservation of x = 1. Test inputs
were specified in advance and never used to fit the line. This is
extrapolation under a known law. Discovery of the law remains open.

[Lean](formal/Emergence.lean) proves identification and generalization
for arbitrary integer affine models. The alternative y(x) + x(x − 1)
agrees at both training points and differs at every test input. Without
the family restriction, the guarantee disappears.

## 2 · Attack the attribution

Each row scores worlds where **both** learners answer **all** new inputs
correctly. The primary exchange permits singleton requests and one
reading per teacher. Comparisons count instrument probes, with no price
for communication, prior training, computation or fitting. There are
8 possible local inputs and 16 possible complementary tables per learner,
giving (8 × 16)² = 16,384 equally enumerated worlds.

| Method | Total probes | Successful worlds |
| --- | ---: | ---: |
| Best fixed pool, guessing allowed | 0 | 4,096 |
| Best fixed pool, guessing allowed | 2 | 6,400 |
| Reciprocal teaching, then disconnect | 2 | 16,384 |
| Central pool informed of both indices before measuring | 2 | 16,384 |
| Independent replacement teachers with equivalent instruments | 2 | 16,384 |
| Fixed pool with full tables | 8 | 16,384 |

The fixed pool chooses a subset on each side before seeing the requested
indices. It gets all local observations, indices and measured values
afterward. The audit enumerates every subset and counts the largest
correct answer class for each observable input. An independent test
counts the joint classes directly for each two-probe split. Instrument
labels are symmetric. Splitting the two probes evenly gives the best
fixed result.

With no request information, even branching on earlier readings cannot
guarantee success with fewer than four probes per table. Change an
unprobed entry on a path. Every observation on that path stays the same,
but a learner needing that entry has a different correct answer.
[Teaching.lean](formal/Teaching.lean) proves the path argument and a
matching strategy. The eight-probe bound sums the two independent
requirements. The 6,400 count concerns fixed subsets only.

The live relay control loses access on disconnection. The one-way control
leaves one learner without a model. A corrupted reading preserves the old
observation but fails the new challenges. The informed pool and substitutes
tie the exchange. There is no evidence here for special chemistry between
these particular agents. The new capability is real relative to the
specified starting information and accessible instruments.

## 3 · An information cost borne by both parties

A learner may want to conceal which instrument matters. The public request
protocol partitions the four ports into disjoint groups. The learner sends
the name of one group. The teacher sees that request, may adaptively probe
its workshop, and sends a single reply. The protocol is deterministic,
the teacher has no other table access and the learner has no extra side
information about the independent readings.

Suppose the same request could stand for k different ports. The teacher
must probe each of the k ports to guarantee success. Furthermore, every
reply that allows correct predictions for every member of this group
determines all k readings. To see why, hold the local observation fixed.
If two tables produced the same reply but differed at a port in the group,
a learner at that port would have to return two different predictions from
the same evidence. The lab's simple protocol sends the k readings and
keeps only the selected one in the final predictor.

This is a tradeoff. Hiding the learner's exact interest among more
possibilities raises the teacher's work and disclosure. Group size alone
gives no guarantee about real privacy, repeated interactions or prior
knowledge.

For n ports, ambiguity floor k, probe cap q and disclosure cap d, a
compatible partition exists exactly when some positive integer m satisfies

**m k ≤ n ≤ m min(q, d).**

Each group has at least k members and at most min(q, d). Conversely, a
total in that interval can be distributed among m such groups.
[Lean](formal/TeachingBudget.lean) proves both directions for group sizes.
The Python solver tries all 15 four-port partitions. Among 64 combinations
of limits from one through four, 27 work, 34 directly conflict and three
fail only because the groups cannot cover four ports. For instance, with
all limits set to three, a group of three leaves one port stranded.

## 4 · What sovereignty requires here

The [exchange](relationships/emergence.py) checks each direction against
the learner's minimum ambiguity and the teacher's own maximum effort and
disclosure. Every possible request in the layout must pass. The pair must
freely agree to the specific roles, partition and round. Either may decline.
The lab separates permission to exchange readings from permission to retain
the selected contribution. Missing or withdrawn permission stops the pair
before either instrument is probed.

**Retention is consequential.** As an additional check after the original
panel, Lean proves that at fixed a, b = 2a − y(2). Any representation
supporting exact prediction distinguishes the two possible contributions.
Deleting a message while keeping the exact skill cannot erase all
information about that contribution. The teacher remains free to leave
and refuse future help. A requirement for complete erasure of the selected
information would conflict with this particular skill. The model can
decline such an exchange up front. It does not solve later disputes over
deletion or create a right to retain another person's data.

The positive fixture assumes affirmative [MC V](Interdependence.md)
evidence for warning preservation, refusal, control, authorship and exit.
The post-exit check takes new evidence for each learner. An absent
safeguard defeats the sovereignty claim even if both predictions succeed.
Unknown evidence leaves the claim unresolved. [Dialogue exit](relationships/dialogue.py)
remains unilateral. The synthetic flags are assumptions, never inferred
from performance. The simulator has no external communication, real data
collection or mechanism for enforcing these conditions in the world.

## Reproduce

The [pinned design](relationships/emergence_exam.json) precedes the
implementation. Run from the repository root with Python 3.10+ and Lean
4.19.0 (Std only).

```sh
python3 -m relationships.emergence_lab > Mutual-Choice-VIII.html
python3 -m relationships.emergence_audit
python3 -m unittest discover -s tests
python3 tests/verify_emergence.py
```

The [cross-check](tests/verify_emergence.py) compares predicted vectors
in 16,384 reciprocal worlds, 960 public-group requests and 64 budget
cases. The [tests](tests/test_emergence.py) also search adaptive strategies,
check all group sizes, cut live access, exercise asymmetric limits and
challenge stale approvals, pressure, withdrawal and lost control.
