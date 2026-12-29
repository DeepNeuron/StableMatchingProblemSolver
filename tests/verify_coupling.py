"""Run at repository root, using Lean 4.19.0 and Std only."""
from verify_lean import check, compare, ROOT
from relationships.coupling import instrument, phase, rules


def verify():
    # Compile both independent proof namespaces in a single Lean session.
    extra = (ROOT/"formal/Distinctions.lean").read_text(encoding="utf-8").removeprefix("import Std")
    actual = check("Coupling", extra + """
open Coupling Distinctions

def move (x i : Nat) := x ^^^ (1 <<< i)
def word (n mask : Nat) := (List.range n).filter (fun i => mask.testBit i)
def row (n code x : Nat) : List Bool :=
  (List.range (2^n)).map fun mask => profile move (fun i => code.testBit i) x (word n mask)

#eval IO.println "PANEL"
#eval Id.run do
  let mut rows := #[]
  for n in [2,3,4,5,6] do
    for x in [:2^n] do
      let bits := (List.range n).map fun i => x.testBit i
      rows := rows.push [(phase bits).toNat, (!phase bits).toNat]
  for n in [2,3] do
    for code in [:2^(2^n)] do
      let all := (List.range (2^n)).map (row n code)
      for r in all do
        rows := rows.push (all.map fun s => (r == s).toNat)
  return rows.toList
""")
    expected = []
    for n in range(2,7):
        expected.extend([a,b] for a,b in zip(phase(n),phase(n,1)))
    for n in (2,3):
        for rule in rules(n):
            labels = instrument(rule[::-1]).labels  # Lean tests least significant bit first
            expected.extend([int(a==b) for b in labels] for a in labels)
    compare(actual,expected)


if __name__ == "__main__":
    verify()
