# Mutual Choice XIV · The Generativity of Being Understood

Suppose I know a single move. You notice what I can already do and offer
one more. You leave. I put those two moves together in a way you never
showed me. **Did your understanding make it more likely that I would
surprise myself?**

Yes, under one specified intervention. In a six-tile puzzle, changing the
teacher's model triples the learner's chance of independently solving a
random challenge. This holds even when the learner knows the teaching
strategy and forecasts their chances accurately.

The qualification matters. An observer seeing the lesson and the success
cannot tell whether the teacher's understanding caused either one. And a
policy that improves the average can remove a particular opportunity.
We found a way to preserve it.

## A discovery you can replay

Place P L A N E T clockwise on a ring. You know how to swap positions
1 and 2. The partner teaches only the swap of 2 and 3. The partner leaves
before you search for a program. Can you exchange 1 and 3, leaving the
other four letters where they were?

| Move | Board in clockwise order |
|---|---|
| Start | P L A N E T |
| Your original swap | L P A N E T |
| The new swap | L A P N E T |
| Your original swap | A L P N E T |

The middle tile comes home. Neither primitive alone can do this. The same
three instructions work for **all 720 arrangements** of the six labels.
The learner already knows how to search. It acquires a new executable
combination within a known language. We make no claim that the teacher
could never have invented it or that the learner has conscious experiences.

[XIII](Surprise.md) measured surprise from a partner's perspective. Here
the **learner** forecasts its own future performance before any lesson.
We call a successful transfer unexpected when that forecast was at most
one third. The cutoff is a convention fixed in the
[primary experiment](relationships/generativity_exam.json). A probability
is a model of expectation. The experiment does not measure felt astonishment.

## Intervene on the teacher's model

Use indices 0 through 5 modulo six in the code. Edge $i$ exchanges $i$ and
$i+1$. The learner starts with one edge $i$. The model $m$ predicts which
swap that learner would make on a relabeled board. One voluntarily shown
example on distinct labels identifies it exactly. The learner can decline
the lesson and retain the original move.

For consenting synthetic participants, hold the initial library, teaching
policy, one-lesson budget and three-move search limit fixed. Change only the
model supplied to that policy. The teacher offers edge $m+1$. In the lottery
arm $m$ is uniform and independent of $i$. In the informed arm $m=i$.
Both arms can receive the same demonstration before model replacement.
Neither teacher sees the later challenge. With uniform types, every edge
is offered equally often in both arms.

The only causal path from the model into the learner runs through the
offered move. An equally informed substitute giving the same lesson
achieves exactly the same result. The model contains no reward for
approval, emotional bond or correct guesses.

### First test · Can you invent any new distance-two exchange?

A useful lesson must share exactly one endpoint with the original move.
Two of the six offers do. Repeating a move adds nothing. With disjoint
moves a tile stays trapped within its original pair or stays put, even
for arbitrarily long programs. The [Lean proof](formal/Generativity.lean)
establishes both directions. The [learner](relationships/generativity.py)
finds the sequence by enumerating programs without using this criterion.

| Offer policy | A succeeds | B succeeds | Both succeed |
|---|---:|---:|---:|
| Independent lottery | 1/3 | 1/3 | 1/9 |
| Independent lotteries excluding repeats | 2/5 | 2/5 | 4/25 |
| Accurate model, teach clockwise | 1 | 1 | 1 |

The first and third rows pair all 1,296 combinations of the two initial
edges and two independent lottery draws. Each participant is graded
separately. The middle row follows by removing the duplicate offer for
each learner. It gives the lottery an extra filter that already knows
which edge to exclude.

**The first test has a weakness.** A learner expecting the lottery
forecasts 1/3. With that forecast frozen, the new policy produces more
unexpected successes. Once the learner understands the informed policy,
it can predict success with certainty. The skill remains, the surprise
disappears. Simply lowering a reported forecast could also manufacture
more apparent surprise. A missing forecast stays unknown.

## Second test · Can accurate self-forecasts survive the effect?

We [specified this follow-up](relationships/generativity_followup.json)
after seeing the first result. Announce the policy before the learner
forecasts. After the lesson and departure, draw **one named** distance-two
exchange uniformly and independently. The learner must now solve that
particular challenge. A successful pair of moves can solve only one of
the six targets.

