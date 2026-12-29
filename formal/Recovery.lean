import Std

namespace Recovery

/-- Duration a/b >= 1. Fraction of disruption accumulated by k ticks
    in units of 1/a^k. The remaining fraction is ((a-b)/a)^k. -/
def mass (a b : Nat) : Nat → Nat
  | 0 => 0
  | k+1 => b*a^k + (a-b)*mass a b k

theorem conservation (a b k : Nat) (h : b ≤ a) :
    mass a b k + (a-b)^k = a^k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [mass, Nat.pow_succ (a-b), Nat.mul_comm _ (a-b), Nat.add_assoc,
      ← Nat.mul_add, ih, ← Nat.add_mul, Nat.add_sub_of_le h, Nat.pow_succ, Nat.mul_comm]

/-- Bound the remaining fraction after k ticks.
    Bernoulli's bound in integer form, with k = m*a. -/
theorem tail_bound (a b k : Nat) (hb : 0 < b) (_h : b ≤ a) :
    (a+k)*(a-b)^k ≤ a*a^k := by
  induction k with
  | zero => simp
  | succ k ih =>
    have aux : (a+k+1)*(a-b) ≤ (a+k)*a := by
      have := Nat.le_mul_of_pos_right (a+k+1) hb
      rw [Nat.mul_sub, Nat.succ_mul]
      omega
    rw [← Nat.add_assoc, Nat.pow_succ, Nat.mul_comm ((a-b)^k), ← Nat.mul_assoc,
        Nat.pow_succ]
    apply Nat.le_trans (Nat.mul_le_mul_right _ aux)
    rw [Nat.mul_right_comm (a+k) a, ← Nat.mul_assoc]
    exact Nat.mul_le_mul_right a ih

theorem tail_small (a b m : Nat) (hb : 0 < b) (h : b ≤ a) :
    ∃ k, m*(a-b)^k < a^k := by
  let k := m*a
  refine ⟨k, ?_⟩
  by_cases e : (a-b)^k = 0
  · rw [e, Nat.mul_zero]
    exact Nat.pow_pos (by omega)
  have lt := Nat.mul_lt_mul_of_pos_right (show k < a+k by omega)
    (show 0 < (a-b)^k by omega)
  have bound := Nat.lt_of_lt_of_le lt (tail_bound a b k hb h)
  rw [show k * (a-b)^k = a * (m * (a-b)^k) by rw [← Nat.mul_assoc, Nat.mul_comm a m]] at bound
  exact Nat.lt_of_mul_lt_mul_left bound

/-- At common scales, deeper peak and smaller total require shorter duration. -/
theorem faster_required (p q d e : Nat) (more : p ≤ q) (less : q*e < p*d) : e < d := by
  apply Nat.lt_of_mul_lt_mul_left (a := p)
  exact Nat.lt_of_le_of_lt (Nat.mul_le_mul_right e more) less

theorem area_floor (p a b : Nat) (h : b ≤ a) : p*b ≤ p*a :=
  Nat.mul_le_mul_left p h

/-- Shock area for peak (3n-1)/n and duration (n+1)/n is (3n²+2n-1)/n². -/
theorem area_formula (n : Nat) (hn : 0 < n) :
    (3*n-1)*(n+1) = 3*(n*n)+2*n-1 := by
  rw [Nat.sub_mul, Nat.one_mul, Nat.mul_succ, Nat.mul_assoc]
  omega

theorem deeper_faster (n : Nat) (hn : 0 < n) :
    2*(3*n-1) < 3*(2*n)-1 ∧ 2*n+1 < 2*(n+1) ∧
    (3*(2*n)-1)*(2*n+1) < 4*((3*n-1)*(n+1)) := by
  rw [area_formula _ (by omega), area_formula n hn, Nat.mul_mul_mul_comm 2 n 2 n]
  omega

/-- An attenuated report can be indistinguishable from real recovery. -/
theorem report_collision (classify : Nat → Bool) :
    ¬ (classify (2*2) = true ∧ classify (4*1) = false) := by
  simp

#print axioms conservation
#print axioms tail_bound
#print axioms tail_small
#print axioms faster_required
#print axioms area_floor
#print axioms area_formula
#print axioms deeper_faster
#print axioms report_collision
end Recovery

namespace Recovery

/-- A practical barrier of 4/n can halve at the same time as the peak
    increases and its integrated effect decreases. No weights needed. -/
theorem simultaneous (n : Nat) (hn : 0 < n) :
    4 < 2*4 ∧ 2*(3*n-1) < 3*(2*n)-1 ∧
    (3*(2*n)-1)*(2*n+1) < 4*((3*n-1)*(n+1)) :=
  ⟨by decide, (deeper_faster n hn).1, (deeper_faster n hn).2.2⟩

/-- A lower measured signal need not imply a lower latent burden.
    Two unequal initial peaks with equal observed peaks and identical
    decay produce identical reports at every horizon. -/
theorem masked_trace (p q u v r : Nat) (eq : p*u = q*v) :
    ∀ k : Nat, (p*u)*r^k = (q*v)*r^k := by
  intro k
  rw [eq]

#print axioms simultaneous
#print axioms masked_trace
end Recovery

namespace Recovery
/-- For an assumed attainable duration floor in fixed units, when would a
    strictly smaller burden even be possible at the proposed peak? -/
theorem duration_budget (peak smallest baseline : Nat) :
    (∃ duration, smallest ≤ duration ∧ peak * duration < baseline) ↔
      peak * smallest < baseline := by
  constructor
  · rintro ⟨d, lo, win⟩
    exact Nat.lt_of_le_of_lt (Nat.mul_le_mul_left peak lo) win
  · intro h
    exact ⟨smallest, Nat.le_refl _, h⟩

#print axioms duration_budget
end Recovery
