import Std

namespace Difference

-- A forecast concerns a conditional response, not the person's next act.
-- A demonstration identifies the preferred format. Test on reversed positions.
def response (format swapped : Bool) := format != swapped

theorem transfer (format swapped : Bool) :
    response (response (response format swapped) swapped) (!swapped) = response format (!swapped) := by
  cases format <;> cases swapped <;> decide

def predicts (format guess : Bool) : Bool := response format true == response guess true

theorem calibration (format guess : Bool) : predicts format guess = true ↔ format = guess := by
  cases format <;> cases guess <;> decide

def gained (old new : Bool) := (!old && new).toNat

theorem accounting (works : Bool → Bool) (old new : Bool) :
    (works new).toNat + gained (works new) (works old) =
    (works old).toNat + gained (works old) (works new) := by
  cases works old <;> cases works new <;> decide

theorem correction (works : Bool → Bool) (truth : Bool) :
    (works truth).toNat > (works (!truth)).toNat ↔
      works truth = true ∧ works (!truth) = false := by
  cases works truth <;> cases works (!truth) <;> decide

theorem reversal (truth : Bool) :
    predicts truth truth = true ∧ predicts truth (!truth) = false ∧
    (truth != truth) = false ∧ ((!truth) != truth) = true := by
  cases truth <;> decide

variable {I : Type}
abbrev Policy (I : Type) := I → Bool

/-- In a free module either keep the old action or exercise the new one.
    This product assumption is deliberately removed in the veto test. -/
def feasible (skills p : Policy I) := ∀ i, p i = true → skills i = true

theorem inclusion (a b : Policy I) :
    (∀ p, feasible a p → feasible b p) ↔ feasible b a := by
  constructor
  · exact fun h => h a (fun _ e => e)
  · exact fun h _ hp i e => h i (hp i e)

theorem strict (a b : Policy I) :
    ((∀ p, feasible a p → feasible b p) ∧ ∃ p, feasible b p ∧ ¬ feasible a p) ↔
    feasible b a ∧ ¬ feasible a b := by
  rw [inclusion]
  constructor
  · rintro ⟨h,p,hb,ha⟩
    exact ⟨h,fun e => ha ((inclusion b a).mpr e p hb)⟩
  · rintro ⟨h,e⟩
    exact ⟨h,b,(fun _ v => v),e⟩

/-- Correcting every forecast under format-sensitive, portable teaching
    strictly expands the menu iff some prior forecast was wrong. -/
theorem aligned_expansion (prior truth : Policy I) :
    ((∀ p, feasible (fun i => predicts (truth i) (prior i)) p →
        feasible (fun i => predicts (truth i) (truth i)) p) ∧
      ∃ p, feasible (fun i => predicts (truth i) (truth i)) p ∧
        ¬ feasible (fun i => predicts (truth i) (prior i)) p) ↔
      ∃ i, truth i ≠ prior i := by
  rw [strict]
  constructor
  · rintro ⟨_,bad⟩
    apply Classical.byContradiction
    intro nope
    exact bad (fun i _ => (calibration _ _).mpr
      (Classical.byContradiction (fun ne => nope ⟨i,ne⟩)))
  · rintro ⟨i,ne⟩
    exact ⟨fun _ _ => (calibration _ _).mpr rfl,
      fun h => ne ((calibration _ _).mp (h i ((calibration _ _).mpr rfl)))⟩

-- An arbitrary-length witness on the fixed n modules. Each side starts
-- with the opposite prior. Their adopted alternatives are distinct.
def stage (n t : Nat) := List.replicate t true ++ List.replicate (n-t) false

def correct (truth : Bool) (xs : List Bool) :=
  (xs.map fun seen => (predicts truth (if seen then truth else !truth)).toNat).sum

def enact (signature active : Bool) : Option Bool := if active then some signature else none

def distance (xs : List Bool) :=
  (xs.map fun active => (enact true active != enact false active).toNat).sum

def menus : List Bool → List (List Bool)
  | [] => [[]]
  | b::bs => (menus bs).map (false :: ·) ++
      (if b then (menus bs).map (true :: ·) else [])

