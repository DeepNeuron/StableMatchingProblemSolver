import Std

namespace Interdependence

/-- Exact barrier n/q. A round adds f = friction * joint, then divides by p+1. -/
structure Barrier where
  n : Nat
  q : Nat

def step (b : Barrier) (f p : Nat) : Barrier :=
  ⟨b.n + f*b.q, (p+1)*b.q⟩

def falls (b c : Barrier) := c.n*b.q < b.n*c.q

def path (initial f p : Nat) : Nat → Barrier
  | 0 => ⟨initial, 1⟩
  | t+1 => step (path initial f p t) f p

theorem denom (i f p t : Nat) : 0 < (path i f p t).q := by
  induction t with
  | zero => exact Nat.zero_lt_one
  | succ t ih => exact Nat.mul_pos (Nat.succ_pos p) ih

theorem one_step (b : Barrier) (f p : Nat) (h : 0 < b.q) :
    falls b (step b f p) ↔ f*b.q < p*b.n := by
  unfold falls step
  simp only [← Nat.mul_assoc, Nat.mul_lt_mul_right h, Nat.mul_succ]
  rw [Nat.mul_comm b.n p]
  omega

/-- The strict gap survives, even when the trajectory approaches a positive floor. -/
theorem preserve (b : Barrier) (f p : Nat) (h : f*b.q < p*b.n) :
    f*(step b f p).q < p*(step b f p).n := by
  simp only [step, Nat.succ_mul, Nat.mul_add]
  rw [Nat.mul_left_comm f p]
  omega

def improves (i f p : Nat) :=
  ∀ t, falls (path i f p t) (path i f p (t+1))

theorem forever_iff (i f p : Nat) : improves i f p ↔ f < p*i := by
  constructor
  · intro h
    simpa [path] using (one_step _ f p (denom i f p 0)).mp (h 0)
  · intro h t
    apply (one_step _ f p (denom i f p t)).mpr
    induction t with
    | zero => simpa [path] using h
    | succ t ih => exact preserve _ f p ih

/-- Shared budget, one positive joint investment and two individual allocations. -/
def feasible (a b da db budget : Nat) :=
  ∃ j x y : Nat, 0 < j ∧ j+x+y ≤ budget ∧ improves a (da*j) x ∧ improves b (db*j) y

theorem min_budget (a b da db budget : Nat) (ha : 0 < a) (hb : 0 < b) :
    feasible a b da db budget ↔ 3 + da/a + db/b ≤ budget := by
  constructor
  · rintro ⟨j,x,y,hj,cap,ax,by'⟩
    have hx := (Nat.div_lt_iff_lt_mul ha).mpr
      (Nat.lt_of_le_of_lt (Nat.le_mul_of_pos_right da hj) ((forever_iff ..).mp ax))
    have hy := (Nat.div_lt_iff_lt_mul hb).mpr
      (Nat.lt_of_le_of_lt (Nat.le_mul_of_pos_right db hj) ((forever_iff ..).mp by'))
    omega
  · intro h
    refine ⟨1, da/a+1, db/b+1, by decide, by omega, ?_, ?_⟩
    · rw [forever_iff, Nat.mul_one, ← Nat.div_lt_iff_lt_mul ha]
      omega
    · rw [forever_iff, Nat.mul_one, ← Nat.div_lt_iff_lt_mul hb]
      omega

/-- Applies even with adaptive allocations. The partner also needs at least one unit. -/
theorem adaptive_floor (b : Barrier) (d j p other budget : Nat)
    (hq : 0 < b.q) (hj : 0 < j) (ho : 0 < other) (cap : j+p+other ≤ budget)
    (drop : falls b (step b (d*j) p)) :
    d*b.q < (budget-2)*b.n := by
  have h := (one_step _ _ _ hq).mp drop
  exact Nat.lt_of_le_of_lt (Nat.mul_le_mul_right _ (Nat.le_mul_of_pos_right d hj))
    (Nat.lt_of_lt_of_le h (Nat.mul_le_mul_right _ (by omega)))

/-- With zero new friction, one portable unit halves the barrier each round. -/
theorem halving (i t : Nat) : path i 0 1 t = ⟨i, 2^t⟩ := by
  induction t with
  | zero => rfl
  | succ t ih => simp [path, ih, step, Nat.pow_succ, Nat.mul_comm]

theorem arbitrarily_small (i m : Nat) :
    ∃ t, m*(path i 0 1 t).n < (path i 0 1 t).q := by
  exact ⟨m*i, by rw [halving]; exact Nat.lt_two_pow_self⟩

/-- Foregone premium is part of total loss. No nonnegative barrier can offset
    an unbounded premium forever, even if the barrier shrinks. -/
theorem total_unbounded (r : Nat → Nat) (b : Nat → Barrier)
    (hq : ∀ t, 0 < (b t).q) (hr : ∀ m, ∃ t, m < r t) (limit : Nat) :
    ∃ t, limit * (b t).q < r t * (b t).q + (b t).n := by
  obtain ⟨t, ht⟩ := hr limit
  exact ⟨t, Nat.lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_right ht (hq t)) (Nat.le_add_right ..)⟩

theorem growth (j : Nat) (hj : 0 < j) :
    ∀ m : Nat, ∃ t : Nat, m < 1 + j*t := by
  intro m
  have := Nat.le_mul_of_pos_left m hj
  exact ⟨m, by omega⟩

/-- Bounded counterexample. With n = 2^t, premium (3n-1)/n increases,
    barrier 2/n falls and all-in loss (3n+1)/n falls. Compare at denominator 2n. -/
theorem bounded_example (n : Nat) (hn : 0 < n) :
    2*(3*n-1) < 3*(2*n)-1 ∧ 3*(2*n)-1 < 3*(2*n) ∧
    2 < 2*2 ∧ (3*(2*n)-1)+2 < 2*((3*n-1)+2) := by omega

#print axioms denom
#print axioms one_step
#print axioms preserve
#print axioms forever_iff
#print axioms min_budget
#print axioms adaptive_floor
#print axioms halving
#print axioms arbitrarily_small
#print axioms total_unbounded
#print axioms growth
#print axioms bounded_example
end Interdependence
