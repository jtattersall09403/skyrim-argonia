"""How the new world builds, into its database (table building_style; schema.sql) and read back for one place.

Source (committed, the single truth): `newworld/sources/styles/building_styles.jsonl`, one row a line, keyed by
exactly one of culture_id, region_id, place_kind_id or place_id. A place's style is resolved, first to last, from:
its own row (only where its record or a ruling says so), its kind's (ruins, wrecks, caves: the builders are long gone),
its culture's, then its region's. Every region and every culture has a row, so every place resolves.

    python3 -m tools.newworld.stylesdb load            # rewrite the table alone (build_db does it with the rest)
    python3 -m tools.newworld.stylesdb check           # every place resolves; every kit id is a held mod
    python3 -m tools.newworld.stylesdb show <place>    # a place's style, where it comes from, its grounding
    python3 -m tools.newworld.stylesdb page [--out P]  # the kit trials page's per-region data (styles-by-region.json)
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from tools.argonia_world import db
from tools.newworld import frame as f

STYLES = f.ROOT / "sources" / "styles" / "building_styles.jsonl"
DEPENDENCIES = f.ROOT.parent / "mods" / "dependencies.json"
PAGE_OUT = f.ROOT / "sources" / "styles" / "styles-by-region.json"
TABLE = "building_style"
KEYS = ("place_id", "place_kind_id", "culture_id", "region_id")   # resolution order, first to last
COLUMNS = ("builds", "materials", "form", "reference", "kits", "grounding", "source")
BASE_GAME = "skyrim"


def rows(path: Path = STYLES) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def load(w, path: Path = STYLES) -> None:
    for r in rows(path):
        w.insert(TABLE, id=r["id"], **{k: r.get(k) for k in KEYS}, **{c: r.get(c) for c in COLUMNS})


def reload() -> db.World:
    w = db.open(f.ROOT, cache=False)
    w._begin()
    w.con.execute(f'DELETE FROM "{TABLE}"')
    w.dirty.add(TABLE)
    load(w)
    w.save()
    return w


def held_mods(path: Path = DEPENDENCIES) -> set[str]:
    ids: set[str] = {BASE_GAME}

    def walk(o):
        if isinstance(o, dict):
            if "id" in o and "name" in o:
                ids.add(o["id"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(json.loads(path.read_text()))
    return ids


def index(styles: list[dict]) -> dict[tuple[str, str], dict]:
    return {(k, r[k]): r for r in styles for k in KEYS if r.get(k)}


def resolve(place: dict, idx: dict) -> tuple[dict | None, str | None]:
    """The style row a place takes and the key it came by (place_id, place_kind_id, culture_id or region_id)."""
    for k, v in (("place_id", place["id"]), ("place_kind_id", place.get("place_kind_id")),
                 ("culture_id", place.get("culture_id")), ("region_id", place.get("region_id"))):
        if v and (k, v) in idx:
            return idx[(k, v)], k
    return None, None


def world_rows(w, table: str) -> list[dict]:
    return [dict(r) for r in w.query(f'SELECT * FROM "{table}"')]


def check(w=None, styles: list[dict] | None = None) -> list[str]:
    w = w or db.open(f.ROOT)
    styles = rows() if styles is None else styles
    idx, errs = index(styles), []
    held = held_mods()
    for r in styles:
        if sum(1 for k in KEYS if r.get(k)) != 1:
            errs.append(f"{r['id']}: keys exactly one of {', '.join(KEYS)}")
        for m in (r.get("kits") or "").split():
            if m not in held:
                errs.append(f"{r['id']}: kit {m!r} is not a held mod (mods/dependencies.json)")
        for c in ("builds", "materials", "form", "source"):
            if not (r.get(c) or "").strip():
                errs.append(f"{r['id']}: {c} is empty")
    for c in world_rows(w, "culture"):
        if ("culture_id", c["id"]) not in idx:
            errs.append(f"culture {c['id']}: no building style")
    for g in world_rows(w, "region"):
        if ("region_id", g["id"]) not in idx:
            errs.append(f"region {g['id']}: no building style")
    for p in world_rows(w, "place"):
        if resolve(p, idx)[0] is None:
            errs.append(f"place {p['id']}: resolves to no building style")
    return errs


def show(pid: str, w=None) -> str:
    w = w or db.open(f.ROOT)
    p = next((r for r in world_rows(w, "place") if r["id"] == pid), None)
    if p is None:
        return f"no place {pid!r}"
    r, by = resolve(p, index(rows()))
    if r is None:
        return f"{pid}: no building style"
    out = [f"{p['name']} ({pid}): style {r['id']}, by its {by.replace('_id', '').replace('_', ' ')}"]
    out += [f"  {c}: {r.get(c) or ('none held yet' if c == 'kits' else '-')}" for c in COLUMNS]
    return "\n".join(out)


def page_data(w=None) -> dict:
    """Per region: its cultures with their styles, the region's own style, its place kinds and counts, held kits."""
    w = w or db.open(f.ROOT)
    idx = index(rows())
    cultures = {c["id"]: c for c in world_rows(w, "culture")}
    kinds = {k["id"]: k["label"] for k in world_rows(w, "place_kind")}
    places = world_rows(w, "place")

    def style(r):
        return None if r is None else {
            "id": r["id"], "builds": r["builds"], "materials": r["materials"], "form": r["form"],
            "reference": r.get("reference"), "kits": (r.get("kits") or "").split(),
            "grounding": r["grounding"], "source": r["source"]}

    regions = []
    for g in sorted(world_rows(w, "region"), key=lambda g: (g["kind"] != "land", g["name"])):
        here = [p for p in places if p["region_id"] == g["id"]]
        by_culture = Counter(p["culture_id"] for p in here if p.get("culture_id"))
        rs = idx.get(("region_id", g["id"]))
        kits = sorted({m for p in here for m in ((resolve(p, idx)[0] or {}).get("kits") or "").split()}
                      | set((rs or {}).get("kits", "") and rs["kits"].split() or []))
        regions.append({
            "id": g["id"], "name": g["name"], "kind": g["kind"],
            "style": style(rs),
            "summary": (f"{rs['form']} {rs['builds']} Built of {rs['materials'][0].lower()}{rs['materials'][1:]}"
                        if rs else None),
            "cultures": [{"id": c, "name": cultures[c]["name"], "places": n,
                          "style": style(idx.get(("culture_id", c)))} for c, n in by_culture.most_common()],
            "place_kinds": [{"id": k, "label": kinds.get(k, k), "count": n}
                            for k, n in Counter(p["place_kind_id"] for p in here).most_common()],
            "places": len(here),
            "kits_held": kits,
            "pictures": False, "concept_art": False, "kit_trials": g["id"] == "arnesian-jungle",
        })
    return {"about": "Building style per region of the new world, from the building_style table "
                     "(newworld/sources/styles/building_styles.jsonl; tools/newworld/stylesdb.py page). "
                     "pictures, concept_art: false where none exist yet; kit_trials: true where the page "
                     "already shows trials (the Arnesian jungle, for Tsonac).",
            "overrides": [style(r) for r in rows() if r.get("place_id")],
            "regions": regions}


