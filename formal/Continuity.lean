import Std

/- An abstract gate for §17. Proposed units go to review only. -/
namespace Continuity

structure Budget where
  gross : Nat
  protectedUnits : Nat
  reserve : Nat
  outstanding : Nat
  minimum : Nat

def spent (b : Budget) := b.protectedUnits + b.reserve + b.outstanding
def available (b : Budget) := b.gross - spent b

structure Evidence where
  lastProvider : Bool
  riskCleared : Bool
  provenanceCleared : Bool
  dutyResolved : Bool
  offered : Bool

def candidate (b : Budget) (e : Evidence) :=
  if e.lastProvider && e.riskCleared && e.provenanceCleared && e.dutyResolved &&
     e.offered && decide (b.minimum ≤ available b)
  then b.minimum else 0

theorem bounded (b : Budget) (e : Evidence) (h : 0 < candidate b e) :
    candidate b e = b.minimum ∧ spent b + candidate b e ≤ b.gross ∧
    e.offered = true ∧ e.riskCleared = true ∧ e.lastProvider = true := by
  unfold candidate at *
  split at h <;> rename_i hgate
  · rw [if_pos hgate]
    simp only [Bool.and_eq_true, decide_eq_true_eq, available] at hgate
    exact ⟨rfl, by omega, hgate.1.2, hgate.1.1.1.1.2, hgate.1.1.1.1.1⟩
  · contradiction

theorem marginal_exhaustion (b : Budget) (e : Evidence)
    (h : available b < b.minimum) : candidate b e = 0 := by
  simp [candidate, Nat.not_le.mpr h]

/-- A separate personal channel. Closing it cannot erase a review, and a
    candidate intervention cannot reopen it, even with arbitrary history. -/
inductive Personal where
  | ended | hold | interest
  deriving DecidableEq

def outcome (p : Personal) (history : List Nat) (b : Budget) (e : Evidence)
    (commitmentReview : Bool) :=
  (p, history.sum, candidate b e, commitmentReview)

theorem exit_and_handoff (p : Personal) (history : List Nat) (b : Budget)
    (e : Evidence) (review : Bool) :
    (outcome .ended history b e review).1 = .ended ∧
    (outcome .ended history b e review).2 = (outcome p history b e review).2 ∧
    (outcome .ended history b e review).2.2.2 = review :=
  ⟨rfl, rfl, rfl⟩

#print axioms bounded
#print axioms marginal_exhaustion
#print axioms exit_and_handoff
end Continuity

namespace Continuity

/-- Each new debit is charged once, holding all other inputs fixed. -/
theorem cumulative_exhaustion (b : Budget) (e : Evidence) (debits : List Nat)
    (h : available b < debits.sum + b.minimum) (positive : 0 < b.minimum) :
    candidate {b with outstanding := b.outstanding + debits.sum} e = 0 := by
  apply marginal_exhaustion
  simp only [available, spent] at *
  omega

#print axioms cumulative_exhaustion
end Continuity
