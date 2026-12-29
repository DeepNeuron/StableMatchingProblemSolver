"""Run from the repository root with Lean 4.19.0 and python3 tests/verify_lean.py."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from relationships.attachment import World, protocol  # noqa: E402
from relationships.continuity import Snapshot, Substitute, assess_support  # noqa: E402
from itertools import product


def check(name, extra):
    source = (ROOT / "formal" / (name + ".lean")).read_text(encoding="utf-8")
    output = subprocess.run(["lean", "-DwarningAsError=true", "--stdin"], input=source+extra,
                            text=True, stdout=subprocess.PIPE, check=False)
    if output.returncode or "sorryAx" in output.stdout:
        raise RuntimeError(output.stdout)
    proof, sep, result = output.stdout.partition("PANEL\n")
    if not sep:
        raise RuntimeError(output.stdout)
    print(proof, end="")
    return json.loads(result)


def compare(actual, expected):
    if len(actual) != len(expected):
        raise AssertionError((len(actual), len(expected)))
    for i, (a, b) in enumerate(zip(actual, expected)):
        if a != b:
            raise AssertionError((i, a, b))
    print(len(actual), "rows agree")


def attachment():
    # Evaluate the Lean predicates themselves, including non-renewals.
    actual = check("Attachment", """
open Attachment
instance (w : World 2) : Decidable (stays w) := by unfold stays; infer_instance
instance (w : World 2) : Decidable (protectedStay w) := by unfold protectedStay; infer_instance
instance (w : World 2) : Decidable (exposed w) := by
  apply decidable_of_iff (w.penalty 0 ≠ 0 ∨ w.penalty 1 ≠ 0)
  constructor
  · intro h
    exact h.elim (fun e => ⟨0, e⟩) (fun e => ⟨1, e⟩)
  · rintro ⟨i, hi⟩
    have h : i = 0 ∨ i = 1 := by omega
    rcases h with rfl | rfl
    · exact Or.inl hi
    · exact Or.inr hi
instance (w : World 2) : Decidable (pivotal w) := by unfold pivotal; infer_instance
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for a in [:2] do
    for b in [:2] do
      for p in [:2] do
        for q in [:2] do
          for g in [:6] do
            let w : World 2 := ⟨(fun i => if i = 0 then a else b), (fun i => if i = 0 then p else q), (g : Int) - 1⟩
            rows := rows.push [decide (stays w), decide (protectedStay w),
                               decide (exposed w), decide (pivotal w)]
  return rows.toList
""")
    plan = protocol()
    rows = []
    for a,b,p,q in product(plan["each_cost"], repeat=4):
        for g in plan["gain"]:
            w = World((a,b), (p,q), g)
            rows.append([w.renews, w.protected_renewal, w.exposed, w.pivotal])
    compare(actual, rows)


def continuity():
    # Boolean gate inputs, an explicit known horizon and an established duty
    # or an unresolved duty. The structural last-provider assessment is checked
    # in Python. Only the abstract review budget is modeled by this Lean gate.
    actual = check("Continuity", """
open Continuity
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for gross in [:7] do
    for debit in [:3] do
      for last in [false,true] do
        for risk in [false,true] do
          for provenance in [false,true] do
            for duty in [false,true] do
              for offered in [false,true] do
                let b : Budget := ⟨gross,1,1,debit,2⟩
                let e : Evidence := ⟨last && decide (debit+2 ≤ gross),risk,provenance,duty,offered⟩
                rows := rows.push (candidate b e)
  return rows.toList
""")
    rows = []
    for gross, debit in product(range(7), range(3)):
        for last, risk, provenance, duty, offered in product((False,True), repeat=5):
            s = Snapshot(1, gross, 1, 1, 2, (1,)*debit, debit, True, True,
                         Substitute.ABSENT if last else Substitute.VERIFIED,
                         risk, offered, True if duty else None, not provenance)
            rows.append(assess_support(s).candidate_units)
    compare(actual, rows)


if __name__ == "__main__":
    attachment()
    continuity()
