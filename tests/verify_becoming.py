"""Compare the Lean game and reachability models with the executable panel."""
from verify_lean import check, compare
from relationships.becoming import comparison
from relationships.becoming_audit import game_rows, studios


def disclosure():
    actual = check("Disclosure","""
open Disclosure Move
def robustCheck (g : Game) : Bool :=
  let k := (g.cost : Int) + g.harm
  decide (g.gain ≤ 0 ∨ k*g.gain ≤ g.value - g.cost)
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for v in [0,2,6] do
    for c in [0,1,3] do
      for g in [-1,0,3,7] do
        let game : Game := ⟨v,c,g,2⟩
        for m in [false,true] do
          for x in [truth,pass,bluff] do
            for y in [truth,pass,bluff] do
              rows := rows.push [pay game m x y, margin game, if robustCheck game then 1 else 0]
  return rows.toList
""")
    compare(actual,[[v,g.margin(),int(g.robust())] for g in game_rows()
                    for mode in ("direct","conditional") for row in g.matrix(mode) for v in row])


def geometry():
    actual = check("Becoming","""
open Becoming
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for t in [:6] do
    for s in [1:7] do
      for e in [1:4] do
        for a in [false,true] do
          for b in [false,true] do
            rows := rows.push [axes t s true, control t s, axes t e a, axes t e b,
              if control t s < min (axes t e a) (axes t e b) then 1 else 0]
  return rows.toList
""")
    rows = []
    for s in studios():
        r = comparison(s)
        rows.append([r["solo"][0],max(r["pooled"],*r["double_time"]),
                     *r["after"],int(r["joint_novelty_both"])])
    compare(actual,rows)


if __name__ == "__main__":
    disclosure()
    geometry()
