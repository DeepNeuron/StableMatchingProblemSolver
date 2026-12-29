import Std

namespace Shared

variable {S A : Type}

def Injective {U V : Type} (f : U → V) := ∀ ⦃x y⦄, f x = f y → x = y

def run {T : Type} (m : T → A → T) (s : T) (w : List A) := w.foldl m s

def separates (m : S → A → S) (cue : S → Bool) :=
  ∀ x y, (∀ w : List A, cue (run m x w) = cue (run m y w)) → x = y

/-- Two states sharing a live register always elicit the same predictions. -/
theorem memory_bound {T : Type} (m : S → A → S) (cue : S → Bool)
    (minimal : separates m cue) (write : S → T) (predict : T → List A → Bool)
    (exactness : ∀ s w, predict (write s) w = cue (run m s w)) :
    Injective write := by
  intro x y h
  apply minimal
  intro w
  rw [← exactness x w, ← exactness y w, h]

def stable (m : S → A → S) (p : S → Bool) :=
  ∀ x y, p x = p y → ∀ a, p (m x a) = p (m y a)

def joint (p q : S → Bool) (s : S) := (p s, q s)

def independent (m : S → A → S) (cue p q : S → Bool) :=
  ∃ (u v : Bool → A → Bool) (read : Bool × Bool → Bool),
    (∀ x a, u (p x) a = p (m x a)) ∧ (∀ x a, v (q x) a = q (m x a)) ∧
    ∀ x w, read (run u (p x) w, run v (q x) w) = cue (run m x w)

theorem local_update (m : S → A → S) (p : S → Bool) (h : stable m p) :
    ∃ u : Bool → A → Bool, ∀ x a, u (p x) a = p (m x a) := by
  classical
  let u := fun b a => if e : ∃ y, p y = b then p (m e.choose a) else false
  refine ⟨u,fun x a => ?_⟩
  have e : ∃ y, p y = p x := ⟨x,rfl⟩
  simp only [u, dif_pos e]
  exact h _ _ e.choose_spec a

theorem track (m : S → A → S) (p : S → Bool) (u : Bool → A → Bool)
    (h : ∀ x a, u (p x) a = p (m x a)) (x : S) (w : List A) :
    run u (p x) w = p (run m x w) := by
  induction w generalizing x with
  | nil => rfl
  | cons a w ih =>
    change run u (u (p x) a) w = p (run m (m x a) w)
    rw [h, ih]

/-- Exact criterion on the minimal behavioral states. The two local encodings
    are fixed functions of the state, with no history-dependent aliases. -/
theorem factor_iff (m : S → A → S) (cue p q : S → Bool) (h : separates m cue) :
    independent m cue p q ↔ stable m p ∧ stable m q ∧ Injective (joint p q) := by
  constructor
  · rintro ⟨u,v,r,l,k,ok⟩
    refine ⟨fun x y e a => ?_, fun x y e a => ?_, ?_⟩
    · rw [← l, ← l, e]
    · rw [← k, ← k, e]
    · exact memory_bound m cue h (joint p q) (fun t w => r (run u t.1 w, run v t.2 w)) ok
  · rintro ⟨hp,hq,inj⟩
    classical
    obtain ⟨u,l⟩ := local_update m p hp
    obtain ⟨v,k⟩ := local_update m q hq
    let r := fun t => if e : ∃ z, joint p q z = t then cue e.choose else false
    have dec (z : S) : r (joint p q z) = cue z := by
      have e : ∃ t, joint p q t = joint p q z := ⟨z,rfl⟩
      simp only [r,dif_pos e]
      exact congrArg cue (inj e.choose_spec)
    refine ⟨u,v,r,l,k,fun x w => ?_⟩
    rw [track m p u l, track m q v k]
    exact dec _

abbrev Cell := Bool × Bool

def flip (s : Cell) (a : Bool) : Cell :=
  if a then (s.1,!s.2) else (!s.1,s.2)
def glow (s : Cell) := !s.1 && !s.2
def patch (x : Cell) : List Bool :=
  (if x.1 then [false] else []) ++ (if x.2 then [true] else [])

theorem flip_minimal : separates flip glow := by
  have test : ∀ x y : Cell, glow (run flip y (patch x)) = decide (x = y) := by
    rintro ⟨a,b⟩ ⟨c,d⟩
    revert a b c d
    decide
  intro x y eq
  have h := eq (patch x)
  rw [test,test] at h
  simpa using h

theorem shared_world : independent flip glow Prod.fst Prod.snd := by
  apply (factor_iff flip glow _ _ flip_minimal).mpr
  refine ⟨?_,?_,fun _ _ h => h⟩
  · unfold stable
    rintro ⟨a,b⟩ ⟨c,d⟩
    revert a b c d
    decide
  · unfold stable
    rintro ⟨a,b⟩ ⟨c,d⟩
    revert a b c d
    decide

theorem three_into_two {T : Type} (f : T → Bool) (x y z : T)
    (xy : x ≠ y) (xz : x ≠ z) (yz : y ≠ z) : ¬ Injective f := by
  intro inj
  have pigeon : ∀ i j k : Bool, i = j ∨ i = k ∨ j = k := by decide
  rcases pigeon (f x) (f y) (f z) with e | e | e
  · exact xy (inj e)
  · exact xz (inj e)
  · exact yz (inj e)

theorem no_solo (write : Cell → Bool) (predict : Bool → List Bool → Bool) :
    ¬ ∀ s w, predict (write s) w = glow (run flip s w) := by
  intro ok
  exact three_into_two write (false,false) (false,true) (true,true)
    (by decide) (by decide) (by decide) (memory_bound flip glow flip_minimal write predict ok)

