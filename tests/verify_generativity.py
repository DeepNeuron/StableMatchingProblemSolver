"""Evaluate actual Lean definitions and compare with the Python learner."""
from itertools import product

from verify_lean import check, compare
from relationships.generativity import RING, challenge, intervene, play, repair


def verify():
    actual = check("Generativity", """
open Generativity
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows : Array (List Nat) := #[]
  for i in edges do
    for j in edges do
      for w in [[],[false],[true],[false,false],[false,true],[true,false],[true,true],
                [false,false,false],[false,false,true],[false,true,false],[false,true,true],
                [true,false,false],[true,false,true],[true,true,false],[true,true,true]] do
        rows := rows.push (edges.map fun x => (run i j w x).val)
      for s in [false,true] do
        for p in [:7] do
          rows := rows.push [(lesson s i j).val, (outcome s i j).toNat,
                             (unexpected p (outcome s i j)).toNat]
      for k in edges do
        rows := rows.push [(named i j k).toNat, (trial i false (j,k)).toNat,
          (trial i true (j,k)).toNat, (repair i j).val, (named i (repair i j) k).toNat]
  return rows.toList
""")
    from fractions import Fraction
    expected = []
    for i, j in product(RING, repeat=2):
        for n in range(4):
            for w in product((i, j), repeat=n):
                board = play(RING, w)
                expected.append([board.index(x) for x in RING])
        for uses_model, p in product((False, True), range(7)):
            a = intervene(i, j, scheduler=not uses_model, prior=Fraction(p, 6))
            expected.append([a.offered, int(a.discovery is not None), int(a.unexpected)])
        for k in RING:
            def win(e):
                return int(challenge(i, e, k) is not None)
            expected.append([win(j), win((j+1) % 6), win((i+1) % 6), repair(i, j), win(repair(i, j))])
    compare(actual, expected)


if __name__ == "__main__":
    verify()
