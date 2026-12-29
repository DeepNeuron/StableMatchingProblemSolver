"""Lean 4.19.0 cross-checks for the two-time choice and versioned return model."""
from itertools import product

from verify_lean import check, compare
from relationships.choice import Scope
from relationships.recovery import Agency
from relationships.return_option import layouts
from relationships.sovereignty import REPLIES, Request, review, worlds


def choices():
    actual = check("Sovereignty", """
open Sovereignty
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for b in ([-2,-1,0,1,2] : List Int) do
    for j in [:4] do
      for a in ([-2,-1,0,1,2] : List Int) do
        for c in [0,1,3] do
          for e in [false,true] do
            for r in [false,true] do
              for v in [false,true] do
                let w : World := ⟨b,j,a,c,e,r,v⟩
                rows := rows.push ([enters w, declines w, qualifies w, strong w].map Bool.toNat)
  for actor in [:2] do
    for target in [:2] do
      for k in [:2] do
        for reply in [Reply.yes, .no, .pause, .withdraw, .unknown] do
          for ready in [false,true] do
            for stop in [false,true] do
              let ok := review 0 0 0 ⟨actor,target,k,reply⟩ ready stop
              rows := rows.push [ok.toNat]
  return rows.toList
""")
    expected = [[w.entry_yes, w.return_no, w.qualifies, w.strong] for w in worlds()]
    now = Scope("studio", "0", "0")
    clear = Agency(True, True, True, True, True)
    for a, t, k, reply, ready, stop in product(*([("0", "1")]*3), REPLIES,
                                              (False, True), (False, True)):
        requests = [Request(a, Scope("studio", t, k), reply)]
        if stop:
            requests.append(Request("0", now, "withdraw"))
        verdict = review("0", now, requests, clear, recoverable=ready, feasible=True)
        expected.append([int(verdict == "review-only")])
    compare(actual, expected)


def storage():
    actual = check("ReturnOption", """
open ReturnOption
def choices : List Copies := [false,true].flatMap fun u =>
  [false,true].flatMap fun l => [false,true].map fun r => ⟨u,l,r⟩
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for a in choices do
    for b in choices do
      for c in choices do
        for d in choices do
          let xs := [a,b,c,d]
          let mut row := [cost xs, localCount xs]
          for test in [(fun s => readable s false false), protectedOne,
                       (fun s => readable s true true)] do
            row := row ++ [(test a && test b).toNat, (test a && test b && test d).toNat,
                           (test c && test d).toNat]
          rows := rows.push row
  return rows.toList
""")
    expected = []
    for s in layouts():
        row = [s.cost, s.local]
        for mode in ("online", "single", "shared"):
            row.extend(int(k in s.menu(mode)) for k in ("early", "origin", "middle"))
        expected.append(row)
    compare(actual, expected)


if __name__ == "__main__":
    choices()
    storage()
