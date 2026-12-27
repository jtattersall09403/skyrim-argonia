"""The titles of each line of quests, and whether they share one shape.

    python3 -m tools.questform.titles            # every line page and the main quest's records
    python3 -m tools.questform.titles --table    # each line's titles with the shape of each

The limits are Skyrim's own, read from the titled quests of Skyrim.esm (QUST records with a name, objectives and a
journal type): of the main quest's 19 titles 5 open on "The", 5 are plain noun phrases, 4 are one word, 2 are
possessives, 2 open on "A" and 1 on a preposition; plain phrases reach half in the Dark Brotherhood's line, and no
line of more than ten that is not Daedric has more than a third of its titles in any other shape.
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LINES = ROOT / "story/design/quests/lines"
MAIN = ROOT / "newworld/story/quests/main"
FEWEST = 5                               # a line shorter than this has no habit to judge
LIMIT = {"The ...": 5 / 19, "plain phrase": 1 / 2}      # every other shape: a third
OTHER = 1 / 3
PREPOSITIONS = set("aboard above after among around at before behind below beside between by down for from in into near "
                   "on out over past through to under where with without".split())


def shape(title: str) -> str:
    words = title.split()
    first = words[0].lower()
    if first == "the":
        return "The ..."
    if first in ("a", "an"):
        return "A ..."
    if first.endswith("ing") and first not in ("king", "ring", "thing", "nothing", "something"):
        return "...ing"
    if first in PREPOSITIONS:
        return "on a preposition"
    if len(words) == 1:
        return "one word"
    if re.match(r"\S+(?: \S+)?(?:'s|s') \S", title):
        return "possessive"
    if " of " in title:
        return "... of ..."
    return "plain phrase"


def lines() -> dict[str, list[str]]:
    out = {}
    for page in sorted(LINES.glob("*.md")):
        found = re.findall(r"^\*\*\d+\. ([^*]+)\*\*", page.read_text(), re.M)
        if found:
            out[page.stem] = found
    out["main (records)"] = [re.search(r"^title: (.+)$", f.read_text(), re.M)[1].strip().strip("'\"").replace("''", "'")
                             for f in sorted(MAIN.glob("mn*.yaml"))]
    return out


def faults(line: str, titles: list[str]) -> list[str]:
    if len(titles) < FEWEST:
        return []
    out = [f"{line}: the title \"{t}\" is used {n} times" for t, n in Counter(titles).items() if n > 1]
    for s, n in Counter(map(shape, titles)).most_common():
        most = math.floor(len(titles) * LIMIT.get(s, OTHER) + 1e-9)
        if n > most:
            out.append(f"{line}: {n} of {len(titles)} titles have the shape \"{s}\", at most {most}: "
                       + "; ".join(t for t in titles if shape(t) == s))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args(argv)
    bad = []
    for line, titles in lines().items():
        if a.table:
            print(f"{line} ({len(titles)})")
            for t in titles:
                print(f"  {shape(t):18} {t}")
        bad += faults(line, titles)
    page = lines()
    if page.get("main-plot") != page["main (records)"]:
        bad += [f"main: the plot page says \"{p}\" and the record \"{r}\""
                for p, r in zip(page.get("main-plot", []), page["main (records)"]) if p != r]
    print("\n".join("FAIL " + b for b in bad) or "ok: no line's titles share one shape")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
