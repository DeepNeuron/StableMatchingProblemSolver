"""Check the proofs and compare Lean play against detached learned models."""
from itertools import product

from verify_lean import check, compare
from relationships.meaning import commuting_minimum, countdown, discover, lamps


def verify():
    actual = check("Meaning", """
open Meaning

def emit {n : Nat} (m : Fin n → Bool → Fin n) (c : Fin n → Bool)
    (w : List Bool) : List Nat :=
  (List.finRange n).map fun x => (c (play m x w)).toNat

#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for d in [:7] do
    for k in [:2^d] do
      let w := (List.range d).reverse.map fun i => k.testBit i
      rows := rows.push (emit linked lit w ++ emit isolated lit w ++
          emit four (fun x => decide (x.val = 0)) w ++
          emit five (fun x => decide (x.val = 3)) w)
  for d in [2:33] do
    let w := route d
    rows := rows.push ((List.range (d+2)).map fun x => (lamp (play lower x w)).toNat)
  return rows.toList
""")
    worlds = (lamps(), lamps(False), countdown(2), commuting_minimum())
    expected = []
    for d in range(7):
        for word in product("AB", repeat=d):
            expected.append([w.read(x, word) for w in worlds for x in range(len(w.cue))])
    for d in range(2, 33):
        w = countdown(d)
        word = "".join("AB"[i % 2] for i in range(d, 0, -1))
        expected.append([w.read(x, word) for x in range(d+2)])
    compare(actual, expected)

    for owner in "AB":
        models = [discover(len(w.cue), w.read).build(owner) for w in worlds]
        predicted = []
        for d in range(7):
            for word in product("AB", repeat=d):
                predicted.append([m.predict(x, word) for m in models for x in range(len(m.labels))])
        for d in range(2, 33):
            model = discover(d+2, countdown(d).read).build(owner)
            word = "".join("AB"[i % 2] for i in range(d, 0, -1))
            predicted.append([model.predict(x, word) for x in range(d+2)])
        compare(actual, predicted)


if __name__ == "__main__":
    verify()
