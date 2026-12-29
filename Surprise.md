# Mutual Choice XIII · The Freedom to Surprise

Two collaborators keep time open for an optional creative session. Each can
join or spend the day alone. Early on, “they’ll probably stay home” is a
good guess almost every time. Later, each understands exactly how the other
weighs the decision. Neither knows which priority matters most **today**.

Can both become harder to predict without putting either person's other
commitments at risk? **Yes, in this model.** The result needs two changes.
Each learns about the other, and the mix of priorities changes independently.
Whether anyone is free to act on those priorities needs separate evidence.

[XII](Difference.md) asked whether two people can grow more different.
Here the repertoire stays binary. We measure understanding and predictability
on the **same next action**. The [frozen design](relationships/surprise_exam.json)
sets out the comparisons and attacks.

## What improves when the guesses get worse?

Let $p$ be the chance of joining in one context and $q$ the observer's
estimate. The examiner knows $p$ in this synthetic world. For a binary
outcome $Y$, expected squared forecast error (Brier loss) splits exactly.

$$
\mathbb E[(Y-q)^2] = p(1-p) + (p-q)^2.
$$

The first term is the uncertainty left for someone who knows the odds but
cannot see today's priority. The second is avoidable error, or regret. We
use falling regret as a narrow measure of understanding. The best possible
single guess succeeds with probability $\max(p,1-p)$. We also score the
observer's own guess, choosing zero at ties.

For example, suppose the chance of joining used to be 3/16. You thought
it was 2/16. Guessing “alone” succeeded 13 times in 16 on average. Now
the chance is 12/16 and you know it exactly. Guessing “join” succeeds
only 12 times in 16. **You even learned when to reverse your prediction.**

There is a hard limit to this explanation. Split the same population into
cells with outcome counts $(a_i,b_i)$ by giving the observer another signal.
An optimal predictor can always ignore it.

$$
\sum_i \max(a_i,b_i) \geq \max\left(\sum_i a_i,\sum_i b_i\right).
$$

Additional information alone cannot lower this ceiling in expectation.
In our construction the underlying distribution changes. We make no causal
claim that understanding someone makes them more spontaneous.

## Change one context at a time

Both directions have six equally weighted contexts. Each person has a fixed
bit $b$ per context. The example uses opposite keys with three ones each.
A fresh private priority in modes 0 through 3 gives the responses
$[0,1,b,b]$. The observer knows this family and the mode weights.
Until a demonstration, the observer gives each possible bit equal weight.

At each step we can independently switch on two changes in one more context.

- **Learning.** A voluntary mode-2 example reveals the bit. Test the rule on
  mode 3 without giving the observer the test answer. The equality of these
  two responses is a structural assumption. Missing examples receive no
  credit and no grade. Coverage goes from zero to six, ending at 6/6 correct.
- **Variation.** Change mode weights from $(13,1,1,1)/16$ to $(4,4,4,4)/16$.
  The chance of joining changes from 1/16 to 4/16 for bit zero and from
  3/16 to 12/16 for bit one. Without demonstrations the forecasts are
  2/16 and 8/16 respectively for the two weight schedules.

The endpoint means below hold separately for A forecasting B and B forecasting A.

| Changes | Regret | Uncertainty | Brier loss | Guess succeeds | Best possible |
|---|---:|---:|---:|---:|---:|
| Neither | 1/256 | 27/256 | 7/64 | 87.5% | 87.5% |
| Learning only | 0 | 27/256 | 27/256 | 87.5% | 87.5% |
| Variation only | 1/16 | 3/16 | 1/4 | 50% | 75% |
| Both | 0 | 3/16 | 3/16 | 75% | 75% |

With both changes, regret, actual guess success and optimal guess success
fall strictly at **every** step. Total Brier loss rises. To see what the
learning buys, compare the last two rows in the same varied world. Learning
cuts Brier loss from 1/4 to 3/16 and recovers 25 percentage points of accuracy.

## Can the same surprise hide a loss of agency?

Hold the context and key fixed. Construct three mechanisms with identical
public action probabilities. In the second column the observer also knows
the key and sees the private priority. The last column is a simulator
intervention in which the participant requests the opposite of the usual
priority-based response.

