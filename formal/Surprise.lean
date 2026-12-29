import Std

namespace Surprise

/-- On the same binary event, use units of 1/16 for probabilities and
    1/256 for mean squared prediction loss. -/
def direct (k q : Nat) := k * (16-q)^2 + (16-k) * q^2
def spread (k : Nat) := k * (16-k)
def excess (k q : Nat) := (k-q)^2 + (q-k)^2
def hit (k : Nat) := max k (16-k)
def guessed (k q : Nat) := if 8 < q then k else 16-k

set_option maxHeartbeats 2000000 in
theorem decompose (k q : Fin 17) :
    direct k.val q.val = 16 * (spread k.val + excess k.val q.val) := by
  revert k q
  decide

theorem optimum (k q : Nat) : guessed k q ≤ hit k := by
  unfold guessed hit
  split <;> omega

theorem truthful (k : Nat) : guessed k k = hit k := by
  unfold guessed hit
  split <;> omega

/-- Revealing a signal can never lower the optimal number of correct
    forecasts on the same population. Each cell gives the two outcome counts. -/
theorem refine (cells : List (Nat × Nat)) :
    max (cells.map Prod.fst).sum (cells.map Prod.snd).sum ≤
      (cells.map (fun c => max c.1 c.2)).sum := by
  induction cells with
  | nil => simp
  | cons c cells ih =>
    simp only [List.map_cons, List.sum_cons]
    omega

def reply (key : Bool) (mode : Fin 4) : Bool :=
  if mode.val = 0 then false else if mode.val = 1 then true else key

def mass (varied key : Bool) : Nat :=
  if varied then (if key then 12 else 4) else (if key then 3 else 1)

def estimate (varied : Bool) (seen : Option Bool) : Nat :=
  match seen with
  | none => if varied then 8 else 2
  | some b => mass varied b

theorem transfer (key : Bool) : reply key 2 = reply key 3 := rfl

theorem same_target (key : Bool) :
    let old := mass false key
    let new := mass true key
    let prior := estimate false none
    let learned := estimate true (some (reply key 2))
    excess new learned < excess old prior ∧
    hit new < hit old ∧ guessed new learned < guessed old prior ∧
    direct old prior < direct new learned ∧
    direct new learned < direct new (estimate true none) := by
  revert key
  decide

/-- An update on one context strictly changes all three panel totals,
    whatever is happening in the other unchanged contexts. -/
theorem panel_step (key : Bool) (restLoss restHit restRaw : Nat) :
    let old := mass false key
    let new := mass true key
    let prior := estimate false none
    let learned := estimate true (some (reply key 2))
    restLoss + excess new learned < restLoss + excess old prior ∧
    restHit + hit new < restHit + hit old ∧
    restRaw + direct old prior < restRaw + direct new learned := by
  exact ⟨Nat.add_lt_add_left (same_target key).1 _,
    Nat.add_lt_add_left (same_target key).2.1 _,
    Nat.add_lt_add_left (same_target key).2.2.2.1 _⟩

abbrev Action := Bool × Bool
abbrev State := Int × Bool

/-- Ordered with the participant being checked first. The floor applies to
    the net end-of-round balance, including that round's replenishment. -/
def step (cap cost : Int) (s : State) (a : Action) : State :=
  let on := a.1 && a.2
  let charge := if on && !s.2 then cost else 0
  (min cap (s.1 + 2 - (if a.1 then 1 else 0) - charge), on)

def run (cap cost : Int) (s : State) (w : List Action) :=
  w.foldl (step cap cost) s

def safe (cap cost : Int) :=
  ∀ w : List Action, 0 ≤ (run cap cost (cap,false) w).1

def invariant (cap cost : Int) (s : State) :=
  cap - (if s.2 then max 0 (cost-1) else 0) ≤ s.1

theorem preserve (cap cost : Int) (hc : cost ≤ 2) (s : State) (a : Action)
    (ok : invariant cap cost s) : invariant cap cost (step cap cost s a) := by
  rcases s with ⟨b,p⟩
  rcases a with ⟨x,y⟩
  cases p <;> cases x <;> cases y <;> simp [invariant,step] at ok ⊢ <;> omega

theorem reserve_bound (cap cost : Int) (hc : cost ≤ 2) (s : State)
    (ok : invariant cap cost s) (w : List Action) :
    invariant cap cost (run cap cost s w) := by
  induction w generalizing s with
  | nil => exact ok
  | cons a w ih => exact ih _ (preserve cap cost hc s a ok)

theorem viable (cap cost : Int) (hc : cost ≤ 2) (room : max 0 (cost-1) ≤ cap) :
    safe cap cost := by
  intro w
  have h := reserve_bound cap cost hc (cap,false) (by simp [invariant]) w
  unfold invariant at h
  split at h <;> omega

def drain : Nat → List Action
  | 0 => []
  | n+1 => (true,true) :: (true,false) :: drain n

theorem repeat_loss (cap cost b : Int) (hc : 2 < cost) (n : Nat) :
    (run cap cost (b,false) (drain n)).1 ≤ b - (n : Int) := by
  induction n generalizing b with
  | zero => simp [drain,run]
  | succ n ih =>
    let next := min cap (min cap (b+2-1-cost)+2-1-0)
    have le : next ≤ b-1 := by unfold next; omega
    have bound := ih next
    change (run cap cost (next,false) (drain n)).1 ≤ _
    omega

