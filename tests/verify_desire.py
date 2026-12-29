"""Cross-check the Lean definitions against Python over the frozen panel."""
from itertools import product

from verify_lean import check, compare
from relationships.desire import Growth, histories


def origins():
    actual = check("Desire", """
open Desire
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for i in [:5] do
    for a in [:5] do
      for e in [false,true] do
        for p in [:5] do
          let w : Past := ⟨(i:Int)-2,(a:Int)-2,e,(p:Int)-2⟩
          rows := rows.push [current w, without w, if shaped w then 1 else 0,
                              if flipped w then 1 else 0]
  return rows.toList
""")
    compare(actual, [[w.current, w.without, int(w.shaped), int(w.flipped)] for w in histories()])


def teaching():
    actual = check("Reciprocity", """
open Reciprocity
def test (own peer transfers : Bool) : Bool :=
  let a : Bool → Prop := fun s => s = false ∨ own = true
  let b : Bool → Prop := fun _ => peer = true
  let t : Bool → Prop := fun _ => transfers = true
  letI : Decidable (a true) := by unfold a; infer_instance
  letI : Decidable (b true) := by unfold b; infer_instance
  letI : Decidable (t true) := by unfold t; infer_instance
  letI : Decidable (expands a (teach a b t) true) :=
    decidable_of_iff _ (transfer_iff a b t true).symm
  decide (expands a (teach a b t) true)
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for own in [false,true] do
    for peer in [false,true] do
      for transfers in [false,true] do
        rows := rows.push (test own peer transfers)
  return rows.toList
""")
    expected = []
    for own, peer, transfers in product((False,True), repeat=3):
        solo = frozenset({"skill","other"} if own else {"other"})
        retained = solo | {"skill"} if peer and transfers else solo
        expected.append(Growth("skill",solo,retained,True,True,True,True,True).result()=="expanded")
    compare(actual,expected)


if __name__ == "__main__":
    origins()
    teaching()
