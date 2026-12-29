import Std

namespace Desire

/-- Positive scores favor staying. No cost of departure remains. -/
structure Past where
  initial : Int
  organic : Int
  exposed : Bool
  response : Int

def without (w : Past) := w.initial + w.organic
def current (w : Past) := without w + if w.exposed then w.response else 0
def shaped (w : Past) : Bool := current w != without w
def prefers (m : Int) : Bool := decide (0 < m)
def flipped (w : Past) : Bool := prefers (current w) != prefers (without w)

def learned : Past := ⟨-1, 2, false, 0⟩
def inert : Past := ⟨-1, 2, true, 0⟩
def induced : Past := ⟨-1, 0, true, 2⟩
def reinforced : Past := ⟨1, 0, true, 2⟩

theorem three_pasts :
    learned.initial = induced.initial ∧ current learned = current induced ∧
    learned.exposed ≠ induced.exposed ∧
    inert.initial = induced.initial ∧ current inert = current induced ∧
    inert.exposed = induced.exposed ∧ shaped inert ≠ shaped induced ∧
    flipped inert ≠ flipped induced ∧
    shaped reinforced = true ∧ flipped reinforced = false := by decide

/-- An observer can select the next query using the entire transcript.
    The common post-release dynamics can also change state after each query.
    A seed, if used, is held fixed inside ask and step. -/
def probe {Q O : Type} (ask : List O → Q) (step : Int → Q → O × Int)
    (history : List O) (state : Int) : Nat → List O
  | 0 => history
  | k+1 =>
    let next := step state (ask history)
    probe ask step (next.1 :: history) next.2 k

theorem no_adaptive_decoder {Q O : Type} (ask : List O → Q)
    (step : Int → Q → O × Int) (depth : Nat) (decode : Int → Bool → List O → Bool) :
    ¬ ∀ w : Past, decode w.initial w.exposed (probe ask step [] (current w) depth) = flipped w := by
  intro correct
  have h := (correct inert).symm.trans (correct induced)
  exact (by decide : flipped inert ≠ flipped induced) h

/-- Necessary and sufficient for a flip classifier on an arbitrary domain
    given the current score. The missing bit is the counterfactual sign. -/
def knows {W O : Type} (obs : W → O) (target : W → Bool) :=
  ∀ x y, obs x = obs y → target x = target y

theorem flip_iff {W O : Type} (world : W → Past) (obs : W → O)
    (visible : knows obs (fun x => prefers (current (world x)))) :
    knows obs (fun x => flipped (world x)) ↔
    knows obs (fun x => prefers (without (world x))) := by
  simp only [knows] at *
  constructor
  · intro h x y eq
    have hx := h x y eq
    unfold flipped at hx
    rw [visible x y eq] at hx
    cases e : prefers (current (world y)) <;> rw [e] at hx <;> simpa using hx
  · intro h x y eq
    unfold flipped
    rw [visible x y eq, h x y eq]

/-- With n matched units and marginal event counts a and b, k is their
    intersection. The four cells are a constructive witness to sharpness. -/
def table (n a b k : Nat) :=
  ∃ onlyA onlyB neither : Nat,
    a = k + onlyA ∧ b = k + onlyB ∧ n = k + onlyA + onlyB + neither

theorem sharp_bounds (n a b k : Nat) :
    table n a b k ↔ a+b-n ≤ k ∧ k ≤ min a b := by
  constructor
  · rintro ⟨x,y,z,ha,hb,hn⟩
    omega
  · intro h
    exact ⟨a-k, b-k, n+k-a-b, by omega, by omega, by omega⟩

theorem same_marginals : table 100 50 50 0 ∧ table 100 50 50 50 := by
  rw [sharp_bounds, sharp_bounds]
  decide

/-- Negative control. A retained, trustworthy provenance signal violates
    the common-state assumption and separates the particular pair. -/
theorem extra_trace :
    (current inert, inert.response) ≠ (current induced, induced.response) := by decide

#print axioms three_pasts
#print axioms no_adaptive_decoder
#print axioms flip_iff
#print axioms sharp_bounds
#print axioms same_marginals
#print axioms extra_trace
end Desire
