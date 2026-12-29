import Std
namespace TeachingBudget

/-- Each group must meet the learner's ambiguity floor and both limits of
    the teacher. Its elements are distinct, independent instrument readings. -/
def within (low high : Nat) (xs : List Nat) :=
  ∀ k ∈ xs, low ≤ k ∧ k ≤ high

theorem limits (xs : List Nat) (lo hi : Nat) (h : within lo hi xs) :
    xs.length * lo ≤ xs.sum ∧ xs.sum ≤ xs.length * hi := by
  induction xs with
  | nil => simp
  | cons k xs ih =>
    have a := h k (by simp)
    have b := ih (fun i e => h i (by simp [e]))
    simp only [List.length_cons, List.sum_cons, Nat.succ_mul]
    omega

theorem build (groups n lo hi : Nat) (lt : lo ≤ hi)
    (low : groups*lo ≤ n) (high : n ≤ groups*hi) :
    ∃ xs : List Nat, xs.length = groups ∧ xs.sum = n ∧ within lo hi xs := by
  induction groups generalizing n with
  | zero =>
    simp at high
    exact ⟨[], by simp [high, within]⟩
  | succ m ih =>
    rw [Nat.succ_mul] at low high
    let k := max lo (n-m*hi)
    have monotone := Nat.mul_le_mul_left m lt
    have bounds : lo ≤ k ∧ k ≤ hi ∧ k ≤ n := by omega
    obtain ⟨xs, size, total, ok⟩ := ih (n-k) (by omega) (by omega)
    refine ⟨k :: xs, by simp [size], ?_, ?_⟩
    · rw [List.sum_cons, total]; omega
    · intro x e
      rcases List.mem_cons.mp e with rfl | mem
      · exact ⟨bounds.1,bounds.2.1⟩
      · exact ok x mem

def compatible (n lo probes disclosure : Nat) :=
  ∃ xs : List Nat, xs.sum = n ∧ within lo (min probes disclosure) xs

theorem feasible_iff (n lo probes disclosure : Nat) (positive : 0 < n) :
    compatible n lo probes disclosure ↔
      ∃ m : Nat, 0 < m ∧ m*lo ≤ n ∧ n ≤ m*min probes disclosure := by
  constructor
  · rintro ⟨xs,rfl,h⟩
    have bound := limits _ _ _ h
    exact ⟨xs.length, by cases xs <;> simp_all, bound⟩
  · rintro ⟨m,hm,a,b⟩
    have h := (Nat.mul_le_mul_left_iff hm).mp (Nat.le_trans a b)
    obtain ⟨xs,_,total,ok⟩ := build m n lo (min probes disclosure) h a b
    exact ⟨xs,total,ok⟩

theorem gap : ¬ compatible 4 3 3 3 := by
  rw [feasible_iff _ _ _ _ (by decide)]
  simp
  omega

theorem two_pairs : compatible 4 2 2 2 := by
  exact ⟨[2,2],rfl, by simp [within]⟩

/-- With no hint about the required port, a fixed or adaptive pooled
    experiment needs one full table on each side. -/
theorem pooled (n x y : Nat) (left : n ≤ x) (right : n ≤ y) :
    2*n ≤ x+y := by omega

#print axioms limits
#print axioms build
#print axioms feasible_iff
#print axioms gap
#print axioms two_pairs
#print axioms pooled
end TeachingBudget
