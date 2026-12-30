"""The measure of every held piece, for a kit's builder who works where no game file is: `kits/core/furnish/measures.jsonl`
of the city kit, looked up there by `python kits/core/furnish/measures.py <words>`.

    python -m tools.places.placing.measures <kit repository>

One line a model: its id, plain name, kind and box in metres about its own origin (`lo`, `hi`), from the drawn triangles where
`footprints.json` has them (`by` is absent) and else from the record's own bounds (`by`: record). Names, kinds and sizes
only: no shape, picture or path of a game file. A thing the owner barred, a Nordic one and one with an enchantment are left out."""
import json
import re
import sys
from pathlib import Path

from .held import plain

ROOT = Path(__file__).resolve().parents[3]
KINDS = {"STAT": "fixed", "MSTT": "fixed", "FURN": "furniture", "CONT": "container", "ACTI": "fixed", "TREE": "plant", "FLOR": "plant", "DOOR": "door",
         "LIGH": "light", "WEAP": "weapon", "ARMO": "armour", "AMMO": "weapon", "BOOK": "book", "MISC": "loose", "INGR": "ingredient", "ALCH": "food or potion",
         "SLGM": "loose", "KEYM": "loose", "SCRL": "book"}
SKIP = re.compile(r"^(effects|loadscreen|markers|sky|magic|interface|lod|actors|water|cameras?|traps/fx)|marker|collision|invisible|_lod|lod_|/fx|\bfx", re.I)
M = 70.0        # game units a metre, the kit's own scale


def rows(prints: dict, bases, barred: set) -> list:
    seen, out = set(), []
    for x in bases:
        model = (x.get("model") or "").lower().replace("\\", "/")
        if x["type"] not in KINDS or not model or model in seen or x.get("nordic") or x.get("ench") or x["key"] in barred or SKIP.search(model):
            continue
        box = prints.get(model)
        if not (box or x.get("bounds")):
            continue
        lo, hi = box or x["bounds"]
        if max(b - a for a, b in zip(lo, hi)) < 2:
            continue
        name = (x.get("name") or "").lower() or plain(x.get("edid") or "")
        if not name:
            continue
        seen.add(model)
        out.append(dict(id=x["key"], name=name, kind=KINDS[x["type"]], lo=[round(v / M, 2) for v in lo], hi=[round(v / M, 2) for v in hi], **({} if box else {"by": "record"})))
    return sorted(out, key=lambda r: (r["kind"], r["name"], r["id"]))


def main(argv: list) -> int:
    kit = Path(argv[0]) / "kits/core/furnish"
    barred = {json.loads(r)["base"] for r in (ROOT / "newworld/places/barred_pieces.jsonl").read_text().splitlines() if r.strip()}
    with open(ROOT / "out/places/catalogue/bases.jsonl") as f:
        got = rows(json.loads((ROOT / "out/places/footprints.json").read_text()), map(json.loads, f), barred)
    (kit / "measures.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in got))
    print(len(got), "held pieces measured,", sum("by" not in r for r in got), "from their triangles")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
