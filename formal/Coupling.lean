import Std

namespace Coupling

abbrev Point := List Bool
abbrev Rule := Point → Bool

/-- Toggle a single coordinate. The endpoints of an edge are precisely the
    two completions when the corresponding participant is omitted. -/
inductive Edge : Point → Point → Prop
  | head (b : Bool) (xs : Point) : Edge (b :: xs) ((!b) :: xs)
  | tail (b : Bool) {xs ys : Point} : Edge xs ys → Edge (b :: xs) (b :: ys)

theorem connected (n : Nat) (P : Point → Prop)
    (step : ∀ x y, x.length = n → Edge x y → P x → P y)
    (x y : Point) (hx : x.length = n) (hy : y.length = n) (px : P x) : P y := by
  induction n generalizing P x y with
  | zero =>
    simp only [List.length_eq_zero_iff] at hx hy
    simpa [hx,hy] using px
  | succ n ih =>
    cases x with
    | nil => simp at hx
    | cons a xs =>
      cases y with
      | nil => simp at hy
      | cons b ys =>
        simp only [List.length_cons, Nat.succ.injEq] at hx hy
        have first : P (b::xs) := by
          by_cases h : a = b
          · exact h ▸ px
          · have flip : b = !a := by cases a <;> cases b <;> simp_all
            rw [flip]
            exact step _ _ (by simp [hx]) (.head a xs) px
        exact ih (fun zs => P (b::zs))
          (fun u v hu e => step _ _ (by simp [hu]) (.tail b e)) xs ys hx hy first

def sameMargins (n : Nat) (f g : Rule) :=
  ∀ x y, x.length = n → Edge x y →
    (f x).toNat + (f y).toNat = (g x).toNat + (g y).toNat

def alternating (n : Nat) (f : Rule) :=
  ∀ x y, x.length = n → Edge x y → f y = !(f x)

theorem edge_constraint (a b c d : Bool)
    (tot : a.toNat + b.toNat = c.toNat + d.toNat) (ne : a ≠ c) :
    b ≠ d ∧ b = !a := by
  revert tot ne
  cases a <;> cases b <;> cases c <;> cases d <;> decide

theorem sharp_collision (n : Nat) (f g : Rule) (h : sameMargins n f g)
    (x : Point) (hx : x.length = n) (ne : f x ≠ g x) :
    (∀ y : Point, y.length = n → g y = !(f y)) ∧ alternating n f := by
  have diff : ∀ y : Point, y.length = n → f y ≠ g y :=
    fun y hy => connected n (fun v => f v ≠ g v)
      (fun u v hu e d => (edge_constraint _ _ _ _ (h u v hu e) d).1) x y hx hy ne
  constructor
  · intro y hy
    have := diff y hy
    cases a : f y <;> cases b : g y <;> simp_all
  · intro u v hu e
    exact (edge_constraint _ _ _ _ (h u v hu e) (diff u hu)).2

theorem one_anchor (n : Nat) (f g : Rule) (h : sameMargins n f g)
    (x : Point) (hx : x.length = n) (eq : f x = g x) :
    ∀ y : Point, y.length = n → f y = g y := by
  intro y hy
  apply Classical.byContradiction
  intro diff
  have bad := (sharp_collision n f g h y hy diff).1 x hx
  simp [eq] at bad

def phase : Rule
  | [] => false
  | false::xs => phase xs
  | true::xs => !(phase xs)

theorem toggles {x y : Point} (e : Edge x y) : phase y = !(phase x) := by
  induction e with
  | head b xs => cases b <;> simp [phase]
  | tail b _ ih => cases b <;> simp [phase,ih]

theorem witness (n : Nat) : sameMargins n phase (fun x => !(phase x)) := by
  intro x y _ e
  simp only [toggles e]
  cases phase x <;> decide

theorem only_two (n : Nat) (f : Rule) (h : alternating n f) :
    ∃ b : Bool, ∀ y : Point, y.length = n → f y = (if b then !(phase y) else phase y) := by
  let z := List.replicate n false
  have hz : z.length = n := by simp [z]
  let b := decide (f z ≠ phase z)
  have base : f z = (if b then !(phase z) else phase z) := by
    unfold b
    cases f z <;> cases phase z <;> decide
  refine ⟨b, fun y hy => connected n (fun u => f u = (if b then !(phase u) else phase u))
    ?_ z y hz hy base⟩
  intro u v hu e ih
  rw [h u v hu e,toggles e,ih]
  cases b <;> simp

#print axioms connected
#print axioms edge_constraint
#print axioms sharp_collision
#print axioms one_anchor
#print axioms toggles
#print axioms witness
#print axioms only_two
end Coupling
