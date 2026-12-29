"""Cross-check the Lean cut, menu and distance calculations with the Python panel."""
from itertools import product

from verify_lean import check, compare
from relationships.reintegration import closest, grid, targets


def integration():
    actual = check("Reintegration", """
open Reintegration Outcome
def rules (i r : Nat) : List Edge :=
  match r with
  | 0 => []
  | 1 => [(old i, fresh)]
  | 2 => [(fresh, old i)]
  | _ => [(old i,fresh),(fresh,old i)]
def forecasts : List (List Edge) := Id.run do
  let pool := [old 0, old 1, old 2, old 3, fresh]
  let mut rows := #[]
  for a in pool do
    for b in pool do
      if a == b then continue
      for c in pool do
        if a == c || b == c then continue
        for d in pool do
          if a == d || b == d || c == d then continue
          rows := rows.push [(a,b),(a,c),(a,d),(b,c),(b,d),(c,d)]
  return rows.toList
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for i in [:4] do
    for j in [:4] do
      for k in [:4] do
        for l in [:4] do
          let e := rules 0 i ++ rules 1 j ++ rules 2 k ++ rules 3 l
          for pairs in forecasts do
            rows := rows.push ([e, e ++ pairs.take 3, e ++ pairs].map fun r => (accepts r).toNat)
  return rows.toList
""")
    compare(actual, [[int(bool(t[k])) for k in ("values", "top", "all_menus")]
                     for t in map(targets,grid())])


def distance():
    actual = check("PreferenceDistance", """
open PreferenceDistance
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  let sides : Rules := [none, some true, some false]
  for i in sides do
    for j in sides do
      for k in sides do
        for l in sides do
          rows := rows.push (best 0 [i,j,k,l])
  return rows.toList
""")
    compare(actual, [closest(r)[0] for r in product(range(3), repeat=4)])


def routes():
    from relationships.reintegration_routes import graphs, path
    actual = check("ReintegrationRoutes", """
open ReintegrationRoutes State
def idx : State → Nat
  | original => 0
  | reset => 1
  | changed => 2
  | combined => 3

def graph (m : Nat) (u v : State) : Bool :=
  let a := idx u
  let b := idx v
  let pos := 3*a + (if a < b then b-1 else b)
  u != v && m.testBit pos

#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for m in [:4096] do
    let g := graph m
    rows := rows.push [(anyRoute g).toNat, (g changed combined).toNat]
  return rows.toList
""")
    compare(actual, [[int(path(g,continuous=k) is not None) for k in (False,True)]
                     for g in graphs()])


if __name__ == "__main__":
    integration()
    distance()
    routes()
