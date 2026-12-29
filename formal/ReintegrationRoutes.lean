import Std
namespace ReintegrationRoutes

inductive State where
  | original | reset | changed | combined
  deriving DecidableEq
open State
abbrev Graph := State → State → Bool

def usable (s : State) := s = changed ∨ s = combined

inductive Reach (g : Graph) (keep : State → Prop) : State → Prop
  | start : Reach g keep changed
  | step {u v} : Reach g keep u → g u v = true → keep v → Reach g keep v

theorem continuous_iff (g : Graph) :
    Reach g usable combined ↔ g changed combined = true := by
  constructor
  · have inv : ∀ s, Reach g usable s → s = changed ∨ g changed combined = true := by
      intro s path
      induction path with
      | start => exact Or.inl rfl
      | @step u v _ e keep ih =>
        rcases ih with rfl | ok
        · rcases keep with rfl | rfl
          · exact Or.inl rfl
          · exact Or.inr e
        · exact Or.inr ok
    intro h
    exact (inv combined h).resolve_left (by decide)
  · intro e
    exact .step .start e (Or.inr rfl)

def toOld (g : Graph) :=
  g changed original || (g changed reset && g reset original)

def toReset (g : Graph) :=
  g changed reset || (g changed original && g original reset)

def anyRoute (g : Graph) :=
  g changed combined || (toOld g && g original combined) ||
  (toReset g && g reset combined)

def seen (g : Graph) : State → Bool
  | original => toOld g
  | reset => toReset g
  | changed => true
  | combined => anyRoute g

theorem closure (g : Graph) (u v : State) (h : seen g u = true) (e : g u v = true) :
    seen g v = true ∨ anyRoute g = true := by
  cases u <;> cases v <;> simp_all [seen, anyRoute, toOld, toReset]
  all_goals exact Or.inl (h.elim Or.inr (fun h => Or.inl h.1))

theorem reachable_iff (g : Graph) :
    Reach g (fun _ => True) combined ↔ anyRoute g = true := by
  constructor
  · have inv : ∀ s, Reach g (fun _ => True) s → seen g s = true ∨ anyRoute g = true := by
      intro s path
      induction path with
      | start => exact Or.inl rfl
      | step _ e _ ih =>
        exact ih.elim (fun h => closure g _ _ h e) Or.inr
    intro h
    exact (inv combined h).elim id id
  · simp only [anyRoute, toOld, toReset, Bool.or_eq_true, Bool.and_eq_true]
    rintro ((direct | ⟨a,b⟩) | ⟨a,b⟩)
    · exact .step .start direct trivial
    · rcases a with p | ⟨p,q⟩
      · exact .step (.step .start p trivial) b trivial
      · exact .step (.step (.step .start p trivial) q trivial) b trivial
    · rcases a with p | ⟨p,q⟩
      · exact .step (.step .start p trivial) b trivial
      · exact .step (.step (.step .start p trivial) q trivial) b trivial

#print axioms continuous_iff
#print axioms closure
#print axioms reachable_iff
end ReintegrationRoutes
