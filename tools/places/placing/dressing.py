"""The words of the city kit's dressing pieces (its cities/dressing): narrow furniture, fixed sets and trade shelves, each shape in
four makes. A word is a shape; the make is the household's own people's, or the poor one (`makes`, read by table.fine).

    python -m tools.places.placing dressing <the kit's draft/pieces.json>       writes words_dressing.json, after kit_intake statics
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
FILE = HERE / "words_dressing.json"
MAKES = {"Argonian": "saxhleel", "marsh Imperial": "", "Dunmer": "dunmer", "poor and patched": "poor"}
KIND = {"heap": "store", "fixed": "store", "top": "small"}
ROOF = 1.9            # m: what hangs with its foot over this hangs from the roof, not on a wall
LIGHT = ("wall candle holder", "lamp stand")
HOLDS = ("wall shelf", "cup rack", "plate rail", "hatch shelf")          # hung pieces things stand on


def said(pieces: dict, table: dict) -> dict:
    """{word: its row, as words.json has one} from the kit's rows of its pieces and our table of its bases."""
    key = {r["kit"]: k for k, r in table.items() if r["namespace"] == "dressing"}
    out: dict = {}
    for name, p in pieces.items():
        row = out.setdefault(p["shape"], dict(kind="over" if p["kind"] == "hung" and p["hang"] > ROOF else KIND.get(p["kind"], p["kind"]), front=p["front"], **{"for": p["rooms"]}, makes={}))
        row["makes"][MAKES[p["make"]]] = key[name]
        if p["shape"].endswith(LIGHT):
            row["light"] = True
        if row["kind"] == "hung":
            row["foot"] = p["hang"]
        if p["shape"].endswith(HOLDS):
            row["holds"] = True
    for row in out.values():
        row["base"] = row["makes"][""]
    return out


def main(argv: list[str]) -> int:
    from tools.places import kit_table
    got = said(json.loads(Path(argv[0]).read_text())["pieces"], kit_table.read())
    lines = [f" {json.dumps(w)}: {json.dumps(r)}" for w, r in got.items()]
    FILE.write_text("{\n" + ",\n".join(lines) + "\n}\n")
    print(len(got), "words")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
