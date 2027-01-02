"""A designed dungeon's one page (its map, its steps, its pictures and its 3D rooms), put beside whichever page shows it.

    python3 -m tools.newworld.design_pages.dungeon_pages OUT    the Atlas's folder of finished designs alone: writes OUT/designs, prints what to publish

There is one copy of everything. The code is play/. What belongs to one dungeon is named by its card, newworld/sources/dungeons/<place id>.json, as `page`:

    "page": {"map": "<dir>/<name>.js", "words": "<dir>/<name>.js", "rooms": ["<dir>/puzzle-<name>.js"]}

`map` holds the squares and the people (Paper.dungeon), `words` what the reader reads (DESIGNS), `rooms` the 3D rooms, if there are any. <name> is the dungeon's id in
both files. The paths are from the top of the repository, so a file is moved by changing the card. Two pages read the cards through here: the review page shows every
dungeon that has a page (reauthoring.py), and the Atlas shows those whose card says that the design has passed its reviews (map_page.py)."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CARDS = Path("newworld/sources/dungeons")
PLAY = Path("tools/newworld/design_pages/play")
THREE = Path("tools/places/studio/web/vendor/three-0.170.0/three.module.min.js")
SHARED = (PLAY / "core.js", PLAY / "view.js", PLAY / "view.css", PLAY / "base.css", PLAY / "puzzle.js", THREE)
ATLAS = PLAY / "atlas.js"                                                        # how the Atlas lists the designs and opens one
PASSED = ("reviewed", "built")
KINDS = ("plain", "small puzzle", "Dark Souls", "major", "stealth")
STATUS = {"built": "This dungeon is built in the game.", "reviewed": "This is a finished design. Nothing of it is built in the game yet."}
ENDS, GETS = ("How it ends",), ("What you get", "What you win")                  # what every page says of its dungeon before the walk through it begins
READ = """const [core, map, words, id] = process.argv.slice(1); globalThis.Paper = require(core); require(map); require(words); const d = DESIGNS[id];
console.log(JSON.stringify({ parts: d.parts, stops: d.stops.map(s => ({ name: s.name, next: s.next || "", stages: s.stages || [], said: [s.text, s.answer, s.then].filter(Boolean).join(" ") })) }));"""
FONTS = "https://fonts.googleapis.com/css2?family=Alegreya:ital,wght@0,400;0,500;0,700;1,400&family=Alegreya+Sans:wght@400;500;700&family=IM+Fell+English:ital@0;1&display=swap"


def cards(root: Path = ROOT) -> dict:
    return {p.stem: json.loads(p.read_text()) for p in sorted((root / CARDS).glob("*.json"))}


def passed(all_cards: dict) -> dict:
    return {i: c for i, c in all_cards.items() if c.get("state") in PASSED and c.get("page")}


def files(card: dict) -> list[str]:
    """The repository's files that are this dungeon's own."""
    p = card.get("page") or {}
    return [x for x in (p.get("map"), p.get("words"), *(p.get("rooms") or [])) if x]


def faults(place: str, card: dict, root: Path = ROOT) -> list[str]:
    """What stops a dungeon's page from opening. Once the design has passed its reviews it has to have one."""
    p = card.get("page")
    if not p:
        return [f"{place}: its design has passed and no page opens for it (`page`, as tools/newworld/design_pages/dungeon_pages.py says)"] if card.get("state") in PASSED else []
    out = [f"{place}: page has no {k}" for k in ("map", "words") if not p.get(k)]
    out += [f"{place}: page: no file at {x}" for x in files(card) if not (root / x).is_file()]
    if not out and Path(p["map"]).name != Path(p["words"]).name:
        out.append(f"{place}: page: map and words have the same file name, the dungeon's id")
    return out + ([] if out else untold(place, card, root))