theorem unique_menus (xs : List Bool) : (menus xs).Nodup := by
  induction xs with
  | nil => simp [menus]
  | cons b xs ih =>
    unfold List.Nodup at *
    cases b <;> simp [menus,List.pairwise_append,List.pairwise_map,ih]

theorem menu_count (xs : List Bool) : (menus xs).length = 2 ^ (xs.map Bool.toNat).sum := by
  induction xs with
  | nil => rfl
  | cons b xs ih =>
    cases b <;> simp [menus,ih,Nat.add_comm 1,Nat.pow_succ,Nat.mul_two]

theorem trajectory (n t : Nat) (h : t ≤ n) :
    (stage n t).length = n ∧ correct false (stage n t) = t ∧
    correct true (stage n t) = t ∧ distance (stage n t) = t ∧
    (menus (stage n t)).length = 2^t := by
  have sums (k r : Nat) : (List.replicate k 1 ++ List.replicate r 0).sum = k := by
    induction k with
    | zero =>
      induction r with
      | zero => rfl
      | succ r ih => simp [List.replicate_succ] at ih ⊢
    | succ k ih => simp [List.replicate_succ,ih,Nat.add_comm]
  have distinct : (some true != some false).toNat = 1 := by decide
  have basic (k r : Nat) :
      correct false (stage (k+r) k) = k ∧ correct true (stage (k+r) k) = k ∧
      distance (stage (k+r) k) = k ∧ ((stage (k+r) k).map Bool.toNat).sum = k := by
    simp [stage,correct,predicts,response,distance,enact,List.map_replicate,distinct,sums]
  have shape : t+(n-t) = n := by omega
  have b := basic t (n-t)
  rw [shape] at b
  refine ⟨by simp [stage,shape], b.1,b.2.1,b.2.2.1,?_⟩
  rw [menu_count,b.2.2.2]

theorem accelerating (t : Nat) :
    2^(t+2) - 2^(t+1) > 2^(t+1) - 2^t := by
  have pos : 0 < 2^t := Nat.pow_pos (by decide)
  rw [Nat.pow_succ,Nat.pow_succ]
  omega

-- A projected test asks if some executable whole policy extends a
-- partial assignment. Different projections can use different witnesses.
def agrees (mask : I → Prop) (x y : Policy I) := ∀ i, mask i → x i = y i
def veto (block : I → Prop) (target p : Policy I) := ¬ agrees block p target
def passes (menu : Policy I → Prop) (mask : I → Prop) :=
  ∀ p, ∃ q, menu q ∧ agrees mask q p

/-- A forbidden partial assignment is detected exactly when the probe
    covers every coordinate in that assignment. -/
theorem veto_boundary (block mask : I → Prop) (target : Policy I) :
    passes (veto block target) mask ↔ ∃ i, block i ∧ ¬ mask i := by
  constructor
  · intro h
    obtain ⟨q,allowed,same⟩ := h target
    apply Classical.byContradiction
    intro none
    apply allowed
    intro i hi
    apply same
    exact Classical.byContradiction (fun hn => none ⟨i,hi,hn⟩)
  · rintro ⟨i,hi,missing⟩ p
    classical
    refine ⟨(fun j => if j = i then !(target i) else p j),?_,?_⟩
    · intro same
      have bad := same i hi
      simp at bad
    · intro j hj
      have ne : j ≠ i := fun e => missing (e ▸ hj)
      simp [ne]

def allMasks (tests : (I → Prop) → Prop) (menu : Policy I → Prop) :=
  ∀ mask, tests mask → passes menu mask

/-- A lower-order audit suffices only with a coverage hypothesis on denials. -/
def covered (tests : (I → Prop) → Prop) (menu : Policy I → Prop) :=
  ∀ p, ¬ menu p → ∃ mask, tests mask ∧ ∀ q, agrees mask q p → ¬ menu q

