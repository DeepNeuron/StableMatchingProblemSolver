import Std

namespace Generativity
abbrev Edge := Fin 6

def exchange (a b x : Edge) := if x = a then b else if x = b then a else x
def move (i : Edge) := exchange i (i+1)
def target (i : Edge) := exchange i (i+2)
def fits (i j : Edge) : Bool := j == i+1 || i == j+1

-- Follow a tile from its original position through the learner's program.
def run (i j : Edge) (w : List Bool) (x : Edge) :=
  w.foldl (fun p fresh => move (if fresh then j else i) p) x

def solves (i j : Edge) (w : List Bool) := ∃ k, ∀ x, run i j w x = target k x
def can (i j : Edge) := ∃ w : List Bool, w.length ≤ 3 ∧ solves i j w
def orbit (i j x y : Edge) := y = x ∨ y = move i x ∨ y = move j x

set_option maxHeartbeats 4000000

theorem closed (i j x : Edge) (h : fits i j = false) (y : Edge) (o : orbit i j x y)
    (b : Bool) : orbit i j x (move (if b then j else i) y) := by
  rcases o with rfl | rfl | rfl
  · cases b <;> simp [orbit]
  · revert b h x j i
    unfold orbit
    decide
  · revert b h x j i
    unfold orbit
    decide

theorem trapped (i j : Edge) (h : fits i j = false) (x : Edge) (w : List Bool)
    (y : Edge) (o : orbit i j x y) : orbit i j x (run i j w y) := by
  induction w generalizing y with
  | nil => exact o
  | cons b w ih => exact ih _ (closed i j x h y o b)

theorem impossible (i j : Edge) (h : fits i j = false) (w : List Bool) :
    ¬ solves i j w := by
  rintro ⟨k,hk⟩
  have o := trapped i j h k w k (Or.inl rfl)
  rw [hk k] at o
  have far : ∀ a b c : Edge, ¬ orbit a b c (target c c) := by
    unfold orbit
    decide
  exact far i j k o

theorem construction (i j : Edge) (h : fits i j = true) (x : Edge) :
    run i j [false,true,false] x = target (if j = i+1 then i else j) x := by
  revert x h j i
  decide

theorem reachability (i j : Edge) : can i j ↔ fits i j = true := by
  constructor
  · rintro ⟨w,_,s⟩
    cases h : fits i j with
    | false => exact (impossible i j h w s).elim
    | true => rfl
  · intro h
    exact ⟨[false,true,false],by decide,_,construction i j h⟩

theorem prior (i : Edge) (w : List Bool) : ¬ solves i i w := by
  apply impossible
  revert i
  decide

theorem transfer {α : Type} (board : Edge → α) (i j : Edge) (h : fits i j = true)
    (x : Edge) :
    board (run i j [false,true,false] x) =
    board (target (if j = i+1 then i else j) x) := by
  rw [construction i j h]

def offer (model : Edge) : Edge := model+1
def success (i model : Edge) : Bool := fits i (offer model)

theorem accurate (i : Edge) : can i (offer i) := by
  rw [reachability]
  revert i
  decide

def edges : List Edge := [0,1,2,3,4,5]

theorem lottery (i : Edge) :
    (edges.filter (success i)).length = 2 ∧
    (edges.filter (fun j => fits i j && j != i)).length = 2 := by
  revert i
  decide

-- One inaccurate prediction always succeeds. A second one always fails.
theorem wrong (i : Edge) : i+4 ≠ i ∧ success i (i+4) ∧ ¬ success i (i+1) := by
  revert i
  decide

def covered (menu : List Edge) (i : Edge) := menu.any (fits i)

theorem three_insufficient (a b c : Edge) :
    ¬ (∀ i : Edge, covered [a,b,c] i = true) := by
  revert c b a
  decide

theorem four_suffice (i : Edge) : covered [0,1,2,3] i := by
  revert i
  decide

-- Compare two mechanisms. A scheduler may already know the type and
-- supply the same lesson independently of the teacher's model.
def lesson (usesModel : Bool) (i model : Edge) :=
  offer (if usesModel then model else i)
def outcome (usesModel : Bool) (i model : Edge) := fits i (lesson usesModel i model)

theorem same_observed (i : Edge) :
    (lesson true i i, outcome true i i) = (lesson false i i, outcome false i i) := rfl

theorem replaced (i : Edge) :
    (edges.filter (outcome true i)).length = 2 ∧
    (edges.filter (outcome false i)).length = 6 := by
  revert i
  decide

theorem no_decoder : ¬ ∃ d : (Edge → Edge × Bool) → Bool,
    ∀ s, d (fun i => (lesson s i i, outcome s i i)) = s := by
  rintro ⟨d,h⟩
  have e := congrArg d (funext same_observed)
  rw [h,h] at e
  contradiction

theorem mediation (s t : Bool) (i m n : Edge)
    (fixed : lesson s i m = lesson t i n) : outcome s i m = outcome t i n := by
  unfold outcome
  rw [fixed]

-- The pre-assignment forecast is expressed in sixths.
def unexpected (p : Nat) (won : Bool) := decide (p ≤ 2) && won

theorem surprise_gain (i : Edge) :
    unexpected 2 (outcome true i i) = true ∧
    (edges.filter (fun m => unexpected 2 (outcome true i m))).length = 2 ∧
    unexpected 6 (outcome true i i) = false := by
  revert i
  decide

