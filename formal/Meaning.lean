import Std

namespace Meaning

variable {S O : Type}

/-- Each Boolean action belongs to just one participant. -/
def play (step : S → Bool → S) (x : S) : List Bool → S
  | [] => x
  | a :: w => play step (step x a) w

def pooled (step : S → Bool → S) (cue : S → O) (x y : S) :=
  ∀ a k, cue (play step x (List.replicate k a)) = cue (play step y (List.replicate k a))

def joint (step : S → Bool → S) (cue : S → O) (x y : S) :=
  ∀ w, cue (play step x w) = cue (play step y w)

def gain (step : S → Bool → S) (cue : S → O) :=
  ∃ x y, pooled step cue x y ∧ ¬ joint step cue x y

def closed (step : S → Bool → S) (cue : S → O) :=
  ∀ x y, pooled step cue x y → ∀ a, pooled step cue (step x a) (step y a)

theorem retains (step : S → Bool → S) (cue : S → O) (x y : S)
    (h : joint step cue x y) : pooled step cue x y :=
  fun a k => h (List.replicate k a)

theorem sufficient (step : S → Bool → S) (cue : S → O) (h : closed step cue)
    (x y : S) (eq : pooled step cue x y) : joint step cue x y := by
  intro w
  induction w generalizing x y with
  | nil => exact eq false 0
  | cons a w ih => exact ih _ _ (h x y eq a)

/-- A strict joint distinction exists exactly when the pooled equivalence
    fails to survive one allowed action. -/
theorem gain_iff (step : S → Bool → S) (cue : S → O) :
    gain step cue ↔ ¬ closed step cue := by
  constructor
  · rintro ⟨x,y,p,d⟩ h
    exact d (sufficient step cue h x y p)
  · intro h
    apply Classical.byContradiction
    intro ng
    apply h
    intro x y p a b k
    apply Classical.byContradiction
    intro ne
    exact ng ⟨x,y,p,fun j => ne (j (a :: List.replicate k b))⟩

/-- If novelty exists anywhere, some pooled pair already has a witness
    with just one change of operator. The pair may change. -/
theorem handoff (step : S → Bool → S) (cue : S → O) (h : gain step cue) :
    ∃ x y a b k, pooled step cue x y ∧ a ≠ b ∧ 0 < k ∧
      cue (play step x (a :: List.replicate k b)) ≠
      cue (play step y (a :: List.replicate k b)) := by
  apply Classical.byContradiction
  intro noneFound
  apply (gain_iff step cue).mp h
  intro x y p a b k
  by_cases eq : a = b
  · subst b
    have same := p a (k+1)
    rw [List.replicate_succ,play,play] at same
    exact same
  cases k with
  | zero => exact p a 1
  | succ k =>
    apply Classical.byContradiction
    intro ne
    exact noneFound ⟨x,y,a,b,k+1,p,eq,Nat.succ_pos _,ne⟩

/-- Even an arbitrary decoder of the entire two-column solo archive must
    give the same answer on an old equivalence class. -/
def archive (step : S → Bool → S) (cue : S → O) (x : S) (a : Bool) (k : Nat) :=
  cue (play step x (List.replicate k a))

theorem no_decoder (step : S → Bool → S) (cue : S → O) (h : gain step cue) :
    ¬ ∃ d : (Bool → Nat → O) → List Bool → O,
        ∀ x w, d (archive step cue x) w = cue (play step x w) := by
  obtain ⟨x,y,p,ne⟩ := h
  have eq : archive step cue x = archive step cue y := funext fun a => funext (p a)
  rintro ⟨d,correct⟩
  apply ne
  intro w
  rw [← correct x w, ← correct y w, eq]

/-- A battery of tests that preserves the cue and is stable under both
    actions predicts every finite continuation. -/
theorem battery {L : Type} (step : S → Bool → S) (cue : S → O) (label : S → L)
    (out : ∀ x y, label x = label y → cue x = cue y)
    (extend : ∀ x y, label x = label y → ∀ a, label (step x a) = label (step y a))
    (x y : S) (eq : label x = label y) : joint step cue x y := by
  intro w
  induction w generalizing x y with
  | nil => exact out x y eq
  | cons a w ih => exact ih _ _ (extend x y eq a)

