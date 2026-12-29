"""Compare Lean with Python on trajectories, effects, projections and barriers."""
from itertools import product
from verify_lean import check, compare
from relationships.difference import Barrier, Module, intervene, projection, scenario
from relationships.difference_probe import simulated


def verify():
    actual = check("Difference", """
open Difference
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for n in [1:11] do
    for t in [:n+1] do
      let xs := stage n t
      rows := rows.push [correct false xs, correct true xs, distance xs, (menus xs).length]
  for i in [:16] do
    let truth := i.testBit 3
    let prior := i.testBit 2
    let f := fun x : Bool => if x then i.testBit 0 else i.testBit 1
    rows := rows.push [(predicts truth prior).toNat, (predicts truth truth).toNat,
      gained (f prior) (f truth), gained (f truth) (f prior)]
    rows := rows.push [(access truth prior (i.testBit 1) (i.testBit 0)).toNat]
  for n in [1:6] do
    for target in [:2^n] do
      for mask in [1:2^n] do
        let outside := (List.range n).any fun j => !(mask.testBit j)
        rows := rows.push [target,mask,outside.toNat]
  for n in [1:4] do
    for code in [:8^n] do
      let answers : List Answer := (List.range n).reverse.map fun i =>
        (code.testBit (3*i+2), code.testBit (3*i+1), code.testBit (3*i))
      rows := rows.push [(answers.map baseline).sum, (answers.map Difference.error).sum,
        (answers.map correctionCount).sum, (answers.map departure).sum]
  return rows.toList
""")
    expected = []
    for n in range(1, 11):
        for r in scenario("divergence", n):
            expected.append([r.a.correct, r.b.correct, r.distance, len(r.a.available)])
    for t, p, a, b in product((0, 1), repeat=4):
        result = intervene((Module(t, p, (a, b)),))
        expected.append([result.before, result.after, result.gained, result.lost])
        expected.append([int(Barrier(bool(t), bool(p)).allows(b, independent_release=bool(a)))])
    for n in range(1, 6):
        for target in range(1 << n):
            options = set(range(1 << n)) - {target}
            passed = {mask: True for mask in range(1, 1 << n)}
            for k in range(1, n+1):
                for p in simulated(n, options, k):
                    passed[p.mask] &= p.possible
            for mask, value in passed.items():
                expected.append([target, mask, int(value)])
    for n in range(1, 4):
        for answers in product(product((0, 1), repeat=3), repeat=n):
            p = projection(answers)
            expected.append([p.disagreements, p.errors, p.corrections, p.departures])
    compare(actual, expected)


if __name__ == "__main__":
    verify()
