import Std

/- Mutual Choice II. No empirical claims. Worlds are restricted to cases where
   the person renews. The gain from leaving excludes all modeled costs.
   Costs and gain are in integer units. Ties renew. -/
namespace Attachment

structure World (n : Nat) where
  ordinary : Fin n → Nat
  penalty : Fin n → Nat
  gain : Int

variable {n : Nat}

def total (w : World n) (i : Fin n) := w.ordinary i + w.penalty i
def stays (w : World n) := w.gain ≤ (List.ofFn (total w)).sum
def protectedStay (w : World n) := w.gain ≤ (List.ofFn w.ordinary).sum
def exposed (w : World n) := ∃ i, w.penalty i ≠ 0
def pivotal (w : World n) := stays w ∧ ¬ protectedStay w

structure View (n : Nat) where
  totalSeen : Fin n → Prop
  controlSeen : Fin n → Prop
  protectedSeen : Prop

def same (v : View n) (a b : World n) : Prop :=
  (∀ i, v.totalSeen i → total a i = total b i) ∧
  (∀ i, v.controlSeen i → a.ordinary i = b.ordinary i) ∧
  (v.protectedSeen → (protectedStay a ↔ protectedStay b))

def identifies (v : View n) (target : World n → Prop) :=
  ∀ a b, stays a → stays b → same v a b → (target a ↔ target b)

private def bump (i j : Fin n) : Nat := if j = i then 1 else 0
private def quiet (b p : Fin n → Nat) : World n := ⟨b, p, -1⟩
private theorem renews (b p : Fin n → Nat) : stays (quiet b p) := by
  unfold stays
  simp only [quiet]
  omega
private theorem persists (b p : Fin n → Nat) : protectedStay (quiet b p) := by
  unfold protectedStay
  simp only [quiet]
  omega

/-- Both measurements in every window are necessary for uniform identification
    of imposed cost, even if protected renewal is observable. -/
theorem exposure_iff (v : View n) :
    identifies v exposed ↔ ∀ i, v.totalSeen i ∧ v.controlSeen i := by
  constructor
  · intro h i
    let z : Fin n → Nat := fun _ => 0
    have pos : exposed (quiet z (bump i)) := ⟨i, by simp [quiet, bump]⟩
    have neg : ∀ b, ¬ exposed (quiet b z) := by simp [exposed, quiet, z]
    have infer : ∀ b, same v (quiet z (bump i)) (quiet b z) → False := by
      intro b eq
      exact neg b ((h _ _ (renews _ _) (renews _ _) eq).mp pos)
    constructor
    · apply Classical.byContradiction; intro missed
      apply infer z
      refine ⟨?_, fun _ _ => rfl, fun _ => iff_of_true (persists _ _) (persists _ _)⟩
      intro j seen
      have ne : j ≠ i := by intro e; subst j; contradiction
      simp [total, quiet, bump, ne, z]
    · apply Classical.byContradiction; intro missed
      apply infer (bump i)
      refine ⟨?_, ?_, fun _ => iff_of_true (persists _ _) (persists _ _)⟩
      · intro j _
        simp [total, quiet, z]
      · intro j seen
        have ne : j ≠ i := by intro e; subst j; contradiction
        simp [quiet, bump, ne, z]
  · intro allSeen a b _ _ eq
    have costs : a.penalty = b.penalty := by
      funext i
      have t := eq.1 i (allSeen i).1
      have c := eq.2.1 i (allSeen i).2
      unfold total at t
      omega
    simp [exposed, costs]

private theorem zeros (m : Nat) : (List.ofFn (fun _ : Fin m => (0 : Nat))).sum = 0 := by
  induction m with
  | zero => rfl
  | succ m ih => simp [List.ofFn_succ, ih]

/-- Without observing the preference margin, even the full cost ledger
    fails to decide whether the penalty changed renewal. -/