def region_markdown(region_id: str, root: Path | None = None) -> str:
    """The region's building styles as a markdown section (its own row, then each culture of its places), for the
    story explorer's region page; read straight from the source rows, so the page shows them with no database."""
    base = (root / "newworld") if root else f.ROOT
    styles = rows(base / "sources" / "styles" / "building_styles.jsonl")
    idx = index(styles)
    dbdir = base / "story" / "data" / "db"

    def jl(name):
        p = dbdir / f"{name}.jsonl"
        return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []
    names = {c["id"]: c["name"] for c in jl("culture")}
    here = sorted((r for r in jl("region_culture") if r["region_id"] == region_id), key=lambda r: -r["places"])
    parts = [("The region", idx.get(("region_id", region_id)))]
    parts += [(names.get(r["culture_id"], r["culture_id"]), idx.get(("culture_id", r["culture_id"]))) for r in here]
    out = []
    for who, r in parts:
        if r is None:
            continue
        kits = ", ".join((r.get("kits") or "").split()) or "none held yet"
        out.append(f"- **{who}**: {r['form']} {r['builds']} Materials: {r['materials']} Held kits: {kits}. "
                   f"Grounding: {r['grounding']} ({r['source']}).")
    return "\n\n## How they build\n\n" + "\n".join(out) + "\n" if out else ""


def main(argv: list[str]) -> int:
    if argv[:1] == ["load"]:
        w = reload()
        print({TABLE: len(w.rows(TABLE))})
        return 0
    if argv[:1] == ["check"]:
        errs = check()
        print("\n".join(errs) or f"building styles: {len(rows())} rows, every place resolves")
        return 1 if errs else 0
    if argv[:1] == ["show"] and len(argv) > 1:
        print(show(argv[1]))
        return 0
    if argv[:1] == ["page"]:
        out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else PAGE_OUT
        out.write_text(json.dumps(page_data(), indent=1, ensure_ascii=False) + "\n")
        print(out)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