-- A counter can be lowered only by the participant whose bit matches its parity.
def turn (n : Nat) : Bool := decide (n % 2 = 1)
def lower (n : Nat) (a : Bool) := if turn n = a then n - 1 else n
def lamp (n : Nat) := decide (n = 0)
def route : Nat → List Bool
  | 0 => []
  | n+1 => turn (n+1) :: route n

theorem repeat_stalls (n : Nat) (a : Bool) :
    lower (lower n a) a = lower n a := by
  cases a <;> simp [lower,turn] <;> split <;> intro hypothesis <;> omega

theorem repeated (n k : Nat) (a : Bool) :
    play lower n (List.replicate (k+1) a) = lower n a := by
  induction k generalizing n with
  | zero => rfl
  | succ k ih => rw [List.replicate_succ,play,ih,repeat_stalls]

theorem solo_dark (n : Nat) (h : 2 ≤ n) (a : Bool) (k : Nat) :
    lamp (play lower n (List.replicate k a)) = false := by
  cases k with
  | zero => simp [play,lamp]; omega
  | succ k => rw [repeated]; simp [lamp,lower]; split <;> omega

theorem speed (n : Nat) (w : List Bool) :
    n ≤ play lower n w + w.length := by
  induction w generalizing n with
  | nil => simp [play]
  | cons a w ih =>
    rw [play,List.length_cons]
    have h := ih (lower n a)
    have one : n ≤ lower n a + 1 := by unfold lower; split <;> omega
    omega

theorem arrives (n : Nat) : (route n).length = n ∧ play lower n (route n) = 0 := by
  induction n with
  | zero => exact ⟨rfl,rfl⟩
  | succ n ih => simp [route,play,lower,ih.1,ih.2]

/-- No fixed finite depth suffices across all such systems, even when
    neither solo archive can improve after its first action. -/
theorem delay (n : Nat) (h : 2 ≤ n) :
    pooled lower lamp n (n+1) ∧
    (∀ w : List Bool, w.length < n → lamp (play lower n w) = lamp (play lower (n+1) w)) ∧
    ∃ w : List Bool, w.length = n ∧ lamp (play lower n w) ≠ lamp (play lower (n+1) w) := by
  refine ⟨fun a k => (solo_dark n h a k).trans (solo_dark (n+1) (by omega) a k).symm, ?_, ?_⟩
  · intro w hw
    have hx := speed n w
    have hy := speed (n+1) w
    have p : play lower n w ≠ 0 := by omega
    have q : play lower (n+1) w ≠ 0 := by omega
    simp [lamp,p,q]
  · obtain ⟨len,last⟩ := arrives n
    have bound := speed (n+1) (route n)
    have q : play lower (n+1) (route n) ≠ 0 := by omega
    exact ⟨route n,len,by simp [lamp,last,q]⟩

#print axioms retains
#print axioms sufficient
#print axioms gain_iff
#print axioms handoff
#print axioms no_decoder
#print axioms battery
#print axioms repeat_stalls
#print axioms repeated
#print axioms solo_dark
#print axioms speed
#print axioms arrives
#print axioms delay
-- Eight aligned resets. A and B swap disjoint pairs within their own maps.
-- The second world isolates 3 by deleting its two incident edges.
abbrev Anchor := Fin 8
def lit (x : Anchor) : Bool := decide (x.val = 0)
def linked (x : Anchor) (a : Bool) : Anchor :=
  if a then #[2,3,0,1,6,7,4,5][x.val]'(by exact x.isLt)
  else #[1,0,3,2,5,4,7,6][x.val]'(by exact x.isLt)
def isolated (x : Anchor) (a : Bool) : Anchor :=
  if x.val = 3 ∨ (linked x a).val = 3 then x else linked x a

theorem two_steps (x : Anchor) (a : Bool) :
    linked (linked x a) a = x ∧ isolated (isolated x a) a = x ∧
    lit (linked x a) = lit (isolated x a) := by
  revert x a
  decide

theorem identical_archives (x : Anchor) : archive linked lit x = archive isolated lit x := by
  funext a k
  unfold archive
  induction k using Nat.strongRecOn with
  | ind k ih =>
    match k with
    | 0 => rfl
    | 1 => exact (two_steps x a).2.2
    | k+2 =>
      rw [List.replicate_succ,List.replicate_succ,play,play,play,play,
          (two_steps x a).1,(two_steps x a).2.1]
      exact ih k (by omega)

