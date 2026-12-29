import Std
namespace Distinctions

variable {S A O P : Type}

/-- A local label is an observation. Equality of labels means indistinguishability
    for this observer and scope. -/
def refines (source : S → O) (target : S → P) :=
  ∀ x y, source x = source y → target x = target y

theorem bridge_iff (f : S → O) (g : S → P) :
    (∃ translate : O → Option P, ∀ x, translate (f x) = some (g x)) ↔ refines f g := by
  constructor
  · rintro ⟨d,h⟩ x y same
    exact Option.some.inj ((h x).symm.trans ((congrArg d same).trans (h y)))
  · intro keep
    classical
    let d := fun o => if h : ∃ x, f x = o then some (g h.choose) else none
    refine ⟨d,fun x => ?_⟩
    have hit : ∃ y, f y = f x := ⟨x,rfl⟩
    simp only [d,dif_pos hit]
    exact congrArg some (keep _ x hit.choose_spec)

theorem compose (f : S → O) (g : S → P) (h : S → A)
    (fg : refines f g) (gh : refines g h) : refines f h :=
  fun x y eq => gh x y (fg x y eq)

def run (move : S → A → S) (x : S) (word : List A) := word.foldl move x

def same (move : S → A → S) (cue : S → O) (x y : S) :=
  ∀ w, cue (run move x w) = cue (run move y w)

def stable (move : S → A → S) (label : S → P) :=
  ∀ x y, label x = label y → ∀ a, label (move x a) = label (move y a)

theorem no_loss (move : S → A → S) (cue : S → O) (label : S → P)
    (outputs : refines label cue) (steps : stable move label) :
    ∀ x y, label x = label y → same move cue x y := by
  intro x y eq w
  induction w generalizing x y with
  | nil => exact outputs x y eq
  | cons a w ih => exact ih _ _ (steps x y eq a)

/-- The response profile is itself stable and is coarser than every
    stable observation-preserving vocabulary. -/
def profile (move : S → A → S) (cue : S → O) (x : S) :=
  fun w : List A => cue (run move x w)

theorem coarsest (move : S → A → S) (cue : S → O) :
    refines (profile move cue) cue ∧ stable move (profile move cue) ∧
    ∀ f : S → P, refines f cue → stable move f → refines f (profile move cue) := by
  refine ⟨fun _ _ h => congrFun h [], ?_, ?_⟩
  · intro x y eq a
    exact funext (fun w => congrFun eq (a::w))
  · intro f out step x y h
    exact funext (no_loss move cue f out step x y h)

theorem witnessed_novelty (old : S → P) (x y : S) (sameOld : old x = old y)
    (new : S → O) (diff : new x ≠ new y) : ¬ refines old new :=
  fun h => diff (h x y sameOld)

/-- A substitute preserving the complete dynamics, observations and initial
    correspondence reproduces every finite response. -/
theorem substitute {T : Type} (f : S → T) (m : S → A → S) (n : T → A → T)
    (readS : S → O) (readT : T → O)
    (obs : ∀ x, readT (f x) = readS x)
    (moves : ∀ x a, n (f x) a = f (m x a)) (x : S) (w : List A) :
    readT (run n (f x) w) = readS (run m x w) := by
  induction w generalizing x with
  | nil => exact obs x
  | cons a w ih =>
    change readT (run n (n (f x) a) w) = readS (run m (m x a) w)
    rw [moves, ih]

def responsive (readout : S → O) (_latent action : S) := readout action
def playback (readout : S → O) (latent _action : S) := readout latent

/-- The passive diagonal never separates these models. Exactly the actions
    that change the readout separate them with the latent setting held fixed. -/
theorem replay (readout : S → O) :
    (∀ u, responsive readout u u = playback readout u u) ∧
    (∀ u x, responsive readout u x ≠ playback readout u x ↔ readout x ≠ readout u) :=
  ⟨fun _ => rfl, fun _ _ => Iff.rfl⟩

#print axioms bridge_iff
#print axioms compose
#print axioms no_loss
#print axioms coarsest
#print axioms witnessed_novelty
#print axioms substitute
#print axioms replay
end Distinctions
