"""A place's design table held to the place: every building row of a design document under
`docs/design/places/<place>-*.md` whose table has the columns `Name on the door`, `Ref` and `Door` names a building
that stands (its ref in the exterior), entered by a load door that stands, whose room carries the name on the door.

`python -m tools.places.design_table <place>` prints the faults; `draft check` runs `faults`."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "design" / "places"
PLACES = ROOT / "newworld" / "places"


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _ident(cell: str) -> str:
    return cell.strip().strip("`").strip()


def rows(text: str) -> list[dict]:
    """Every row of every table in the text that has the three columns, as {column: cell}."""
    out, head = [], None
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            head = None
            continue
        cells = _cells(line)
        if head is None:
            head = cells if {"Name on the door", "Ref", "Door"} <= set(cells) else []
            continue
        if not head or set(line.replace("|", "").strip()) <= set("-: "):
            continue
        out.append(dict(zip(head, cells)))
    return out


def faults(place_id: str, pdir: Path | None = None, docs: Path = DOCS) -> list[str]:
    pdir = pdir or PLACES / place_id
    refs = {}
    ext = pdir / "spaces" / "exterior" / "refs.jsonl"
    if ext.exists():
        for line in ext.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                refs[r["id"]] = r
    names = {}
    for sj in (pdir / "spaces").glob("*/space.json"):
        d = json.loads(sj.read_text())
        names[d.get("space_id") or sj.parent.name] = d.get("name")
    bad = []
    for doc in sorted(docs.glob(f"{place_id}-*.md")):
        for row in rows(doc.read_text()):
            no = row.get("No.") or "?"
            name = row["Name on the door"]
            what = f"{doc.name} building {no} ({name})"
            ref, door = _ident(row["Ref"]), _ident(row["Door"])
            rid, did = f"{place_id}.{ref}", f"{place_id}.{door}"
            if not ref or rid not in refs:
                bad.append(f"{what}: its ref {ref or '(none)'} does not stand")
            if not door or did not in refs:
                bad.append(f"{what}: its door {door or '(none)'} does not stand")
                continue
            to = (refs[did].get("door") or {}).get("to_space")
            if not to:
                bad.append(f"{what}: {door} is not a door into a room")
            elif not name.startswith("(") and names.get(to) != name:
                bad.append(f"{what}: {door} opens into {to}, whose door shows {names.get(to)!r}")
    return bad


def main(argv: list[str]) -> int:
    bad = faults(argv[0])
    for b in bad:
        print(b)
    print(f"{argv[0]}: {len(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
