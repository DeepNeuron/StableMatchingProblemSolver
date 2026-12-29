import Std

namespace ReturnOption

/-- Exact recovery relative to a projection of history. The decoder can
    abstain off the image of the observation function. -/
def recoverable {H O T : Type} (obs : H → O) (target : H → T) :=
  ∃ decode : O → Option T, ∀ h, decode (obs h) = some (target h)

theorem recovery_iff {H O T : Type} (obs : H → O) (target : H → T) :
    recoverable obs target ↔ ∀ x y, obs x = obs y → target x = target y := by
  constructor
  · rintro ⟨d, h⟩ x y eq
    exact Option.some.inj ((h x).symm.trans ((congrArg d eq).trans (h y)))
  · intro unique
    classical
    let d := fun o => if h : ∃ x, obs x = o then some (target h.choose) else none
    refine ⟨d, fun x => ?_⟩
    have hit : ∃ y, obs y = obs x := ⟨x,rfl⟩
    simp only [d, dif_pos hit]
    exact congrArg some (unique _ x hit.choose_spec)

theorem erased_collision {H O T : Type} (obs : H → O) (target : H → T)
    (x y : H) (same : obs x = obs y) (different : target x ≠ target y) :
    ¬ recoverable obs target :=
  fun h => different ((recovery_iff obs target).mp h x y same)

/-- Choice among targets is possible after observing the surviving evidence
    exactly when the entire menu can be reconstructed from that evidence. -/
theorem menu_iff {H O T I : Type} (obs : H → O) (target : I → H → T) :
    (∀ i, recoverable obs (target i)) ↔ recoverable obs (fun h i => target i h) := by
  simp only [recovery_iff]
  constructor
  · intro all x y eq
    exact funext (fun i => all i x y eq)
  · intro joint i x y eq
    exact congrFun (joint x y eq) i

/-- A record is one independently varying versioned field. Individual
    locations either carry the whole field or carry no copy of it. -/
structure Copies where
  own : Bool
  left : Bool
  right : Bool

def readable (s : Copies) (loseL loseR : Bool) :=
  s.own || (s.left && !loseL) || (s.right && !loseR)

def protectedOne (s : Copies) :=
  readable s false false && readable s true false && readable s false true

theorem single_iff (s : Copies) :
    protectedOne s = true ↔ s.own = true ∨ (s.left = true ∧ s.right = true) := by
  cases s with
  | mk u v w => cases u <;> cases v <;> cases w <;> decide

theorem common_loss (s : Copies) : readable s true true = s.own := by
  simp [readable]

def units (s : Copies) := s.own.toNat + s.left.toNat + s.right.toNat
def cost (xs : List Copies) := (xs.map units).sum
def localCount (xs : List Copies) := (xs.map (fun x => x.own.toNat)).sum

theorem per_field (s : Copies) (h : protectedOne s = true) :
    2 ≤ units s + s.own.toNat := by
  rcases (single_iff s).mp h with a | ⟨b,c⟩
  · simp [units, a]; omega
  · simp [units, b, c]; omega

theorem lower_bound (xs : List Copies) (h : ∀ s ∈ xs, protectedOne s = true) :
    2*xs.length ≤ cost xs + localCount xs := by
  induction xs with
  | nil => simp
  | cons s xs ih =>
    have hi := ih (fun x hx => h x (List.mem_cons_of_mem _ hx))
    have hs := per_field s (h s (by simp))
    simp only [cost, localCount, List.map_cons, List.sum_cons, List.length_cons] at *
    omega

def pairCopy : Copies := ⟨false,true,true⟩
def held : Copies := ⟨true,false,false⟩

theorem one_unit_each (xs : List Copies) (h : ∀ s ∈ xs, protectedOne s = true) :
    xs.length ≤ cost xs := by
  induction xs with
  | nil => simp
  | cons s xs ih =>
    have hi := ih (fun x hx => h x (List.mem_cons_of_mem _ hx))
    have hs := per_field s (h s (by simp))
    have small : s.own.toNat ≤ 1 := by cases s.own <;> decide
    simp only [cost, List.map_cons, List.sum_cons, List.length_cons] at *
    omega

private theorem sum_join (x y : List Nat) : (x ++ y).sum = x.sum + y.sum := by
  induction x with
  | nil => simp
  | cons a x ih => simp [ih, Nat.add_assoc]

/-- Extension beyond the one-slot panel. Each local slot saves one remote
    copy until every required field is held independently. -/
theorem flexible_budget (n slots budget : Nat) :
    (∃ xs : List Copies, xs.length = n ∧ localCount xs ≤ slots ∧ cost xs ≤ budget ∧
      ∀ s ∈ xs, protectedOne s = true) ↔ 2*n - min slots n ≤ budget := by
  constructor
  · rintro ⟨xs, size, limit, cap, ok⟩
    have := lower_bound xs ok
    have := one_unit_each xs ok
    omega
  · intro h
    let k := min slots n
    refine ⟨List.replicate k held ++ List.replicate (n-k) pairCopy, ?_, ?_, ?_, ?_⟩
    · simp only [List.length_append, List.length_replicate]; omega
    · simp [localCount, held, pairCopy, sum_join]; omega
    · simp [cost, units, held, pairCopy, sum_join]; omega
    · intro s hs
      simp only [List.mem_append, List.mem_replicate] at hs
      rcases hs with ⟨_,rfl⟩ | ⟨_,rfl⟩ <;> decide

theorem both_down (xs : List Copies) (h : ∀ s ∈ xs, readable s true true = true) :
    localCount xs = xs.length := by
  induction xs with
  | nil => rfl
  | cons s xs ih =>
    have hi := ih (fun x hx => h x (List.mem_cons_of_mem _ hx))
    have hs := h s (by simp)
    rw [common_loss] at hs
    simp only [localCount, List.map_cons, List.sum_cons, List.length_cons, hs] at *
    rw [hi]
    simp [Nat.add_comm]

theorem exact_budget (n budget : Nat) :
    (∃ xs : List Copies, xs.length = n ∧ localCount xs ≤ 1 ∧ cost xs ≤ budget ∧
      ∀ s ∈ xs, protectedOne s = true) ↔ 2*n-1 ≤ budget := by
  rw [flexible_budget]
  omega

#print axioms recovery_iff
#print axioms erased_collision
#print axioms menu_iff
#print axioms single_iff
#print axioms common_loss
#print axioms per_field
#print axioms lower_bound
#print axioms exact_budget
#print axioms one_unit_each
#print axioms flexible_budget
#print axioms both_down
end ReturnOption
