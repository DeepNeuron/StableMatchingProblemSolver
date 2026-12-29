import Std

namespace Teaching

abbrev Table := Nat → Bool

/-- One request is already fixed. The teacher may choose the next instrument
    using earlier results. Its only table access is through probes. -/
inductive Plan (Reply : Type) where
  | done (r : Reply)
  | ask (i : Nat) (next : Bool → Plan Reply)

variable {R : Type}

def send : Plan R → Table → R
  | .done r, _ => r
  | .ask i next, t => send (next (t i)) t

def probes : Plan R → Table → List Nat
  | .done _, _ => []
  | .ask i next, t => i :: probes (next (t i)) t

theorem same_path (p : Plan R) (t u : Table)
    (agree : ∀ i ∈ probes p t, t i = u i) : send p t = send p u := by
  induction p with
  | done => rfl
  | ask i next ih =>
    have h := agree i (by simp [probes])
    simp only [send, ← h]
    exact ih (t i) (fun j hj => agree j (by simp [probes, hj]))

/-- At x = 2, for known local y(1) and a binary y(0), the forecast
    must be 2*y(1) - y(0). Hold the local reading fixed across a group. -/
def exactOn (group : List Nat) (one : Int) (message : Table → R)
    (read : Nat → R → Int) :=
  ∀ i ∈ group, ∀ t, read i (message t) = 2*one - (t i).toNat

theorem reveals (group : List Nat) (one : Int) (message : Table → R)
    (read : Nat → R → Int) (ok : exactOn group one message read)
    (t u : Table) (same : message t = message u) :
    ∀ i ∈ group, t i = u i := by
  intro i hi
  have a := ok i hi t
  have b := ok i hi u
  rw [same] at a
  cases h : t i <;> cases k : u i <;> simp [h,k] at a b <;> first | rfl | omega

theorem must_probe (group : List Nat) (one : Int) (p : Plan R)
    (read : Nat → R → Int) (ok : exactOn group one (send p) read)
    (t : Table) : ∀ i ∈ group, i ∈ probes p t := by
  intro i hi
  apply Classical.byContradiction
  intro miss
  let u : Table := fun j => if j = i then !(t j) else t j
  have same : send p t = send p u := by
    apply same_path
    intro j hj
    have ne : j ≠ i := fun e => miss (e ▸ hj)
    simp [u,ne]
  have bad := reveals group one (send p) read ok t u same i hi
  simp [u] at bad

private theorem count (xs ys : List Nat) (nd : xs.Nodup) (sub : ∀ i ∈ xs, i ∈ ys) :
    xs.length ≤ ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨fresh, rest⟩ := List.nodup_cons.mp nd
    have mem := sub x (by simp)
    have h := ih (ys.erase x) rest (by
      intro y hy
      have ne : y ≠ x := fun e => fresh (e ▸ hy)
      exact (List.mem_erase_of_ne ne).mpr (sub y (by simp [hy])))
    rw [List.length_erase_of_mem mem] at h
    have pos := List.length_pos_of_mem mem
    simp only [List.length_cons]
    omega

theorem cost_bound (group : List Nat) (distinct : group.Nodup)
    (one : Int) (p : Plan R) (read : Nat → R → Int)
    (ok : exactOn group one (send p) read) (t : Table) :
    group.length ≤ (probes p t).length :=
  count _ _ distinct (must_probe group one p read ok t)

/-- The class-size bound is attainable by returning the group readings. -/
def collect : List Nat → Table → Plan Table
  | [], acc => .done acc
  | i :: rest, acc => .ask i fun b => collect rest (fun j => if i = j then b else acc j)

theorem collect_cost (xs : List Nat) (acc t : Table) :
    probes (collect xs acc) t = xs := by
  induction xs generalizing acc with
  | nil => rfl
  | cons i xs ih => simp [collect, probes, ih]

theorem collect_answer (xs : List Nat) (acc t : Table) (j : Nat) :
    send (collect xs acc) t j = if j ∈ xs then t j else acc j := by
  induction xs generalizing acc with
  | nil => simp [collect,send]
  | cons i xs ih =>
    by_cases eq : i = j
    · subst i; simp [collect,send,ih]
    · simp [collect,send,ih,eq,Ne.symm eq]

theorem sharp (group : List Nat) (one : Int) :
    exactOn group one (send (collect group (fun _ => false)))
      (fun i response => 2*one - (response i).toNat) := by
  intro i hi t
  simp [collect_answer,hi]

#print axioms same_path
#print axioms reveals
#print axioms must_probe
#print axioms cost_bound
#print axioms collect_cost
#print axioms collect_answer
#print axioms sharp
end Teaching