theorem certificate (tests : (I → Prop) → Prop) (menu : Policy I → Prop)
    (prior : covered tests menu) :
    allMasks tests menu ↔ ∀ p, menu p := by
  constructor
  · intro ok p
    apply Classical.byContradiction
    intro bad
    obtain ⟨m,t,deny⟩ := prior p bad
    obtain ⟨q,yes,same⟩ := ok m t p
    exact deny q same yes
  · exact fun h _ _ p => ⟨p,h p,fun _ _ => rfl⟩

theorem proper_blind (target : Policy I) :
    allMasks (fun m => ∃ i, ¬m i) (veto (fun _ => True) target) ∧
    ¬ veto (fun _ => True) target target := by
  refine ⟨?_,fun h => h (fun _ _ => rfl)⟩
  rintro mask ⟨i,hi⟩
  exact (veto_boundary _ _ _).mpr ⟨i,trivial,hi⟩

/-- An unobserved motive has no decoder even when the entire menu is known. -/
theorem motive_limit {E : Type} (e : E) :
    ¬ ∃ classify : E → Bool, ∀ intention : Bool, classify e = intention := by
  rintro ⟨f,h⟩
  exact Bool.false_ne_true ((h false).symm.trans (h true))

-- Removing a peer gate while keeping resources fixed separates two specific
-- mechanisms, but does not read anyone's unobserved purpose.
def access (resource withholding independent anyAdoption : Bool) :=
  anyAdoption || (resource && (independent || !withholding))

theorem observational_twins :
    (∀ adopt, access true true false adopt = access false false false adopt) ∧
    access true true true false ≠ access false false true false := by decide

theorem no_observational_rule :
    ¬ ∃ classify : (Bool → Bool) → Bool, ∀ r w : Bool, classify (access r w false) = w := by
  rintro ⟨d,h⟩
  have eq := congrArg d (funext observational_twins.1)
  rw [h,h] at eq
  contradiction

theorem free_branch (guess : Bool) : ∃ available : Bool, available ≠ guess :=
  ⟨!guess, by cases guess <;> decide⟩

#print axioms transfer
#print axioms calibration
#print axioms accounting
#print axioms correction
#print axioms reversal
#print axioms inclusion
#print axioms strict
#print axioms aligned_expansion
#print axioms unique_menus
#print axioms menu_count
#print axioms trajectory
#print axioms accelerating
#print axioms veto_boundary
#print axioms certificate
#print axioms proper_blind
#print axioms motive_limit
#print axioms observational_twins
#print axioms no_observational_rule
#print axioms free_branch

-- Additional same-question comparison. Unlike enacted distance and format
-- predictions, these triples refer to the same decision with the same labels.
abbrev Answer := Bool × Bool × Bool
def baseline (r : Answer) := (r.1 != r.2.1).toNat
def error (r : Answer) := (r.2.2 != r.2.1).toNat
def correctionCount (r : Answer) := ((r.1 != r.2.1) && (r.2.2 == r.2.1)).toNat
def departure (r : Answer) := ((r.1 == r.2.1) && (r.2.2 != r.2.1)).toNat

theorem projection_identity (rows : List Answer) :
    (rows.map baseline).sum + (rows.map departure).sum =
    (rows.map error).sum + (rows.map correctionCount).sum := by
  have per (r : Answer) : baseline r + departure r = error r + correctionCount r := by
    rcases r with ⟨a,b,c⟩
    revert a b c
    decide
  induction rows with
  | nil => rfl
  | cons r rows ih =>
    simp only [List.map_cons,List.sum_cons]
    have eq := per r
    omega

theorem projection_lift (before after : List Answer)
    (apart : (before.map baseline).sum < (after.map baseline).sum)
    (better : (after.map error).sum < (before.map error).sum) :
    (before.map correctionCount).sum + (after.map departure).sum <
    (after.map correctionCount).sum + (before.map departure).sum := by
  have a := projection_identity before
  have b := projection_identity after
  omega

/-- A fixed opposite-answer rule scores exactly the disagreement count.
    Both curves can rise without any change to the predictor. -/
theorem opposite (own peer : Bool) :
    ((!own) == peer).toNat = (own != peer).toNat := by
  cases own <;> cases peer <;> decide

#print axioms opposite
#print axioms projection_identity
#print axioms projection_lift
end Difference