theorem different_ontologies :
    ¬ joint linked lit 3 7 ∧ joint isolated lit 3 7 := by
  constructor
  · intro h
    have ne : lit (play linked 3 [false,true]) ≠ lit (play linked 7 [false,true]) := by decide
    exact ne (h [false,true])
  · let group := fun x : Anchor => min x.val 3
    have out : ∀ x y, group x = group y → lit x = lit y := by decide
    have transition : ∀ x y, group x = group y →
        ∀ a, group (isolated x a) = group (isolated y a) := by decide
    exact battery isolated lit group out transition 3 7 (by decide)

theorem no_archive_classifier :
    ¬ ∃ d : (Anchor → Bool → Nat → Bool) → Prop,
      ∀ m : Anchor → Bool → Anchor, d (archive m lit) ↔ joint m lit 3 7 := by
  rintro ⟨d,h⟩
  have eq : archive linked lit = archive isolated lit := funext identical_archives
  have good := (h isolated).mpr different_ontologies.2
  rw [← eq] at good
  exact different_ontologies.1 ((h linked).mp good)

#print axioms two_steps
#print axioms identical_archives
#print axioms different_ontologies
#print axioms no_archive_classifier

/-- A turn by one operator exposes a distinction along the other's axis. -/
def axis (m : S → Bool → S) (c : S → O) (a : Bool) (x y : S) :=
  (∀ k, archive m c x a k = archive m c y a k) ∧ ¬ pooled m c x y

theorem moves_past (m : S → Bool → S) (comm : ∀ x a b, m (m x a) b = m (m x b) a)
    (x : S) (a : Bool) (w : List Bool) :
    play m (m x a) w = m (play m x w) a := by
  induction w generalizing x with
  | nil => rfl
  | cons b w ih => rw [play, comm, ih, play]

theorem two_axes (m : S → Bool → S) (c : S → O)
    (comm : ∀ x a b, m (m x a) b = m (m x b) a) (h : gain m c) :
    ∃ a b u v r s, a ≠ b ∧ axis m c a u v ∧ axis m c b r s := by
  obtain ⟨x,y,a,b,k,p,ab,_,ne⟩ := handoff m c h
  let w := List.replicate k b
  refine ⟨a,b,m x a,m y a,play m x w,play m y w,ab,⟨?_,?_⟩,?_,?_⟩
  · intro j
    have e := p a (j+1)
    rw [List.replicate_succ,play,play] at e
    exact e
  · exact fun q => ne (q b k)
  · intro j
    have e := p b (k+j)
    have reps (n : Nat) : List.replicate (n+j) b = List.replicate n b ++ List.replicate j b := by
      induction n with
      | zero => simp
      | succ n ih => rw [Nat.succ_add,List.replicate_succ,ih,List.replicate_succ,List.cons_append]
    rw [reps] at e
    have append (z : S) (i t : List Bool) : play m z (i ++ t) = play m (play m z i) t := by
      induction i generalizing z with
      | nil => rfl
      | cons d i ih => exact ih (m z d)
    rw [append, append] at e
    exact e
  · intro q
    apply ne
    rw [play,play,moves_past m comm,moves_past m comm]
    exact q a 1

theorem nonconstant (m : S → Bool → S) (c : S → O) (h : gain m c) (u : S) :
    ∃ z, c z ≠ c u := by
  obtain ⟨x,y,_,ne⟩ := h
  apply Classical.byContradiction
  intro no
  have eq (z : S) : c z = c u := Classical.byContradiction (fun d => no ⟨z,d⟩)
  exact ne (fun w => (eq _).trans (eq _).symm)

/-- At least three pooled categories are needed in any positive example. -/
theorem three_classes (m : S → Bool → S) (c : S → O) (h : gain m c)
    (f : S → Fin 2) (faithful : ∀ x y, f x = f y → pooled m c x y) : False := by
  obtain ⟨x,y,a,b,k,p,_,_,ne⟩ := handoff m c h
  obtain ⟨z,d⟩ := nonconstant m c h (m x a)
  have uv : f (m x a) ≠ f (m y a) := fun e => ne (faithful _ _ e b k)
  have eq : c (m x a) = c (m y a) := p a 1
  have card : ∀ u v w : Fin 2, u ≠ v → w = u ∨ w = v := by decide
  rcases card _ _ (f z) uv with e | e
  · exact d (faithful _ _ e a 0)
  · exact d ((faithful _ _ e a 0).trans eq.symm)

