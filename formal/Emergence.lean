import Std

namespace Emergence

/-- A local model contains two integers, the slope and the intercept. -/
structure Model where
  slope : Int
  intercept : Int
  deriving DecidableEq

def predict (m : Model) (x : Int) := m.slope*x + m.intercept
def fit (one zero : Int) : Model := ⟨one-zero, zero⟩

theorem interpolate (one zero : Int) :
    predict (fit one zero) 0 = zero ∧ predict (fit one zero) 1 = one := by
  simp [predict, fit]

theorem identify (m : Model) : fit (predict m 1) (predict m 0) = m := by
  cases m
  simp [fit, predict]

theorem generalizes (m : Model) (x : Int) :
    predict (fit (predict m 1) (predict m 0)) x = predict m x := by
  rw [identify]

/-- Both recipients can apply their own fit at arbitrary inputs after separation. -/
theorem reciprocal (a b : Model) (x y : Int) :
    let left := fit (predict a 1) (predict a 0)
    let right := fit (predict b 1) (predict b 0)
    predict left x = predict a x ∧ predict right y = predict b y ∧
    predict left 1 = predict a 1 ∧ predict right 1 = predict b 1 := by
  simp [identify]

theorem probe_two (one zero : Int) :
    predict (fit one zero) 2 = 2*one - zero := by
  simp only [predict,fit]
  omega

/-- The same own-side input survives arbitrary local computation. -/
theorem learner_alone (one : Int) (answer : Int) :
    ¬ ∀ bit : Bool, answer = predict (fit one bit.toNat) 2 := by
  intro h
  have a := h false
  have b := h true
  simp [probe_two] at a b
  omega

theorem teacher_alone (zero answer : Int) :
    ¬ (answer = predict (fit 2 zero) 2 ∧ answer = predict (fit 3 zero) 2) := by
  simp only [probe_two]
  omega

/-- A misspecified law is invisible at both observations. -/
def alternative (m : Model) (x : Int) := predict m x + x*(x-1)

theorem family_matters (m : Model) :
    alternative m 0 = predict m 0 ∧ alternative m 1 = predict m 1 ∧
    alternative m 2 ≠ predict m 2 := by
  simp [alternative]
  omega

#print axioms interpolate
#print axioms identify
#print axioms generalizes
#print axioms reciprocal
#print axioms probe_two
#print axioms learner_alone
#print axioms teacher_alone
#print axioms family_matters
end Emergence

namespace Emergence

/-- Extension after the main experiment. Even an alternative representation
    has to distinguish both possible readings if it predicts exactly. -/
theorem retains_source {State : Type} (one : Int) (learn : Bool → State)
    (use : State → Int)
    (ok : ∀ bit, use (learn bit) = predict (fit one bit.toNat) 2) :
    ∀ bit, 2*one - use (learn bit) = (bit.toNat : Int) := by
  intro bit
  rw [ok, probe_two]
  omega

theorem erasure_conflict {State : Type} (one : Int) (learn : Bool → State)
    (use : State → Int)
    (ok : ∀ bit, use (learn bit) = predict (fit one bit.toNat) 2) :
    learn false ≠ learn true := by
  intro same
  have a := retains_source one learn use ok false
  have b := retains_source one learn use ok true
  rw [same] at a
  simp at a b
  omega

#print axioms retains_source
#print axioms erasure_conflict
end Emergence
