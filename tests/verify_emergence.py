"""Run from the repository root using Lean 4.19.0 and Python 3.10+."""
from itertools import product
from verify_lean import check, compare
from relationships.emergence import (Bench, Design, Limits, Participant, allowed, exam,
    exchange, group_for, partitions, priors, tables)
from relationships.emergence_audit import CLEAR, signals


def skills():
    actual = check("Emergence", """
open Emergence
def reading (t p : Nat) : Int := (t.testBit (3-p)).toNat
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for i in [:4] do
    for a in [2,3] do
      for j in [:4] do
        for b in [2,3] do
          for t in [:16] do
            for u in [:16] do
              let ma := fit a (reading u i)
              let mb := fit b (reading t j)
              let xs := [1,2,3,4,5]
              rows := rows.push (xs.map (predict ma) ++ xs.map (predict mb))
  return rows.toList
""")
    lim = Limits(1,1,1)
    single = ((0,),(1,),(2,),(3,))
    design = Design(single,single)
    yes = signals(design)
    rows = []
    for a,b,t,u in product(priors(),priors(),tables(),tables()):
        x,y = Bench(t),Bench(u)
        result = exchange(Participant("A",a,lim,CLEAR),Participant("B",b,lim,CLEAR),
                          x,y,design,"1",yes)
        x.disconnect()
        y.disconnect()
        rows.append([m.predict(z) for m in result.models for z in (1,2,3,4,5)])
    compare(actual,rows)


def teaching():
    groups = [[[int(i) for i in g] for g in p] for p in partitions()]
    actual = check("Teaching", """
open Teaching
def layouts : List (List (List Nat)) := """ + str(groups) + """
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for parts in layouts do
    for j in [:4] do
      let request := (parts.find? fun g => g.contains j).getD []
      for t in [:16] do
        let f : Table := fun i => t.testBit (3-i)
        let p := collect request (fun _ => false)
        rows := rows.push (probes p f ++ [9] ++ request.map fun i => (send p f i).toNat)
  return rows.toList
""")
    rows = []
    for parts,j,t in product(partitions(),exam()["ports"],tables()):
        x = Bench(t)
        response = x.measure(group_for(parts,j))
        rows.append(x.probes + [9] + list(response.values()))
    compare(actual,rows)


def budgets():
    actual = check("TeachingBudget", """
open TeachingBudget
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for k in [1:5] do
    for q in [1:5] do
      for d in [1:5] do
        let ok := [1,2,3,4].any fun m => m*k ≤ 4 && 4 ≤ m*min q d
        rows := rows.push ok.toNat
  return rows.toList
""")
    compare(actual,[int(any(allowed(s,Limits(k,4,4),Limits(1,q,d)) for s in partitions()))
                    for k,q,d in product(range(1,5),repeat=3)])


if __name__ == "__main__":
    skills()
    teaching()
    budgets()