theorem pivotal_iff (v : View (n + 1)) :
    identifies v pivotal ↔ v.protectedSeen := by
  constructor
  · intro h
    apply Classical.byContradiction; intro missed
    let w (g : Int) : World (n + 1) := ⟨fun _ => 0, fun _ => 1, g⟩
    have a : stays (w (-1)) := renews _ _
    have b : stays (w 1) := by
      simp [stays, total, w, List.ofFn_succ]
      omega
    have eq : same v (w (-1)) (w 1) :=
      ⟨fun _ _ => rfl, fun _ _ => rfl, fun seen => (missed seen).elim⟩
    have flips : pivotal (w 1) := ⟨b, by simp [protectedStay, w, zeros]⟩
    exact ((h _ _ a b eq).mpr flips).2 (persists _ _)
  · intro seen a b ha hb eq
    simp only [pivotal, ha, hb, eq.2.2 seen]

/-- No finite repetition or downstream processing of identical inputs separates
    a matched pair, including a classifier given the same random seed. -/
theorem replay {O R S : Type} (observe : World n → O) (a b : World n)
    (eq : observe a = observe b) (k : Nat) (classify : List O → S → R) (seed : S) :
    classify (List.replicate k (observe a)) seed =
    classify (List.replicate k (observe b)) seed := by rw [eq]

#print axioms exposure_iff
#print axioms pivotal_iff
#print axioms replay
end Attachment

namespace Attachment

/-- A handoff that removes both ordinary dependency and any imposed cost.
    The gain from departure is fixed. This is a different intervention
    from protectedStay, which preserves ordinary costs. -/
def afterHandoff {n : Nat} (w : World n) := w.gain ≤ 0

def dependency : World 2 := ⟨fun _ => 1, fun _ => 0, 1⟩
def sanction : World 2 := ⟨fun _ => 0, fun _ => 1, 1⟩

theorem handoff_collision :
    stays dependency ∧ stays sanction ∧
    (∀ i, total dependency i = total sanction i) ∧
    ¬ afterHandoff dependency ∧ ¬ afterHandoff sanction ∧
    ¬ exposed dependency ∧ exposed sanction ∧
    ¬ pivotal dependency ∧ pivotal sanction := by
  have nd : ¬ exposed dependency := by simp [exposed, dependency]
  have es : exposed sanction := ⟨0, by decide⟩
  have sd : stays dependency := by
    unfold stays total dependency
    decide
  have ss : stays sanction := by
    unfold stays total sanction
    decide
  have pd : protectedStay dependency := by unfold protectedStay dependency; decide
  have ps : ¬ protectedStay sanction := by unfold protectedStay sanction; decide
  exact ⟨sd, ss, fun _ => rfl, by unfold afterHandoff dependency; decide, by unfold afterHandoff sanction; decide, nd, es,
         fun h => h.2 pd, ss, ps⟩

#print axioms handoff_collision
end Attachment

namespace Attachment

/-- A prefers staying even at zero exit cost. B stays only because of the
    sanction. Public renewal records alone cannot separate these worlds. -/
def willing : World 2 := ⟨fun _ => 0, fun _ => 0, -1⟩

theorem matched_renewals :
    stays willing ∧ stays sanction ∧ ¬ exposed willing ∧
    protectedStay willing ∧ pivotal sanction := by
  have a : stays willing := renews _ _
  have b : stays sanction := by unfold stays total sanction; decide
  exact ⟨a, b, by simp [exposed, willing], persists _ _, b,
         by unfold protectedStay sanction; decide⟩

/-- A finite set of seeds with any shared randomized classifier. Exactly
    one of the opposite binary answers can be right per common seed. -/
theorem paired_hits {O S : Type} (observe : World 2 → O)
    (eq : observe willing = observe sanction) (seeds : List S)
    (predict : O → S → Bool) :
    (seeds.filter (fun s => !(predict (observe willing) s))).length +
    (seeds.filter (fun s => predict (observe sanction) s)).length = seeds.length := by
  rw [eq]
  induction seeds with
  | nil => rfl
  | cons x xs ih =>
    cases e : predict (observe sanction) x <;> simp [List.filter, e] at * <;> omega

#print axioms matched_renewals
#print axioms paired_hits
end Attachment
