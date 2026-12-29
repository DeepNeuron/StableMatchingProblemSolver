"""Render the self-contained puzzle and paired intervention explorer."""
from itertools import product
import json
from pathlib import Path

from .generativity import RING, discover, exam, play, repair, teach


def render():
    exam()
    exam(followup=True)
    cases = {}
    for i, m in product(RING, repeat=2):
        arms = []
        for j in (teach(m), teach(i), repair(i, m)):
            result = discover((i, j))
            word = result.word if result else ()
            arms.append(dict(offer=j, target=result.target if result else None,
                             word=word, boards=[play(tuple("PLANET"), word[:n])
                                                for n in range(len(word)+1)]))
        cases[f"{i}/{m}"] = arms
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    return template.replace("/*CASES*/null", json.dumps(cases, separators=(",", ":")))


if __name__ == "__main__":
    print(render())
