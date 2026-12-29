"""Check Shared.lean and compare concrete Lean predictions with the compiler."""
from itertools import product

from verify_lean import check, compare
from relationships.shared import (align, carried, compile_axes, cycle, flips,
                                  independent_pairs, learn)
from relationships.shared_exit import COORDINATES


def verify():
    actual = check("Shared", """
open Shared
def cellOf (k : Nat) : Cell := (k.testBit 0, k.testBit 1)
#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for d in [:8] do
    for k in [:2^d] do
      let w := (List.range d).reverse.map fun i => k.testBit i
      let t := w.map fun _ => ()
      for x in [:4] do
        let s := cellOf x
        rows := rows.push [(glow (run flip s w)).toNat, (glow (run tick s t)).toNat,
                           (glow (run carry s t)).toNat]
  for i in [:32] do
    rows := rows.push [(covers (i.testBit 4) (i.testBit 3) (i.testBit 2)
                         (i.testBit 1) (i.testBit 0)).toNat]
  return rows.toList
""")
    world = flips()
    _, minimal = learn(4, world.read)
    compiled = [compile_axes(minimal, *p) for p in independent_pairs(minimal)]
    expected = []
    clock = cycle()
    for d in range(8):
        for word in product("AB", repeat=d):
            for x in range(4):
                y = world.read(x, word)
                if len(compiled) != 6 or any(m.predict(x, word) != y for m in compiled):
                    raise AssertionError((word, x))
                expected.append([y, clock.read(x, word), carried(x, word)])
    # Lean uses low bit first. Python's coordinate list is high bit first.
    low_first = COORDINATES[::-1]
    for axis, u, v, a, b in product((0, 1), repeat=5):
        keep_a = u or align(low_first[axis], low_first[a]).status == "exact"
        keep_b = v or align(low_first[1-axis], low_first[b]).status == "exact"
        expected.append([int(keep_a and keep_b)])
    compare(actual, expected)


if __name__ == "__main__":
    verify()
