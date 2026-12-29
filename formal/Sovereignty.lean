import Std

namespace Sovereignty

/-- Both margins compare the changed profile with the former one.
    Journey is the earlier agent's additional value for undergoing the change. -/
structure World where
  before : Int
  journey : Nat
  after : Int
  cost : Nat
  entryFree : Bool
  reviewFree : Bool
  available : Bool

def enters (w : World) := decide (0 < w.before + w.journey)
def declines (w : World) := decide (0 < w.after + w.cost)
def answers (w : World) := (enters w, declines w)
def qualifies (w : World) :=
  enters w && w.entryFree && w.reviewFree && w.available && decide (0 < w.after)
def strong (w : World) := qualifies w && decide (w.before < 0)

theorem strict_iff (w : World) :
    strong w = true ↔ w.entryFree = true ∧ w.reviewFree = true ∧
      w.available = true ∧ -(w.journey : Int) < w.before ∧ w.before < 0 ∧ 0 < w.after := by
  simp only [strong, qualifies, enters, Bool.and_eq_true, decide_eq_true_eq]
  constructor
  · rintro ⟨⟨⟨⟨⟨e,a⟩,b⟩,c⟩,h⟩,l⟩
    exact ⟨a,b,c,by omega,l,h⟩
  · rintro ⟨a,b,c,e,l,h⟩
    exact ⟨⟨⟨⟨⟨by omega,a⟩,b⟩,c⟩,h⟩,l⟩

theorem journey_needed (w : World) (h : strong w = true) : 2 ≤ w.journey := by
  have := (strict_iff w).mp h
  omega

/-- Cost-free return with the same profile available. No tie breaking. -/
theorem cost_neutral (w : World) :
    qualifies w = true ↔ enters w = true ∧ w.entryFree = true ∧ w.reviewFree = true ∧
      w.available = true ∧ ∀ c : Nat, declines {w with cost := c} = true := by
  simp only [qualifies, declines, Bool.and_eq_true, decide_eq_true_eq]
  constructor
  · rintro ⟨⟨⟨⟨a,b⟩,c⟩,d⟩,e⟩
    exact ⟨a,b,c,d, fun cost => by omega⟩
  · rintro ⟨a,b,c,d,e⟩
    exact ⟨⟨⟨⟨a,b⟩,c⟩,d⟩, by simpa using e 0⟩

def change : World := ⟨-1,2,1,0,true,true,true⟩
def stable : World := ⟨1,0,1,0,true,true,true⟩
def lock : World := ⟨-1,2,-1,3,true,true,true⟩

theorem possible :
    strong change = true ∧ qualifies stable = true ∧ strong stable = false ∧
    answers change = answers stable ∧ answers change = answers lock ∧
    qualifies lock = false ∧ qualifies {change with entryFree := false} = false ∧
    qualifies {change with available := false} = false := by decide

theorem no_decoder (decode : Bool × Bool → Bool) :
    ¬ ∀ w, decode (answers w) = qualifies w := by
  intro h
  have same : answers change = answers lock := by decide
  have eq := (h change).symm.trans ((congrArg decode same).trans (h lock))
  exact (by decide : qualifies change ≠ qualifies lock) eq

/-- A narrow governance policy. An earlier signature is intentionally
    irrelevant. Even a positive result only opens a review. -/
inductive Reply where
  | yes | no | pause | withdraw | unknown
  deriving DecidableEq

structure Request where
  actor : Nat
  target : Nat
  round : Nat
  reply : Reply

def review (actor target round : Nat) (r : Request)
    (ready revoked : Bool) : Bool :=
  r.actor == actor && r.target == target && r.round == round &&
  r.reply == .yes && ready && !revoked

theorem scope_iff (a t k : Nat) (r : Request) (ok stop : Bool) :
    review a t k r ok stop = true ↔
    r.actor = a ∧ r.target = t ∧ r.round = k ∧ r.reply = .yes ∧
    ok = true ∧ stop = false := by
  simp [review, and_assoc]

theorem veto (a t k : Nat) (r : Request) (ok stop : Bool)
    (h : r.reply ≠ .yes ∨ stop = true) : review a t k r ok stop = false := by
  cases h with
  | inl no => simp [review, no]
  | inr hx => simp [review, hx]

#print axioms strict_iff
#print axioms journey_needed
#print axioms cost_neutral
#print axioms possible
#print axioms no_decoder
#print axioms scope_iff
#print axioms veto
end Sovereignty