| Mechanism | Best guess with priority visible | What happens to the request? |
|---|---|---|
| Participant follows their own rule | Always correct | Honored |
| Independent coin with the same odds | No improvement | Ignored, may coincide by chance |
| External controller enforcing the rule | Always correct | Blocked |

Even the joint distribution of priority and action is identical for the
first and third mechanisms before intervention. No decoder of those
observations can certify control. The override separates these two specified
models under trusted simulator semantics. It cannot diagnose a person's
motives or justify engineering a real refusal to see what happens.

The [scoped demonstration](relationships/surprise.py) requires current mutual
interest for that specific example before reading it. The [assessment](relationships/surprise_reserve.py)
needs separate evidence for each person's authorship, refusal, independent
exit and preserved commitments, as well as a safe reserve. Unknown evidence
leaves the claim unresolved unless a known failure already rules it out.
The simulator supplies these inputs. Accuracy cannot supply them.

## What makes the surprise affordable?

Start each participant with a full reserve $C$ and no previous joint session.
Each round recovers two units and costs one for choosing to join. Starting a
joint session costs an additional personal $k$ whenever both join after a
round without joint activity, including the initial start. Cap the **net**
balance at $C$ and check it at the end of each round. A negative balance
means a protected commitment has been put at risk.

For nonnegative integer parameters, all finite sequences keep both balances
nonnegative **if and only if each person separately satisfies**

$$
k \le 2 \quad\text{and}\quad C \ge \max(0,k-1).
$$

When the condition holds, the balance is full outside a joint session and
at most $\max(0,k-1)$ below full during one. A first start defeats a buffer
that is too small. For $k>2$, alternate joint rounds with rounds when only
the person under examination joins. Each pair drains $k-2$ units. No finite
initial cushion fixes that recurring deficit.

**A failure that a six-round trial misses.** Give each person four units.
A pays two to start and B pays three. Alternate both joining and B alone,
ending on the fourth joint start. B's balances, including the initial four,
are $4,2,3,1,2,0,1,-1$. A stays safe. Reducing B's startup burden to two
protects every path while leaving both actions available throughout.

A follow-up proof sharpens this example. For $k=3$ and positive $C$, the
earliest possible breach is round $2C-1$. Take twice the balance, add three
if currently joint, then cap the result at $2C$. This quantity starts at
$2C$ and falls by at most one per round. A negative balance forces it
to be at most one. The alternating
path attains the bound. This is a guarantee about a specified resource
floor. Emotional stability and the real cost of a change remain open questions.

## Try to break it

- [Lean](formal/Surprise.lean) checks the loss identity on the sixteenths
  grid, the information inequality for arbitrary finite count tables, the
  forecast construction for both bits, the control obstruction and the
  reserve theorems for arbitrary finite paths.
- [Exact enumeration](relationships/surprise_audit.py) checks all 83,521
  ordered transitions between grid pairs $(p,q)$. In 20,560, regret and the
  optimal hit rate both fall. The observer's own hit rate also falls in
  4,908. Among the 20,560, raw loss improves in 15,484, ties in 380 and
  worsens in 4,696. These are counts on a chosen grid, with no prevalence
  interpretation.
- All 64 six-bit keys pass all six steps. Breadth-first search independently
  checks the boundary and shortest failures for capacities 0–8 and startup
  costs 0–6. Exactly 26 of 63 settings protect every path.
- [Cross-checks](tests/verify_surprise.py) compare 2,825 Lean and Python
  rows covering scores, forecasts, overrides and reserve transitions.

Run from the repository root with Python 3.10+ and Lean 4.19.0 (Std only).

```sh
python3 -m unittest discover -s tests
python3 -m relationships.surprise_audit
python3 tests/verify_surprise.py
python3 -m relationships.surprise_lab > Mutual-Choice-XIII.html
```

Open the generated file locally. Start by switching off learning. Then
restore it, keep the odds fixed and switch who controls the choice.
Finally, vary just one person's startup cost. Which facts could you have
learned from the guesses alone?