For each initial move, pair six lottery seeds with six challenges.
The informed policy ignores the seed. Every miss counts.

| Policy known to the learner | Forecast | Solved | Gained vs lottery | Lost vs lottery |
|---|---:|---:|---:|---:|
| Lottery | 1/18 | 2/36 | — | — |
| Teach clockwise | 1/6 | 6/36 | 5 | 1 |
| Keep useful offers, added after the audit | 1/6 | 6/36 | 4 | 0 |

The effect on success is $1/6-1/18=1/9$, or **11.11 percentage points**.
These forecasts are derived from the known mechanisms and exactly calibrated
within every starting type and policy. Both are below the frozen threshold.
The low-probability event becomes more frequent, while an individual win
is **less** surprising by probability. The source of remaining uncertainty
is the future assignment and, in the lottery arm, the lesson. Reveal both
in advance and this ideal learner could calculate the outcome. Nothing
here establishes enduring surprise about an already known, fixed task.

### The lost opportunity and its repair

In the lab, start with positions 1 and 2. A lottery lesson of 6 and 1
would let you exchange 6 and 2. Always teaching 2 and 3 removes that
possibility. The higher average hides the loss.

Keep the original lottery draw whenever it teaches either useful neighbor.
Send two of the four remaining draws to each neighbor, using only the
learner's edge and the draw. This changes the policy, so we report the
repair separately from the model intervention. It still costs one lesson.

Lean proves preservation **for every matched draw and challenge**. For
each fixed target the repair succeeds on exactly three times as many seeds
as the lottery. Both have zero success on four targets. With uniform seeds
the factor of three persists for any independent distribution of challenges,
including distributions where the absolute gain is zero. Pointwise
preservation survives even when the distribution changes. The result
compares to the lottery, with no guarantee of preserving every success
of the always-clockwise policy.

## What does the partner actually need to understand?

- **Exact identification is excessive.** A teacher with just four possible
  offers can cover all six learner types if it can assign each type to a
  suitable offer. Three cover at most five. The maximum coverage for menus
  of sizes 0 through 6 is 0, 2, 4, 5, 6, 6, 6. This bounds the number of
  different messages needed under a fixed decoder. It says nothing about
  the cost of learning which message to send.
- **Model accuracy can point the wrong way.** Predicting $i+4$ is always
  wrong and always teaches the useful counterclockwise neighbor. A different
  balanced assignment gets one type right and helps only that type. We
  checked all 720 permutations. The first model still carries information
  about the learner. A systematically reversible error differs from ignorance.
- **Observation cannot settle causation.** An external scheduler could
  already route each learner to the clockwise lesson. At accurate forecasts,
  both mechanisms have identical predictions, offers and outcomes. Replacing
  the model with a lottery cuts success to 1/3 only when the model actually
  selects the lesson. Lean rules out a decoder from the shared observations.
- **New skill and agency are separate.** A pressured learner can pass the
  puzzle. A borrowed move can work during assistance and vanish on exit.
  The synthetic checks require free choice, independent retention and
  preservation of old options. The scoped helper checks current bilateral
  permission separately for observation and a specific offer. The simulated
  trials assume their stated inputs. They cannot establish real consent,
  authorship or welfare.

## Reproduce the results

Run from the repository root with Python 3.10+ and Lean 4.19.0 (Std only).

```sh
python3 -m relationships.generativity_lab > Mutual-Choice-XIV.html
python3 -m relationships.generativity_audit
python3 tests/verify_generativity.py
python3 -m unittest discover -s tests
```

Open the generated file locally. In **Test the odds**, inspect the orange
square and switch to **Keep useful offers**. The same draw becomes a win
in both arms.

The [audit](relationships/generativity_audit.py) independently explores
the full graph of tile destinations until no new state appears. It checks
8,640 primary transfer cases across the twelve successful ordered pairs.
The [cross-check](tests/verify_generativity.py) compares 1,260 Lean and
Python rows including all short programs, lessons, forecasts and named
challenges. These checks establish properties of the specified puzzle.
Applying them to people would require independent evidence for the prior,
the learner's actual constraints and the value of the resulting options.
