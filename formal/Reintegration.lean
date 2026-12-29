import Std

namespace Reintegration

/-- Smaller ranks are preferred. Old outcomes have their original ordinal indices. -/
inductive Outcome where
  | old (i : Nat)
  | fresh
  deriving DecidableEq, Repr

open Outcome
abbrev Edge := Outcome × Outcome
abbrev Rank := Outcome → Nat

def preserves (r : Rank) := ∀ i j, i < j → r (old i) < r (old j)
def honors (r : Rank) (es : List Edge) := ∀ e ∈ es, r e.1 < r e.2

/-- A cut k puts exactly the first k old outcomes ahead of the new one. -/
def slot (k : Nat) : Rank
  | old i => 2*i+1
  | fresh => 2*k

theorem slot_preserves (k : Nat) : preserves (slot k) := by
  intro i j h
  simp only [slot]
  omega

theorem no_ties (k : Nat) (x y : Outcome) (h : slot k x = slot k y) : x = y := by
  cases x <;> cases y <;> simp_all [slot] <;> omega

def need : Edge → Nat
  | (old i, fresh) => i+1
  | _ => 0

def lower : List Edge → Nat
  | [] => 0
  | e :: es => max (need e) (lower es)

theorem lower_le (es : List Edge) (j : Nat) :
    lower es ≤ j ↔ ∀ e ∈ es, need e ≤ j := by
  induction es with
  | nil => simp [lower]
  | cons e es ih => simp [lower, Nat.max_le, ih]

theorem must_fit (es : List Edge) (k : Nat) (h : honors (slot k) es) :
    lower es ≤ k := by
  apply (lower_le ..).mpr
  intro e he
  have comp := h e he
  obtain ⟨x,y⟩ := e
  cases x <;> cases y <;> simp only [need, slot] at * <;> omega

/-- Even a completely different numeric scale cannot bypass the cut test. -/
theorem canonical (es : List Edge) (r : Rank) (keep : preserves r) (h : honors r es) :
    honors (slot (lower es)) es := by
  rintro ⟨x,y⟩ he
  have comp := h _ he
  have lo := (lower_le es (lower es)).mp (Nat.le_refl _) _ he
  cases x with
  | old i =>
    cases y with
    | old j =>
      apply slot_preserves
      apply Classical.byContradiction; intro bad
      have le : j ≤ i := by omega
      rcases Nat.eq_or_lt_of_le le with eq | lt
      · subst j; exact Nat.lt_irrefl _ comp
      · exact Nat.lt_asymm comp (keep j i lt)
    | fresh => simp only [need, slot] at *; omega
  | fresh =>
    cases y with
    | fresh => exact False.elim (Nat.lt_irrefl _ comp)
    | old j =>
      have hi : lower es ≤ j := by
        apply (lower_le ..).mpr
        rintro ⟨a,b⟩ hab
        have ab := h _ hab
        cases a with
        | fresh => simp [need]
        | old i =>
          cases b with
          | old v => simp [need]
          | fresh =>
            simp only [need]
            apply Nat.succ_le_of_lt
            apply Classical.byContradiction; intro bad
            have le : j ≤ i := by omega
            rcases Nat.eq_or_lt_of_le le with eq | lt
            · subst j; exact Nat.lt_asymm ab comp
            · exact Nat.lt_asymm (Nat.lt_trans ab comp) (keep j i lt)
      simp only [slot]
      omega

def accepts (es : List Edge) :=
  es.all fun e => decide (slot (lower es) e.1 < slot (lower es) e.2)

theorem exact_iff (es : List Edge) :
    accepts es = true ↔ ∃ r : Rank, preserves r ∧ honors r es := by
  simp only [accepts, List.all_eq_true, decide_eq_true_eq]
  constructor
  · intro h
    exact ⟨_, slot_preserves (lower es), h⟩
  · rintro ⟨r,keep,h⟩
    exact canonical es r keep h

theorem conflict (i j : Nat) (h : i < j) :
    accepts [(fresh,old i)] = true ∧ accepts [(old j,fresh)] = true ∧
    accepts [(fresh,old i),(old j,fresh)] = false := by
  simp [accepts, slot, lower, need]
  omega

/-- Choice on every menu is determined by pairwise comparisons.
    A menu is any predicate on actions. Strict rankings give unique winners. -/
def wins (f : Nat → Nat) (menu : Nat → Prop) (a : Nat) :=
  menu a ∧ ∀ b, menu b → a ≠ b → f a < f b

theorem all_menus (f g : Nat → Nat) :
    (∀ menu a, wins f menu a ↔ wins g menu a) ↔
      ∀ a b, f a < f b ↔ g a < g b := by
  constructor
  · intro h a b
    by_cases eq : a = b
    · simp [eq]
    · simpa [wins, eq] using h (fun z => z = a ∨ z = b) a
  · intro h menu a
    simp only [wins, h]

theorem new_action_same_values (r : Rank) (h : preserves r) (i j : Nat) (lt : i < j) :
    r (old i) < r (old j) ∧ ¬ r (old j) < r (old i) :=
  ⟨h _ _ lt, Nat.not_lt_of_ge (Nat.le_of_lt (h _ _ lt))⟩

#print axioms slot_preserves
#print axioms no_ties
#print axioms lower_le
#print axioms must_fit
#print axioms canonical
#print axioms exact_iff
#print axioms conflict
#print axioms all_menus
#print axioms new_action_same_values
end Reintegration

namespace Reintegration
open Outcome

/-- Predict actions from the learned model, with a separate archive for recall. -/
structure Agent where
  value : Rank
  predict : Nat → Outcome
  recall : Nat → Outcome

def policy (s : Agent) (a : Nat) := s.value (s.predict a)
def integrated (s : Agent) (learned : Nat → Outcome) (es : List Edge) :=
  preserves s.value ∧ honors s.value es ∧ s.predict = learned ∧ s.recall = learned

theorem integration_iff (learned : Nat → Outcome) (es : List Edge) :
    (∃ s, integrated s learned es) ↔ accepts es = true := by
  rw [exact_iff]
  constructor
  · rintro ⟨s,keep,ok,_⟩
    exact ⟨s.value,keep,ok⟩
  · rintro ⟨r,keep,ok⟩
    exact ⟨⟨r,learned,learned⟩,keep,ok,rfl,rfl⟩

/-- If the new evidence swaps two old consequences, every integrated
    agent must reverse its choice on their binary menu. -/
theorem forced_switch (s : Agent) (learned prior : Nat → Outcome) (es : List Edge)
    (h : integrated s learned es) (a b i j : Nat) (lt : i < j)
    (oa : prior a = old i) (ob : prior b = old j)
    (na : learned a = old j) (nb : learned b = old i) :
    s.value (prior a) < s.value (prior b) ∧ policy s b < policy s a := by
  rw [oa,ob,policy,policy,h.2.2.1,na,nb]
  exact ⟨h.1 _ _ lt,h.1 _ _ lt⟩

theorem archive_fails (s : Agent) (learned : Nat → Outcome) (es : List Edge)
    (a : Nat) (stale : s.predict a ≠ learned a) : ¬ integrated s learned es :=
  fun h => stale (congrFun h.2.2.1 a)

#print axioms integration_iff
#print axioms forced_switch
#print axioms archive_fails
end Reintegration
