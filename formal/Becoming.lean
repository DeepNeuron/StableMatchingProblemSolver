import Std

namespace Becoming

/-- Each dimension here counts independent on/off controls in a full cube.
    Missing a technique fixes its control at off. Both solo and exchange
    use the same synthesis cost, one unit per learner. -/
def axes (time learn : Nat) (retain : Bool) : Nat :=
  if time < learn then 1 else if learn < time ∧ retain then 3 else 2

def control (time solo : Nat) := max 2 (axes (2*time) solo true)

def both (time solo exchange : Nat) (a b : Bool) : Prop :=
  control time solo < axes time exchange a ∧ control time solo < axes time exchange b

theorem novel_iff (t s e : Nat) (a b : Bool) :
    both t s e a b ↔ e < t ∧ 2*t ≤ s ∧ a = true ∧ b = true := by
  cases a <;> cases b <;> simp [both,control,axes] <;>
    (repeat' split) <;> omega

theorem feasible_iff (s e : Nat) :
    (∃ t, both t s e true true) ↔ 2*(e+1) ≤ s := by
  constructor
  · rintro ⟨t,h⟩
    rw [novel_iff] at h
    omega
  · intro h
    exact ⟨e+1, (novel_iff _ _ _ _ _).2 ⟨by omega,h,rfl,rfl⟩⟩

theorem not_permanent_lead (t s e : Nat) (a b : Bool) (enough : s < 2*t) :
    ¬ both t s e a b := by
  rw [novel_iff]
  omega

/-- A topic selection rule gets the same public evidence in either world.
    A binary gate cannot distinguish opportunity from conflict there. -/
theorem no_direction_from_silence {World Obs : Type} (view : World → Obs)
    (good bad : World) (eq : view good = view bad) (classify : Obs → Bool) :
    ¬ (classify (view good) = true ∧ classify (view bad) = false) := by
  rw [eq]
  simp

#print axioms novel_iff
#print axioms feasible_iff
#print axioms not_permanent_lead
#print axioms no_direction_from_silence
end Becoming
