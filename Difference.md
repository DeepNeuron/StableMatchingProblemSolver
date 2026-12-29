# Mutual Choice XII · The Right to Remain Different

Imagine two collaborators. One prefers to learn by talking through an idea.
The other prefers a worked example. They learn to offer each other the
kind of practice each prefers. One becomes a better improviser, the other
a more deliberate planner. Both can still use their earlier methods.

**Can understanding and difference grow together?** Yes in the model below.
The stronger claim that better understanding causes greater freedom needs
an additional fact. Does the change in support actually give the recipient
more independently usable choices?

## Three measurements

[Chapter XI](Shared.md) asked which distinctions survive separation. Here
the object that must survive is a **whole policy**, a combination of choices
across a fixed set of activities. Count distinct executable combinations
after exit. Two names for the same actions count once.

| Axis | Measurement | What remains open |
|---|---|---|
| Conditional understanding | Each partner's correct format forecasts on a fixed panel, with coverage | Inner experience, motives and performance outside the test |
| Difference | Number of activities with different enacted approaches | Whether a difference is valuable, chosen or durable |
| Individuation | Strict inclusion of each person's independently executable policies, separately against yesterday and the matched control | Whether the person values every option or exercises it |

These are proxies. They do not measure an individual’s worth or enumerate
literal identities. We keep the directions separate. Lost coverage is
unknown. Chapter III's checks for refusal, exit, authorship, viability
and recovery still apply, and an adverse or missing check disqualifies a
strict positive result. Neither convergence nor divergence earns points
as a relationship outcome.

## 1 · A constructive trajectory

For any finite horizon n, freeze n activities, two formats and a stable
format preference per recipient and activity. In round t each participant
has seen one demonstration on each of the first t activities. A
demonstration shows the selected position in a pair of formats. The learner
undoes the displayed order, then predicts on the reversed presentation.
Answers to the test itself are withheld from the learner. This tests a
simple recoding rule. It is deliberately much easier than understanding
a person. The witness starts with all guesses wrong to exhibit a strict
increase at every round. The exhaustive controls include correct priors.

Each participant now offers one practice opportunity in the forecast
format. In the positive world, a correctly matched offer teaches a new
portable skill. The recipient can independently keep the original choice
or adopt the new approach. Both exercise their distinct alternatives on
the practiced activities. The forecasts concern the learning conditions.
They do not dictate whether the recipient exercises the new skill.

| Round out of 6 | A forecasts B | B forecasts A | Different choices | A's policies | B's policies |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 1 | 1 |
| 1 | 1 | 1 | 1 | 2 | 2 |
| 2 | 2 | 2 | 2 | 4 | 4 |
| 3 | 3 | 3 | 3 | 8 | 8 |
| 4 | 4 | 4 | 4 | 16 | 16 |
| 5 | 5 | 5 | 5 | 32 | 32 |
| 6 | 6 | 6 | 6 | 64 | 64 |

Every prior combination is retained by leaving the newest skill unused.
At t there are 2^t distinct combinations. The number added per round
doubles. The number of independent binary decisions grows linearly. The
acceleration in the first measure comes from **composability**. It says
nothing about accelerating psychological development. Each fixed panel
also saturates. This is an arbitrary finite construction.

A predictor can know exactly how someone would respond to a stated
condition and still have no guarantee of predicting which free branch
that person will actually take. Either branch remains available.

## 2 · Does understanding cause expansion?

The matched intervention changes only the model used to select the offer.
Both arms have the same activity, recipient, opportunity count, timing and
response-to-offer table. The frozen arm keeps its old guess. The updated
arm infers the preferred format. An equally informed substitute reproduces
the updated result. This isolates one mechanism for growth, with no claim
of partner uniqueness.

For each activity record whether offering format 0 or format 1 would yield
an independently usable skill. Allow all four binary response tables. A
corrected preference prediction can then help, hurt or do nothing. Someone
may enjoy discussing an example and acquire the usable skill only through
a different kind of practice.

Let G be the number of newly enabled skills and L the number lost. With
independent composition, the ratio of new to old menu sizes is 2^(G−L).
Strict inclusion requires **G > 0 and L = 0**. Two gains and a loss double
the count while removing an earlier choice. When effectiveness exactly
tracks the preference, correcting every forecast strictly expands the
menu iff at least one forecast was initially wrong. Apply the test to each
participant independently.

The [audit](relationships/difference_audit.py) compares the subset calculation
with direct enumeration of whole choices across 69,904 ordered panels of
one through four activities. The four-activity stratum gives the following.

| Result | All 65,536 panels | Of 61,440 with improved forecasts |
|---|---:|---:|
| Strict expansion | 17,680 | 17,680 |
| Same menu | 20,736 | 16,640 |
| Strict contraction | 17,680 | 17,680 |
| Gains and losses | 9,440 | 9,440 |

There are 16 local cases, of which two add a skill, two remove a skill
and twelve leave it unchanged. This explains the balanced counts. In
1,216 four-activity cases a larger menu hid a loss. No frequencies here
are estimates of prevalence in relationships.