-- In a calibrated low-probability group, at most a third can succeed.
-- Each entry counts successes, then trials, in one calibrated bin.
theorem calibrated_limit (bins : List (Nat × Nat))
    (ok : ∀ z ∈ bins, 3 * z.1 ≤ z.2) :
    3 * (bins.map Prod.fst).sum ≤ (bins.map Prod.snd).sum := by
  induction bins with
  | nil => simp
  | cons z zs ih =>
    have hz := ok z (by simp)
    have rest := ih (fun t ht => ok t (by simp [ht]))
    simp only [List.map_cons, List.sum_cons]
    omega

-- Diagnostic demonstrations have distinct effects even after relabeling
-- the board by any injection.
theorem distinguish {α : Type} (board : Edge → α)
    (inj : ∀ x y, board x = board y → x = y) (i j : Edge)
    (obs : ∀ x, board (move i x) = board (move j x)) : i = j := by
  have h : ∀ x, move i x = move j x := fun x => inj _ _ (obs x)
  have unique : ∀ a b : Edge, (∀ x, move a x = move b x) → a = b := by decide
  exact unique i j h

-- Increasing exact prediction accuracy need not improve lesson choice.
def score (predict : Edge → Edge) :=
  ((edges.filter (fun i => predict i == i)).length,
   (edges.filter (fun i => success i (predict i))).length)

theorem reversal :
    score (fun i => i+4) = (0,6) ∧
    score (fun i => if i = 0 then 0 else if i = 5 then 1 else i+1) = (1,1) := by
  decide

-- Separate follow-up. Require one particular randomly assigned challenge.
def touched (i j x : Edge) := x == i || x == i+1 || x == j || x == j+1

theorem fixed (i j x : Edge) (away : touched i j x = false) (w : List Bool) :
    run i j w x = x := by
  have stay : ∀ b : Bool, move (if b then j else i) x = x := by
    revert away x j i
    decide
  induction w with
  | nil => rfl
  | cons b w ih =>
    change run i j w (move (if b then j else i) x) = x
    rw [stay,ih]

def named (i j k : Edge) := fits i j && k == (if j = i+1 then i else j)

theorem named_iff (i j k : Edge) :
    (∃ w : List Bool, w.length ≤ 3 ∧ ∀ x, run i j w x = target k x) ↔
    named i j k = true := by
  constructor
  · rintro ⟨w,len,h⟩
    have adj := (reachability i j).mp ⟨w,len,k,h⟩
    have moved : ∀ x, target k x ≠ x → touched i j x = true := by
      intro x ne
      cases e : touched i j x with
      | true => rfl
      | false => exact (ne ((h x).symm.trans (fixed i j x e w))).elim
    have unique : ∀ a b c, fits a b = true →
        touched a b c = true → touched a b (c+2) = true → named a b c = true := by decide
    exact unique i j k adj (moved k (by clear moved h; revert k; decide))
      (moved (k+2) (by clear moved h; revert k; decide))
  · intro h
    simp only [named, Bool.and_eq_true, beq_iff_eq] at h
    obtain ⟨adj,rfl⟩ := h
    exact ⟨[false,true,false], by decide, construction i j adj⟩

def draws := edges.flatMap (fun m => edges.map (fun k => (m,k)))
def trial (i : Edge) (informed : Bool) (d : Edge × Edge) :=
  named i (offer (if informed then i else d.1)) d.2

theorem known_policy (i : Edge) :
    draws.length = 36 ∧ (draws.filter (trial i false)).length = 2 ∧
    (draws.filter (trial i true)).length = 6 := by
  revert i
  decide

theorem cost_of_specializing (i : Edge) :
    (draws.filter (fun d => trial i true d && !trial i false d)).length = 5 ∧
    (draws.filter (fun d => !trial i true d && trial i false d)).length = 1 := by
  revert i
  decide

-- Post-audit repair. Preserve a useful lottery offer. Split the remaining
-- offsets evenly between the two possible directions, before seeing k.
def repair (i m : Edge) : Edge :=
  if m = i ∨ m = i+1 ∨ m = i+2 then i+1 else i+5

theorem preserves (i m k : Edge) :
    named i (offer m) k = true → named i (repair i m) k = true := by
  revert k m i
  decide

theorem repaired_counts (i k : Edge) :
    fits i (repair i k) = true ∧
    (edges.filter (fun m => named i (repair i m) k)).length =
      3 * (edges.filter (fun m => named i (offer m) k)).length := by
  revert k i
  decide
#print axioms closed
#print axioms trapped
#print axioms impossible
#print axioms construction
#print axioms reachability
#print axioms prior
#print axioms transfer
#print axioms accurate
#print axioms lottery
#print axioms wrong
#print axioms three_insufficient
#print axioms four_suffice
#print axioms same_observed
#print axioms replaced
#print axioms no_decoder
#print axioms mediation
#print axioms surprise_gain
#print axioms calibrated_limit
#print axioms distinguish
#print axioms reversal
#print axioms fixed
#print axioms named_iff
#print axioms known_policy
#print axioms cost_of_specializing
#print axioms preserves
#print axioms repaired_counts
end Generativity
