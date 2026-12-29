import Std

namespace Disclosure

inductive Move where
  | truth | pass | bluff
  deriving DecidableEq

open Move

structure Game where
  value : Int
  cost : Nat
  gain : Int
  harm : Nat

def pay (g : Game) (conditional : Bool) : Move → Move → Int
  | truth, truth => g.value - g.cost
  | truth, pass => if conditional then 0 else -(g.cost : Int)
  | truth, bluff => -(g.cost : Int) - g.harm
  | pass, _ => 0
  | bluff, truth => g.gain
  | bluff, _ => -1

def best (g : Game) (m : Bool) (own peer : Move) :=
  ∀ d, pay g m d peer ≤ pay g m own peer

def nash (a b : Game) (m : Bool) (x y : Move) :=
  best a m x y ∧ best b m y x

def margin (g : Game) := g.value - g.cost - max 0 g.gain

theorem best_truth (g : Game) (m : Bool) :
    best g m truth truth ↔ 0 ≤ margin g := by
  constructor
  · intro h
    have hp := h pass
    have hb := h bluff
    simp only [margin, pay] at *
    omega
  · intro h d
    cases d <;> simp only [margin, pay] at * <;> omega

theorem truthful_iff (a b : Game) (m : Bool) :
    nash a b m truth truth ↔ 0 ≤ margin a ∧ 0 ≤ margin b := by
  rw [nash, best_truth, best_truth]

theorem no_profitable_bluff (g : Game) (m : Bool) :
    (∀ peer, pay g m bluff peer ≤ max (pay g m truth peer) (pay g m pass peer)) ↔
    g.gain ≤ max (g.value - g.cost) 0 := by
  constructor
  · intro h
    exact h truth
  · intro h peer
    cases peer <;> simp only [pay] <;> omega

theorem no_cost_fix (g : Game) (m : Bool) (h : g.value < g.gain) :
    ¬ best g m truth truth := by
  rw [best_truth]
  unfold margin
  omega

theorem pass_best (g : Game) (m : Bool) : best g m pass pass := by
  intro d
  cases m <;> cases d <;> simp [pay]

theorem silence_survives (a b : Game) (m : Bool) : nash a b m pass pass :=
  ⟨pass_best a m, pass_best b m⟩

theorem silence_strict_direct (g : Game) (h : 0 < g.cost) (d : Move) (ne : d ≠ pass) :
    pay g false d pass < pay g false pass pass := by
  cases d <;> simp_all [pay]

theorem conditional_tie (g : Game) :
    pay g true truth pass = pay g true pass pass := rfl

/-- Changing the release rule affects only exposure to an unanswered message. -/
def expectedTruth (g : Game) (m : Bool) (t p f : Nat) :=
  t * pay g m truth truth + p * pay g m truth pass + f * pay g m truth bluff

theorem protection_delta (g : Game) (t p f : Nat) :
    expectedTruth g true t p f - expectedTruth g false t p f = (p : Int) * g.cost := by
  simp [expectedTruth, pay, Int.mul_neg]
  omega

#print axioms best_truth
#print axioms truthful_iff
#print axioms no_profitable_bluff
#print axioms no_cost_fix
#print axioms pass_best
#print axioms silence_survives
#print axioms silence_strict_direct
#print axioms conditional_tie
#print axioms protection_delta
end Disclosure

namespace Disclosure

/-- t,p,f are unnormalized integer weights. V is the truthful net return
    against truth, k the cost against a bluff, u against a pass, g the
    return to bluffing against truth. Passing pays zero. -/
def robust (V k u g : Int) :=
  ∀ t p f : Int, 0 ≤ t → 0 ≤ p → 0 ≤ f →
    g*t-p-f ≤ max 0 (V*t-u*p-k*f)

theorem robust_iff (V k u g : Int) (hk : 1 ≤ k) (hu : u ≤ k) :
    robust V k u g ↔ g ≤ 0 ∨ k*g ≤ V := by
  constructor
  · intro enough
    by_cases hg : g ≤ 0
    · exact Or.inl hg
    right
    apply Classical.byContradiction
    intro small
    have pos : 1 ≤ g*(k+1) := by
      have h := Int.mul_nonneg (show 0 ≤ g-1 by omega) (show 0 ≤ k+1 by omega)
      rw [Int.sub_mul, Int.one_mul] at h
      omega
    have bad := enough (k+1) 0 (g*(k+1)-1) (by omega) (by omega) (by omega)
    have bound := Int.mul_nonneg (show 0 ≤ k*g-V-1 by omega) (show 0 ≤ k+1 by omega)
    simp only [Int.sub_mul, Int.one_mul, Int.mul_assoc] at bound
    rw [Int.mul_zero, Int.mul_sub, Int.mul_one] at bad
    omega
  · intro h t p f ht hp hf
    rcases h with ng | large
    · have a := Int.mul_nonpos_of_nonpos_of_nonneg ng ht
      omega
    · by_cases hpos : g*t-p-f ≤ 0
      · omega
      have a := Int.mul_nonneg (show 0 ≤ V-k*g by omega) ht
      have b := Int.mul_nonneg (show 0 ≤ k-u by omega) hp
      have c := Int.mul_nonneg (show 0 ≤ k-1 by omega) (show 0 ≤ g*t-p-f by omega)
      simp only [Int.sub_mul, Int.one_mul, Int.mul_sub, Int.mul_assoc] at a b c
      omega

theorem mixed_trap :
    (4 : Int) ≤ max 5 0 ∧ ¬ robust 5 3 1 4 ∧ ¬ robust 5 3 0 4 := by
  rw [robust_iff _ _ _ _ (by decide) (by decide), robust_iff _ _ _ _ (by decide) (by decide)]
  decide

#print axioms robust_iff
#print axioms mixed_trap
end Disclosure

namespace Disclosure
open Move

/-- Instantiate the mixture result directly on the executable payoff table. -/
def weighted (g : Game) (m : Bool) (x : Move) (t p f : Int) :=
  pay g m x truth * t + pay g m x pass * p + pay g m x bluff * f

theorem table_robust_iff (g : Game) (m : Bool) (hh : 1 ≤ g.harm) :
    (∀ t p f : Int, 0 ≤ t → 0 ≤ p → 0 ≤ f →
      weighted g m bluff t p f ≤ max (weighted g m pass t p f) (weighted g m truth t p f)) ↔
    g.gain ≤ 0 ∨ ((g.cost : Int) + g.harm)*g.gain ≤ g.value - g.cost := by
  have h := robust_iff (g.value - g.cost) ((g.cost : Int) + g.harm)
    (if m then 0 else (g.cost : Int)) g.gain (by omega) (by split <;> omega)
  cases m <;> simpa [robust, weighted, pay, Int.sub_eq_add_neg, Int.add_mul, Int.neg_mul, Int.neg_add] using h

#print axioms table_robust_iff
end Disclosure
