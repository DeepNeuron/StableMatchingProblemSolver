import Std

namespace Reciprocity

variable {Skill : Type}

/-- Compare what can be exercised independently after support ends
    with what was possible along a matched solo trajectory. -/
def expands (solo retained : Skill → Prop) (goal : Skill) :=
  (∀ s, solo s → retained s) ∧ ¬ solo goal ∧ retained goal

/-- A nonrival teaching idealization. The transfer relation includes
    learnability, interface compatibility and retention after separation. -/
def teach (self peer transfer : Skill → Prop) (s : Skill) :=
  self s ∨ (peer s ∧ transfer s)

theorem transfer_iff (a b t : Skill → Prop) (g : Skill) :
    expands a (teach a b t) g ↔ ¬ a g ∧ b g ∧ t g := by
  constructor
  · rintro ⟨_, outside, goal⟩
    exact ⟨outside, Or.resolve_left goal outside⟩
  · rintro ⟨outside, fromPeer⟩
    exact ⟨fun _ h => Or.inl h, outside, Or.inr fromPeer⟩

theorem reciprocal_transfer (a b ab ba : Skill → Prop) (ga gb : Skill) :
    (expands a (teach a b ba) ga ∧ expands b (teach b a ab) gb) ↔
    (¬ a ga ∧ b ga ∧ ba ga) ∧ (¬ b gb ∧ a gb ∧ ab gb) := by
  rw [transfer_iff, transfer_iff]

/-- A partner cannot make up for a lost option by offering many new ones. -/
theorem lost_option (a s : Skill → Prop) (g old : Skill) (had : a old) (lost : ¬s old) :
    ¬ expands a s g := fun h => lost (h.1 old had)

/-- If two equally frequent hidden mechanisms have identical pre-contact
    features but opposite outcomes, the scaled Brier error is minimized
    by predicting one half. No feature-only deterministic forecast beats it. -/
theorem hidden_pair_brier (p d : Int) :
    2 * (p*p + (d-p)*(d-p)) = d*d + (2*p-d)*(2*p-d) := by
  have twice (x : Int) : 2*x = x+x := by omega
  simp only [twice, Int.sub_mul, Int.mul_sub, Int.mul_add, Int.add_mul]
  simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  omega

theorem brier_floor (p d : Int) : d*d ≤ 2 * (p*p + (d-p)*(d-p)) := by
  rw [hidden_pair_brier]
  have sq (x : Int) : 0 ≤ x*x := by
    by_cases h : 0 ≤ x
    · exact Int.mul_nonneg h h
    · have nh : 0 ≤ -x := by omega
      simpa only [Int.neg_mul, Int.mul_neg, Int.neg_neg] using Int.mul_nonneg nh nh
  have h := sq (2*p-d)
  omega

#print axioms brier_floor
#print axioms transfer_iff
#print axioms reciprocal_transfer
#print axioms lost_option
#print axioms hidden_pair_brier
end Reciprocity