-- Two differently oriented edges can share at most one endpoint.
private theorem small (i j k l z : Fin 3) (ij : i ≠ j) (kl : k ≠ l)
    (h : ¬ (i = k ∧ j = l)) (g : ¬ (i = l ∧ j = k)) :
    (i = k ∨ i = l ∨ j = k ∨ j = l) ∧ (z = i ∨ z = j ∨ z = k ∨ z = l) := by
  revert i j k l z
  decide

/-- With commuting actions there must be at least four pooled categories. -/
theorem four_classes (m : S → Bool → S) (c : S → O)
    (comm : ∀ x a b, m (m x a) b = m (m x b) a) (h : gain m c)
    (f : S → Fin 3) (faithful : ∀ x y, f x = f y → pooled m c x y) : False := by
  obtain ⟨a,b,u,v,r,s,ab,⟨row,d⟩,⟨col,e⟩⟩ := two_axes m c comm h
  have mismatch (x y : S) (edge : ∀ k, archive m c x b k = archive m c y b k)
      (t : f u = f x ∧ f v = f y) : False := by
    apply d
    intro q k
    have either : ∀ i j t : Bool, i ≠ j → t = i ∨ t = j := by decide
    have casesAB := either a b q ab
    rcases casesAB with rfl | rfl
    · exact row k
    · exact (faithful _ _ t.1 _ k).trans ((edge k).trans (faithful _ _ t.2 _ k).symm)
  obtain ⟨z,other⟩ := nonconstant m c h u
  obtain ⟨overlap,cover⟩ := small _ _ _ _ (f z) (fun t => d (faithful u v t))
    (fun t => e (faithful r s t)) (mismatch r s col) (mismatch s r (fun k => (col k).symm))
  have out {i j : S} (t : f i = f j) : c i = c j := faithful i j t a 0
  have uv : c u = c v := row 0
  have rs : c r = c s := col 0
  have ur : c u = c r := by
    rcases overlap with t | t | t | t
    · exact out t
    · exact (out t).trans rs.symm
    · exact uv.trans (out t)
    · exact uv.trans ((out t).trans rs.symm)
  apply other
  rcases cover with t | t | t | t
  · exact out t
  · exact (out t).trans uv.symm
  · exact (out t).trans ur.symm
  · exact (out t).trans (ur.trans rs).symm

#print axioms moves_past
#print axioms two_axes
#print axioms nonconstant
#print axioms three_classes
#print axioms four_classes

-- Both minima are attained. A positive instance splits a pooled class,
-- so it needs at least one more state than the number of pooled classes.
def five (x : Fin 5) (a : Bool) : Fin 5 :=
  if a then #[2,3,2,3,4][x.val]'(by exact x.isLt)
  else #[1,1,3,3,4][x.val]'(by exact x.isLt)

def four (x : Fin 4) (a : Bool) : Fin 4 :=
  if a then #[0,0,2,2][x.val]'(by exact x.isLt)
  else #[0,1,1,3][x.val]'(by exact x.isLt)

theorem idempotent_gain (m : S → Bool → S) (c : S → O) (x y : S)
    (repeatOnce : ∀ z a, m (m z a) a = m z a)
    (now : c x = c y) (once : ∀ a, c (m x a) = c (m y a))
    (twice : c (m (m x false) true) ≠ c (m (m y false) true)) : gain m c := by
  have rep (z : S) (a : Bool) (k : Nat) :
      play m z (List.replicate (k+1) a) = m z a := by
    induction k generalizing z with
    | zero => rfl
    | succ k ih => rw [List.replicate_succ, play, ih, repeatOnce]
  refine ⟨x,y,?_,fun h => twice (h [false,true])⟩
  intro a k
  cases k with
  | zero => exact now
  | succ k => rw [rep,rep]; exact once a

theorem minimum_general : gain four (fun x => decide (x.val = 0)) :=
  idempotent_gain _ _ 2 3 (by decide) (by decide) (by decide) (by decide)

theorem minimum_commuting :
    (∀ x a b, five (five x a) b = five (five x b) a) ∧
    gain five (fun x => decide (x.val = 3)) :=
  ⟨by decide, idempotent_gain _ _ 0 4 (by decide) (by decide) (by decide) (by decide)⟩

#print axioms idempotent_gain
#print axioms minimum_general
#print axioms minimum_commuting
end Meaning