def untold(place: str, card: dict, root: Path = ROOT) -> list[str]:
    """What the reader is never told: how it ends, what they get, and each stage of a major dungeon's boss (`stages` on its place: the words that each one begins with, in order)."""
    if not shutil.which("node"):
        return []
    p = card["page"]
    r = subprocess.run(["node", "-e", READ, *(str((root / f).resolve()) for f in (PLAY / "core.js", p["map"], p["words"])), Path(p["map"]).stem], capture_output=True, text=True, timeout=60)
    if r.returncode:
        return [f"{place}: page: it can't be read: {(r.stderr.strip().splitlines() or ['no reason given'])[-1]}"]
    page = json.loads(r.stdout)
    told = {head for head, words in page["parts"] if words.strip()}
    out = [f"{place}: page: no part is headed '{heads[0]}'" for heads in (ENDS, GETS) if not told & set(heads)]
    if card["kind"] == "major" and not any(len(s["stages"]) > 1 for s in page["stops"]):
        out.append(f"{place}: page: no place has the boss's `stages`, and a major dungeon's boss has at least two")
    if any(s["next"] for s in page["stops"]):
        out += [f"{place}: page: '{s['name']}' doesn't say how to get to the next number (`next`)" for s in page["stops"][:-1] if not s["next"].strip()]
    for s in page["stops"]:
        at = 0
        for stage in s["stages"]:
            at = s["said"].find(stage, at) + 1
            if not at:
                out.append(f"{place}: page: '{s['name']}' doesn't tell its stage '{stage}', or tells it out of order")
                break
    return out


def name(card: dict, root: Path = ROOT) -> str:
    """The dungeon's name as its own page gives it."""
    f = root / card["page"]["words"]
    found = re.search(r'\bname: *"([^"]+)"', f.read_text()) if f.is_file() else None
    return found.group(1) if found else ""


def entry(place: str, card: dict) -> dict:
    """What a page knows of a dungeon before it's opened."""
    return {"place": place, "name": name(card), "id": Path(card["page"]["map"]).stem, "kind": card["kind"][0].upper() + card["kind"][1:], "length": card.get("length", ""),
            "status": STATUS.get(card.get("state"), ""), "rooms": [Path(r).name for r in card["page"].get("rooms") or []]}


def ordered(some: dict) -> list[dict]:
    return [entry(i, c) for i, c in sorted(some.items(), key=lambda x: (KINDS.index(x[1]["kind"]), x[0]))]


def put(to: Path, some: dict, root: Path = ROOT, extra: str = "") -> str:
    """The folder a page loads the dungeons from, made new: the shared code, each dungeon's files, and list.js. Returns the stamp that makes a browser fetch the new ones."""
    from tools.newworld import bands
    shutil.rmtree(to, ignore_errors=True)
    to.mkdir(parents=True)
    for f in SHARED:
        shutil.copyfile(root / f, to / f.name)
    (to / "bands.js").write_text(f"window.PAPER_BANDS={json.dumps(bands.play())}")
    for c in some.values():
        name = Path(c["page"]["map"]).stem
        shutil.copyfile(root / c["page"]["map"], to / f"{name}.js")
        shutil.copyfile(root / c["page"]["words"], to / f"{name}-page.js")
        for r in c["page"].get("rooms") or []:
            shutil.copyfile(root / r, to / Path(r).name)
    stamp = hashlib.sha256(b"".join(f.read_bytes() for f in sorted(to.iterdir()))).hexdigest()[:10]
    (to / "list.js").write_text(f"window.PAPER_DUNGEONS={json.dumps(ordered(some), ensure_ascii=False)};window.PAPER_V={json.dumps('?' + stamp)};window.PAPER_FONTS={json.dumps(FONTS)};\n{extra}")
    return stamp


def atlas(to: Path, root: Path = ROOT) -> str:
    """The Atlas's own folder: only the designs that have passed. list.js is all that the Atlas loads before somebody opens one."""
    return put(to, passed(cards(root)), root, (root / ATLAS).read_text())


def key(root: Path = ROOT) -> str:
    """Everything the Atlas's designs are made from, so that a change to any of it makes the Atlas owed. A card counts only for what the page shows of it."""
    from tools.newworld import bands
    some, h = passed(cards(root)), hashlib.sha256()
    h.update(json.dumps([{i: entry(i, c) for i, c in some.items()}, bands.play(), FONTS], sort_keys=True).encode())
    for f in [*SHARED, ATLAS, *(Path(x) for c in some.values() for x in files(c))]:
        p = root / f
        h.update(f.as_posix().encode() + b"\0" + (p.read_bytes() if p.is_file() else b"") + b"\0")
    return h.hexdigest()


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    bad = [x for i, c in cards().items() for x in faults(i, c)]
    if bad:
        print("\n".join(bad))
        return 1
    to = Path(argv[0]).resolve() / "designs"
    atlas(to)
    print(json.dumps([{"as": f"designs/{f.name}", "path": str(f)} for f in sorted(to.iterdir())]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
