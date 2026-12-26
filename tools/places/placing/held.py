"""The held loose things a kit's builder chooses from, by name: `kits/core/furnish/held.json` of the city kit.

    python -m tools.places.placing.held <kit repository>

A builder says which cup, loaf or knife lies where (`"items": ["Skyrim.esm:064B2E"]` on a goods row). He works where no game
file is, so this writes what he needs and no more: each thing's id, the plain words it goes by (story.json, `things`), its
kind and its size as it lies when put down. Names, kinds and sizes only; no shape, picture or path of a game file."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ITEMS = HERE.parents[2] / "newworld/sources/stock/items.json"


def plain(edid: str) -> str:
    """An editor's id as words: `CIPHTBMRedSnapperMeat` is `red snapper meat`."""
    s = re.sub(r"^(?:cc[A-Z]+SSE\d+_?|DLC\d+|dun(?=[A-Z])|[A-Z]{3,}(?=[A-Z][a-z]))|[_\d]+|DUPLICATE\w*", " ", edid)
    return " ".join(re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])", s)).lower()


def casts() -> dict:
    """{role: the held things any palette casts it with}: story.json says `cup` and a palette says which cups those are."""
    out = {}
    for f in ("palettes.json", "palettes_outdoors.json", "goods.json"):
        d = json.loads((HERE / f).read_text())
        for p in ([d] if f == "goods.json" else d.values()):
            for k, of in (p.get("roles") or {}).items() if isinstance(p, dict) else ():
                for b in of if isinstance(of, list) else [of]:
                    out.setdefault(k, []).append(b["base"] if isinstance(b, dict) else b)
    return out


def rows(kit: Path) -> dict:
    """{id: {name, kind, size, words}} of every loose thing the placing code can lay."""
    from .furnish import size
    words, known = {}, {i["id"]: i for i in json.loads(ITEMS.read_text())["items"]}
    roles = casts()
    for w, of in json.loads((HERE / "story.json").read_text())["things"].items():
        for b in dict.fromkeys(q for b in of for q in ([b] if ":" in b else roles.get(b, ()))):
            if ":" in b and not b.startswith(("ware:", "ArgoniaOwn.esp:")):
                words.setdefault(b, []).append(w)
    loose = {b: (k, s) for k, v in json.loads((kit / "loose.json").read_text()).items() if isinstance(v, dict) for b, s in v["items"].items()}
    from .gives import nordic
    out, bad = {}, set(nordic({*words, *loose}))
    for b in sorted({*words, *loose} - bad):
        kind, box = loose.get(b, (None, None))
        try:
            box = box or [round(v, 2) for v in size(b)]
        except (Exception, SystemExit):  # noqa: BLE001 - a thing with no shape to lay is not offered
            continue
        i = known.get(b) or {}
        name = plain(i.get("edid") or "") or (words.get(b) or [""])[0]
        if name:
            out[b] = dict(name=name, kind=i.get("item_kind_id") or kind or "clutter", size=box, words=words.get(b, []))
    return out


def main(argv: list) -> int:
    d = Path(argv[0]) / "kits/core/furnish"
    got = rows(d)
    about = ("The held loose things to choose from, by id: the name, the kind, the size as it lies (metres: width, depth, height) and the words it goes by. "
             "Put the ids of what lies there in `items` of a goods row. Written by skyrim-argonia (tools/places/placing/held.py); names and sizes only.")
    (d / "held.json").write_text('{"about": ' + json.dumps(about) + ',\n "things": {\n' + ",\n".join(f"  {json.dumps(b)}: {json.dumps(r)}" for b, r in got.items()) + "\n }}\n")
    print(f"{len(got)} held loose things")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
