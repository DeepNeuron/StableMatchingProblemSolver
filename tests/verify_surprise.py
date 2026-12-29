"""Run with Lean 4.19.0 and Std. Compare all score cells and reserve transitions."""
from itertools import product

from verify_lean import check, compare
from relationships.surprise import estimate, execute, mass, response, score
from relationships.surprise_reserve import ACTIONS, Reserve


def verify():
    actual = check("Surprise", """
open Surprise
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows : Array (List Int) := #[]
  for k in [:17] do
    for q in [:17] do
      rows := rows.push [direct k q, spread k, excess k q, hit k, guessed k q]
  for b in [false,true] do
    for v in [false,true] do
      rows := rows.push [mass v b, estimate v none, estimate v (some (reply b 2)), (reply b 3).toNat]
  for override in [false,true] do
    for x in [false,true] do
      for r in [none,some false,some true] do
        rows := rows.push [(execute override r x).toNat]
  for cap in [:9] do
    for cost in [:7] do
      for b in [:cap+1] do
        for p in [false,true] do
          for x in [false,true] do
            for y in [false,true] do
              let s := step cap cost (b,p) (x,y)
              rows := rows.push [s.1,s.2.toNat]
  return rows.toList
""")
    expected = []
    for k, q in product(range(17), repeat=2):
        s = score(k, q)
        expected.append([16*s.loss, s.spread, s.regret, s.ceiling, s.hits])
    for key, varied in product((0, 1), (False, True)):
        expected.append([mass(key, varied), estimate(None, varied),
                         estimate(response(key, 2), varied), response(key, 3)])
    for kind, default, request in product(("responsive", "controller"), (0, 1), (None, 0, 1)):
        expected.append([execute(kind, default, 2, 0, True, request)])
    for cap, cost in product(range(9), range(7)):
        r = Reserve(cap, cost)
        for b, prev, pair in product(range(cap+1), (False, True), ACTIONS):
            value, both = r.advance((b, prev), pair)
            expected.append([value, int(both)])
    compare(actual, expected)


if __name__ == "__main__":
    verify()