theorem boundary (cap cost : Int) :
    safe cap cost ↔ cost ≤ 2 ∧ max 0 (cost-1) ≤ cap := by
  constructor
  · intro h
    have initial := h []
    have first := h [(true,true)]
    simp [run,step] at initial first
    refine ⟨?_, by omega⟩
    apply Int.le_of_not_gt
    intro bad
    have loss := repeat_loss cap cost cap bad (cap.toNat+1)
    have valid := h (drain (cap.toNat+1))
    omega
  · rintro ⟨hc,room⟩
    exact viable cap cost hc room

def exchange (a : Action) : Action := (a.2,a.1)

theorem mutual_boundary (a b c d : Int) :
    (∀ w : List Action, 0 ≤ (run a c (a,false) w).1 ∧
     0 ≤ (run b d (b,false) (w.map exchange)).1) ↔
    (c ≤ 2 ∧ max 0 (c-1) ≤ a) ∧ (d ≤ 2 ∧ max 0 (d-1) ≤ b) := by
  rw [← boundary,← boundary]
  constructor
  · intro h
    refine ⟨fun w => (h w).1,fun w => ?_⟩
    have twice : (w.map exchange).map exchange = w := by
      induction w with
      | nil => rfl
      | cons x w ih => simp [exchange] at ih ⊢; exact ih
    have ok := (h (w.map exchange)).2
    rw [twice] at ok
    exact ok
  · exact fun ⟨l,r⟩ w => ⟨l w,r _⟩

-- Identical natural actions, different control over a counterfactual refusal.
def execute (veto : Bool) (request : Option Bool) (defaultChoice : Bool) :=
  if veto then defaultChoice else request.getD defaultChoice

theorem same_public (x : Bool) : execute true none x = execute false none x := rfl

theorem control (veto : Bool) :
    (∀ x y, execute veto (some y) x = y) ↔ veto = false := by
  revert veto
  decide

theorem no_action_decoder :
    ¬ ∃ d : (Bool → Bool) → Bool, ∀ v, d (execute v none) = v := by
  rintro ⟨d,h⟩
  have eq := congrArg d (funext same_public)
  rw [h,h] at eq
  contradiction

#print axioms decompose
#print axioms optimum
#print axioms truthful
#print axioms refine
#print axioms transfer
#print axioms same_target
#print axioms panel_step
#print axioms preserve
#print axioms reserve_bound
#print axioms viable
#print axioms repeat_loss
#print axioms boundary
#print axioms mutual_boundary
#print axioms same_public
#print axioms control
#print axioms no_action_decoder

-- Follow-up. With cost 3, the alternating sequence reaches the earliest
-- possible violation. The potential accounts for a recent joint start.
def potential (s : State) : Int := 2*s.1 + if s.2 then 3 else 0

theorem potential_step (cap : Int) (s : State) (a : Action) :
    min (2*cap) (potential s - 1) ≤ potential (step cap 3 s a) := by
  rcases s with ⟨b,p⟩
  rcases a with ⟨x,y⟩
  cases p <;> cases x <;> cases y <;> simp [potential,step] <;> omega

theorem potential_path (cap : Int) (w : List Action) (s : State) :
    min (2*cap) (potential s) - (w.length : Int) ≤ potential (run cap 3 s w) := by
  induction w generalizing s with
  | nil => simp [run]; omega
  | cons a w ih =>
    change _ ≤ potential (run cap 3 (step cap 3 s a) w)
    have one := potential_step cap s a
    have rest := ih (step cap 3 s a)
    rw [List.length_cons]
    omega

theorem before_failure (cap : Int) (w : List Action)
    (short : (w.length : Int) < 2*cap-1) :
    0 ≤ (run cap 3 (cap,false) w).1 := by
  have h := potential_path cap w (cap,false)
  simp [potential] at h
  split at h <;> omega

theorem drain_off (cap cost b : Int) (n : Nat) :
    (run cap cost (b,false) (drain n)).2 = false := by
  induction n generalizing b with
  | zero => rfl
  | succ k ih => exact ih (min cap (min cap (b+2-1-cost)+2-1-0))

theorem failure_at (n : Nat) :
    let cap : Int := (n : Int)+1
    let w := drain n ++ [(true,true)]
    (w.length : Int) = 2*cap-1 ∧ (run cap 3 (cap,false) w).1 < 0 := by
  have len : (drain n).length = 2*n := by
    induction n with
    | zero => rfl
    | succ k ih => simp only [drain,List.length_cons,ih]; omega
  let cap := (n : Int)+1
  have b := repeat_loss cap 3 cap (by decide) n
  have off := drain_off cap 3 cap n
  constructor
  · simp only [List.length_append,List.length_cons,List.length_nil,len]; omega
  · change (run cap 3 (cap,false) (drain n ++ [(true,true)])).1 < 0
    unfold run at *
    rw [List.foldl_append]
    simp [step,off]
    omega

#print axioms potential_step
#print axioms potential_path
#print axioms before_failure
#print axioms drain_off
#print axioms failure_at
end Surprise