### A follow-up control for projection

When the forecasts and both participants' answers use the **same binary
questions**, compare the predictor against copying its own answers. Let D
count disagreements, E forecast errors, C correct forecasts where the two
people differ and F mistakes where they agree. Then D − E = C − F. If
D rises and E falls on the same complete panel, the advantage over
imitation strictly increases. Do not combine the two different tasks
in the first experiment to calculate this statistic.

Even this advantage can be deceptive. A fixed predictor that always
answers “the opposite of me” scores exactly D correct. The other person
can change until the predictor reaches perfection without the predictor
learning anything. The lab lets you see the unchanged forecast row.
Compare frozen and updated predictors on identical targets before
attributing improvement to learning. This check was added after the
[frozen design](relationships/difference_exam.json).

## 3 · Which histories can we distinguish?

| Matched histories | Same visible evidence | Additional evidence that matters |
|---|---|---|
| Free convergence and forced assimilation | Increasing accuracy and the same increasingly similar actions | Can the person still keep an earlier approach, decline and leave? |
| Free divergence and fragmentation | Same predictions and enacted choices | Can old choices still be combined? B's count rises from 7 to 8 in the last step while a previously usable policy disappears. |
| Divergence and loss of contact | Same increasing distance | How much of the forecast panel is still observed? Accuracy on the remaining items cannot stand in for missing items. |
| Free divergence and a concealed veto | The entire public trajectory | Can every new suggestion be declined together while support continues? |
| A peer gate and resource scarcity | Public history and the same complete option menu | Would independent approval restore the option if resources were held fixed? |

The [examples](relationships/difference.py) illustrate mechanisms. They are
not diagnoses. Voluntary convergence retains all 64 policies. Loss of
contact is a missing-evidence control for estrangement. It cannot establish
emotional distance. An informed substitute can produce the same visible
trajectory and the same retained gains.

In the two barrier worlds, support for complete refusal requires both a
resource and permission. One world has the resource but withholds permission.
The other grants permission but lacks the resource. Independent approval
distinguishes these two mechanisms in the simulator. If both are missing,
that intervention alone remains inconclusive. A policy restriction does
not reveal why someone imposed it. Even an exhaustive menu cannot recover
an unobserved motive that has no further effect on the measured variables.

## 4 · A veto that hides from every smaller test

Represent a whole policy as n bits. A partial test fixes some choices
and asks if **any** complete option extends them. Different tests may
succeed through different completions. Consider a menu permitting every
combination except declining all n suggestions. Leave even one activity
unspecified and it can supply the required acceptance.

For six activities, **all 192 five-choice tests pass**. Every lower-order
test passes too. Only 63 of 64 whole policies are available. Across rounds
the order needed for detection increases even as the public predictions
improve. This is a structural blind spot. It makes no assertion about a
person's sophistication.

More generally, forbid a single partial assignment on a set K. A test
of all values on a set M detects it exactly when M covers K. If M omits
a member of K, flip that bit to obtain a permitted completion. If M covers
K, the forbidden values have no completion. For arbitrary menus, smaller
tests certify freedom only with a justified coverage condition, such as
every denial having a witness on a tested subset. The [Lean result](formal/Difference.lean)
makes that assumption explicit.

Across 65,808 nonempty menus on one to four activities, direct projection
and independent enumeration of forbidden assignments agree on the first
detectable order. Of 65,535 four-activity menus, 742 hide some restriction
from every proper projection. One menu is actually complete.

## 5 · Questions before reliance

The [review](relationships/difference_probe.py) treats an unknown response
as missing, checks for contradictions and surfaces a ruled-out or untested
whole policy. Review requires current scoped choices from both sides before
reading synthetic evidence. A predictive model grants no authority.

* **Possible assimilation.** “Which earlier approach would you like to keep
  available?” Retain a reversible route back even when nobody uses it today.
* **Possible fragmentation.** “Could we combine the new freedom with the
  older commitments that matter to you?” Check a fictional schedule or
  resource plan before relying on the combination.
* **Possible estrangement.** “Which parts of your life have I stopped
  asking about?” Leave space for a pass. Do not turn silence into a score.
* **Possible dependency.** “Would support continue if all these invitations
  were declined?” Prefer independent evidence of access. Never require
  someone to risk actual withdrawal or loss to prove the answer.

These are voluntary prompts. Keep evidence synthetic and private histories
out of the repository.

## Reproduce

Python 3.10+ and Lean 4.19.0 with Std only. The [runner](tests/verify_difference.py)
checks the formal file and compares 1,983 rows with Python, covering
trajectories, offers, barriers, hidden combinations and projection scores.
The proofs concern the model. The general Python implementation, safeguards
and UI receive separate executable checks.

```sh
python3 -m relationships.difference_audit
python3 -m unittest discover -s tests
python3 tests/verify_difference.py
python3 -m relationships.difference_lab > Mutual-Choice-XII.html
```
