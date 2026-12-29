"""Run from repository root with Lean 4.19.0. Use independent Python rollouts."""
from fractions import Fraction
from itertools import product

from verify_lean import check, compare
from relationships.interdependence import exam, grid, minimum_budget


def economics():
    actual = check("Interdependence", """
open Interdependence
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for cap in [1:8] do
    for a in [1,2,4] do
      for da in [0,1,3,6] do
        for b in [1,2,4] do
          for db in [0,1,3,6] do
            let cost := 3 + da/a + db/b
            rows := rows.push [cost, if cost ≤ cap then 1 else 0]
  return rows.toList
""")
    compare(actual, [[minimum_budget(a,b), int(minimum_budget(a,b) <= cap)]
                     for cap,a,b in grid()])
    actual = check("Interdependence", """
open Interdependence
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for i in [1,2,4] do
    for d in [0,1,3,6] do
      for j in [:8] do
        for p in [:8-j] do
          for t in [:9] do
            let b := path i (d*j) p t
            let c := step b (d*j) p
            rows := rows.push [b.n, b.q, if c.n*b.q < b.n*c.q then 1 else 0]
  return rows.toList
""")
    expected = []
    plan = exam()
    limit = max(plan["budget"])
    for i, d, j in product(plan["initial_barriers_each"],
                           plan["new_friction_per_joint_unit_each"], range(limit+1)):
        for p in range(limit+1-j):
            x = Fraction(i)
            for t in range(plan["replay_rounds"]+1):
                y = (x+d*j)/(p+1)
                denom = (p+1)**t
                expected.append([x*denom, denom, int(y < x)])
                x = y
    compare(actual, expected)


def recovery():
    actual = check("Recovery", """
open Recovery
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for a in [1:5] do
    for b in [1:a+1] do
      for k in [:13] do
        rows := rows.push [mass a b k, (a-b)^k]
  return rows.toList
""")
    from relationships.recovery import Response
    rows = []
    for a in exam("recovery")["duration"]:
        for b in range(1, a+1):
            r = Response(1, 1, Fraction(a,b))
            for k in range(exam("recovery")["ticks"]+1):
                rows.append([sum(r.trace(k), Fraction(0))*a**k/r.area, r.remaining(k)*a**k/r.area])
    compare(actual, rows)


if __name__ == "__main__":
    economics()
    recovery()