-- Four-cycle. A central controller (or one old low bit sent per tick) suffices.
def tick (x : Cell) (_ : Unit) : Cell := (!x.1, x.2 != x.1)

theorem tick_minimal : separates tick glow := by
  have finite : ∀ x y : Cell, (∀ i : Fin 4,
      glow (run tick x (List.replicate i.val ())) =
      glow (run tick y (List.replicate i.val ()))) → x = y := by
    rintro ⟨a,b⟩ ⟨c,d⟩
    revert a b c d
    decide
  exact fun x y eq => finite x y (fun _ => eq _)

theorem unary (f : Bool → Bool) (b : Bool) : f (f (f b)) = f b := by
  cases b <;> cases a : f false <;> cases c : f true <;> simp [a,c]

theorem cycle_obstruction (u v : Bool → Unit → Bool) (r : Cell → Bool) (init : Cell → Cell) :
    ¬ ∀ x w, r (run u (init x).1 w, run v (init x).2 w) = glow (run tick x w) := by
  intro h
  have repeat3 (f : Bool → Unit → Bool) (b : Bool) :
      run f b [(),(),()] = run f b [()] := unary (fun x => f x ()) b
  have ne : glow (run tick (true,false) [(),(),()]) ≠
      glow (run tick (true,false) [()]) := by decide
  apply ne
  rw [← h, ← h, repeat3, repeat3]

def carry (s : Cell) (_ : Unit) : Cell :=
  let message := s.1
  (!s.1, s.2 != message)

theorem one_bit_repair (s : Cell) (w : List Unit) :
    run carry s w = run tick s w := rfl

-- Exit protection. A nonconstant common distinction needs independent
-- recoverability from each local register after separation.
def keeps (p need : S → Bool) := ∃ d : Bool → Bool, ∀ x, d (p x) = need x

theorem essential (p need : S → Bool) (h : keeps p need) (i j : S)
    (diff : need i ≠ need j) (x y : S) (eq : need x = need y) : p x = p y := by
  obtain ⟨d,ok⟩ := h
  have cross : d (p i) ≠ d (p j) := by rw [ok,ok]; exact diff
  have dist : d false ≠ d true := by
    cases a : p i <;> cases b : p j <;> simp_all <;> exact Ne.symm cross
  have same : d (p x) = d (p y) := by rw [ok,ok,eq]
  cases a : p x <;> cases b : p y <;> simp_all

theorem common_exit_impossible (p q need : S → Bool) (inj : Injective (joint p q))
    (i j x y : S) (diff : need i ≠ need j) (distinct : x ≠ y) (eq : need x = need y) :
    ¬ (keeps p need ∧ keeps q need) := by
  rintro ⟨left,right⟩
  exact distinct (inj (Prod.ext (essential p need left i j diff x y eq)
    (essential q need right i j diff x y eq)))

theorem portable (p q need : S → Bool) (inj : Injective (joint p q)) :
    ∃ d : Cell → Bool, ∀ x, d (joint p q x) = need x := by
  classical
  let d := fun b => if h : ∃ x, joint p q x = b then need h.choose else false
  refine ⟨d,fun x => ?_⟩
  have e : ∃ z, joint p q z = joint p q x := ⟨x,rfl⟩
  simp only [d,dif_pos e]
  exact congrArg need (inj e.choose_spec)

#print axioms memory_bound
#print axioms local_update
#print axioms track
#print axioms factor_iff
#print axioms flip_minimal
#print axioms shared_world
#print axioms three_into_two
#print axioms no_solo
#print axioms tick_minimal
#print axioms unary
#print axioms cycle_obstruction
#print axioms one_bit_repair
#print axioms essential
#print axioms common_exit_impossible
#print axioms portable

-- Exit game on the two independent flips. The two requests select the
-- first or second coordinate. A portable copy adds the missing coordinate.
def protectedAt (axis copy wanted : Bool) := copy || (axis == wanted)
def covers (axis copyA copyB a b : Bool) :=
  protectedAt axis copyA a && protectedAt (!axis) copyB b

def coord (a : Bool) (s : Cell) := if a then s.2 else s.1

theorem coordinate_exit (axis wanted : Bool) :
    keeps (coord axis) (coord wanted) ↔ axis = wanted := by
  constructor
  · rintro ⟨d,ok⟩
    have h := ok (false,false)
    have i := ok (false,true)
    have j := ok (true,false)
    cases axis <;> cases wanted <;> simp [coord] at h i j ⊢ <;> simp_all
  · rintro rfl
    exact ⟨id,fun _ => rfl⟩

theorem no_copy (a b : Bool) :
    (∃ axis, covers axis false false a b = true) ↔ a ≠ b := by
  revert a b
  decide

theorem robust_minimum (axis u v : Bool) :
    (∀ a b, covers axis u v a b = true) ↔ u = true ∧ v = true := by
  revert axis u v
  decide

theorem ask_either (a b : Bool) :
    covers a false true a b = true ∧ covers (!b) true false a b = true := by
  revert a b
  decide

/-- Robust questions preserve both floors by cases. No distribution over
    worlds and no compensating benefit from the other participant is used. -/
theorem branches {W P : Type} (possible : W → Prop) (answer : W → Bool)
    (left right : P) (ok : P → W → Prop)
    (l : ∀ w, possible w → answer w = false → ok left w)
    (r : ∀ w, possible w → answer w = true → ok right w) :
    ∀ w, possible w → ok (if answer w then right else left) w := by
  intro w h
  cases e : answer w
  · exact l w h e
  · exact r w h e

#print axioms coordinate_exit
#print axioms no_copy
#print axioms robust_minimum
#print axioms ask_either
#print axioms branches
end Shared
