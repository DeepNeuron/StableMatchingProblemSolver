import Std

namespace PreferenceDistance

/-- In the original order, true places an item above the new outcome.
    A clash at a single item is rejected before this optimization. -/
abbrev Rules := List (Option Bool)

def fits : Rules → List Bool → Prop
  | [], [] => True
  | r :: rs, b :: bs => (r = none ∨ r = some b) ∧ fits rs bs
  | _, _ => False

/-- Each new upper item crosses all previously encountered lower items. -/
def distance (n : Nat) : List Bool → Nat
  | [] => 0
  | true :: bs => n + distance n bs
  | false :: bs => distance (n+1) bs

def best (n : Nat) : Rules → Nat
  | [] => 0
  | some true :: rs => n + best n rs
  | some false :: rs => best (n+1) rs
  | none :: rs => min (n + best n rs) (best (n+1) rs)

theorem bound (rs : Rules) (bs : List Bool) (n : Nat) (h : fits rs bs) :
    best n rs ≤ distance n bs := by
  induction rs generalizing n bs with
  | nil => simp [best]
  | cons r rs ih =>
    cases bs with
    | nil => simp [fits] at h
    | cons b bs =>
      rw [fits] at h
      have up := ih bs n h.2
      have down := ih bs (n+1) h.2
      rcases h.1 with rfl | rfl <;> cases b <;> simp [best, distance] <;> omega

theorem attained (rs : Rules) (n : Nat) :
    ∃ bs, fits rs bs ∧ distance n bs = best n rs := by
  induction rs generalizing n with
  | nil => exact ⟨[],trivial,rfl⟩
  | cons r rs ih =>
    obtain ⟨u,hu,eu⟩ := ih n
    obtain ⟨d,hd,ed⟩ := ih (n+1)
    cases r with
    | some b =>
      cases b with
      | true => exact ⟨true::u, by simp [fits,hu], by simp [distance,best,eu]⟩
      | false => exact ⟨false::d, by simp [fits,hd], by simp [distance,best,ed]⟩
    | none =>
      by_cases h : n + best n rs ≤ best (n+1) rs
      · exact ⟨true::u, by simp [fits,hu], by simp [distance,best,eu]; omega⟩
      · exact ⟨false::d, by simp [fits,hd], by simp [distance,best,ed]; omega⟩

/-- Stable partition realizes the side choices without unnecessary crossings.
    Use old indices 0 .. size-1. -/
def pack (size : Nat) (upper : Bool) (i : Nat) :=
  if upper then i else size+1+i

theorem side (size i : Nat) (h : i < size) (upper : Bool) :
    (pack size upper i < size ↔ upper = true) ∧
    (size < pack size upper i ↔ upper = false) := by
  cases upper <;> simp [pack] <;> omega

theorem pack_inversion (size i j : Nat) (lt : i < j) (hj : j < size) (x y : Bool) :
    pack size y j < pack size x i ↔ x = false ∧ y = true := by
  cases x <;> cases y <;> simp [pack] <;> omega

theorem forced (earlier later fresh : Nat) (a : fresh < earlier) (b : later < fresh) :
    later < earlier := Nat.lt_trans b a

theorem bridge_cost :
    best 0 [some false, none, none, some true] = 3 := by decide

#print axioms bound
#print axioms attained
#print axioms side
#print axioms pack_inversion
#print axioms forced
#print axioms bridge_cost
end PreferenceDistance

namespace PreferenceDistance

/-- Independently count pairs by their first member, rather than by their second. -/
def crossings : List Bool → Nat
  | [] => 0
  | true :: bs => crossings bs
  | false :: bs => bs.count true + crossings bs

theorem distance_eq (bs : List Bool) (n : Nat) :
    distance n bs = n * bs.count true + crossings bs := by
  induction bs generalizing n with
  | nil => simp [distance,crossings]
  | cons b bs ih =>
    cases b <;> simp [distance, crossings, ih, List.count_cons, Nat.mul_add, Nat.add_mul] <;> omega

theorem within_budget (rs : Rules) (k : Nat) :
    best 0 rs ≤ k ↔ ∃ bs, fits rs bs ∧ crossings bs ≤ k := by
  constructor
  · intro h
    obtain ⟨bs, ok, e⟩ := attained rs 0
    refine ⟨bs,ok,?_⟩
    simpa [distance_eq] using (e ▸ h : distance 0 bs ≤ k)
  · rintro ⟨bs,ok,le⟩
    have h := bound rs bs 0 ok
    simp [distance_eq] at h
    exact Nat.le_trans h le

#print axioms distance_eq
#print axioms within_budget
end PreferenceDistance
