"""What the owner's city kit built for a place's services, and its signs kept as he authored them (skills
place-kit-intake, section 7, and place-signs, A kit-built place's signs).

    python -m tools.places kit_services table <place> [--draft <ProjectDraft>]   # write kit_services.json and print it
    python -m tools.places kit_services check <place>                            # the signs against the table

The table (`newworld/places/<place>/kit_services.json`), made at intake from the place's kit refs (and, given the kit's
`ProjectDraft`, its reserved spots by role and its door slots):

    {"buildings": [{"section", "signs": [model...], "banners": [model...], "stations": {model: n}, "roles": {role: n}, "doors": n}],
     "stations": [{"id", "section", "model", "pos"}],            every outdoor station: a boat, a raft, a stall, a pitch
     "signs": [{"id", "kit", "base", "model", "pos", "rot", "scale", "section"}]}

A kit sign is a kit model whose name says it is a sign, a guild board or door flags (SIGN); a kit banner (BANNER) is
listed under its building but not held: it may be swapped for the owning faction's banner of ours, and ours may be
added by place-signs. The check fails a kit place where a sign of the table is missing from the refs, or stands with
another base, place, turn or scale, and where a sign the kit did not place is added (a ref with no `kit` whose base is
a sign of the kit or a sign, not a banner or hanging, of our palette): the kit's signs are the owner's own work
(owner, chat, 2026-12-19).
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "newworld" / "places"
KIT_FILE = ROOT / "newworld" / "sources" / "own" / "kit_statics.json"
TABLE = "kit_services.json"
SIGN = re.compile(r"Sign|GuildBoard|DoorFlags", re.I)
BANNER = re.compile(r"Banner", re.I)
STATION = re.compile(r"Boat|Canoe|Raft|Barge|Stall|Pitch|Cart|Coach|Berth|Wagon", re.I)
POS_TOL = 1.0          # game units
ROT_TOL = 1e-3         # radians


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def _models(kit_file: Path = KIT_FILE) -> dict[str, str]:
    d = json.loads(kit_file.read_text()) if kit_file.exists() else {}
    return {k: v.get("kit") or "" for k, v in d.items()}


def is_kit(pdir: Path) -> bool:
    f = pdir / "place.json"
    return f.exists() and json.loads(f.read_text()).get("kind") == "kit"


def table(place: str, draft: Path | None = None, places: Path = PLACES, kit_file: Path = KIT_FILE) -> dict:
    pdir = places / place
    models = _models(kit_file)
    refs = _jsonl(pdir / "spaces" / "exterior" / "refs.jsonl")
    bld: dict[str, dict] = defaultdict(lambda: {"signs": [], "banners": [], "stations": Counter(), "roles": Counter(), "doors": 0})
    signs, stations = [], []
    for r in refs:
        if not r.get("kit"):
            continue
        m, sec = models.get(r.get("base"), ""), r["kit"].get("section") or ""
        if SIGN.search(m):
            bld[sec]["signs"].append(m)
            signs.append({"id": r["id"], "kit": r["kit"].get("id"), "base": r["base"], "model": m, "pos": r["pos"],
                          "rot": r.get("rot") or [0, 0, 0], "scale": r.get("scale", 1), "section": sec})
        elif BANNER.search(m):
            bld[sec]["banners"].append(m)
        elif STATION.search(m):
            bld[sec]["stations"][m.split("_")[0]] += 1
            stations.append({"id": r["id"], "section": sec, "model": m, "pos": r["pos"]})
    if draft:
        secs = {s for s in bld} | {r["kit"].get("section") for r in refs if r.get("kit")}
        for x in json.loads((draft / "reservations.json").read_text()):
            # a light kit says the building a spot belongs to, or none for the street
            sec = x["section"] if "section" in x else x.get("building") or "streets"
            if "section" not in x or sec in secs:
                bld[sec]["roles"][x.get("role") or "?"] += 1
        for x in json.loads((draft / "interactions.json").read_text()):
            sec = (x.get("slot") or "").split("/")[0]
            if sec in secs and x.get("role") == "entry":
                bld[sec]["doors"] += 1
            elif x.get("role") == "entry" and sec not in secs:
                bld[x["slot"].split("/", 1)[1].split(".")[0]]["doors"] += 1
    out = {"buildings": [{"section": s, "signs": v["signs"], "banners": v["banners"], "stations": dict(v["stations"]), "roles": dict(v["roles"]),
                          "doors": v["doors"]} for s, v in sorted(bld.items())
                         if v["signs"] or v["banners"] or v["stations"] or v["roles"] or v["doors"]],
           "stations": stations, "signs": signs}
    return out


def faults(place: str, places: Path = PLACES, kit_file: Path = KIT_FILE) -> list[str]:
    pdir = places / place
    if not is_kit(pdir):
        return []
    tf = pdir / TABLE
    if not tf.exists():
        return [f"kitsigns: {place} is kit-built and has no {TABLE}: make it at intake "
                f"(`python -m tools.places kit_services table {place} --draft <ProjectDraft>`, place-kit-intake)"]
    want = {s["id"]: s for s in json.loads(tf.read_text()).get("signs") or []}
    kit_sign_bases = {k for k, m in _models(kit_file).items() if SIGN.search(m)}
    try:
        from tools.places.search.signs import palette
        ours = {k for k, v in palette().items() if not re.search(r"banner|hanging", str(v.get("kind")))}
    except Exception:  # noqa: BLE001 - the palette is optional for a fixture
        ours = set()
    bad, seen = [], set()
    for f in sorted((pdir / "spaces").glob("*/refs.jsonl")):
        for r in _jsonl(f):
            w = want.get(r["id"])
            if w:
                seen.add(r["id"])
                moved = (r.get("base") != w["base"] or math.dist(r["pos"], w["pos"]) > POS_TOL
                         or any(abs(a - b) > ROT_TOL for a, b in zip(r.get("rot") or [0, 0, 0], w["rot"]))
                         or abs(float(r.get("scale", 1)) - float(w["scale"])) > 1e-6 or f.parent.name != "exterior")
                if moved:
                    bad.append(f"kitsigns: {r['id']} ({w['model']}) is not as the kit placed it: the kit's signs are "
                               f"kept exactly (place-signs, A kit-built place's signs)")
            elif not r.get("kit") and (r.get("base") in kit_sign_bases or r.get("base") in ours):
                bad.append(f"kitsigns: {r['id']} ({r.get('base')}) is a sign or banner the kit did not place: a "
                           f"kit-built place takes no sign of ours; take it down (place-signs, A kit-built place's signs)")
    bad += [f"kitsigns: {i} ({w['model']}) of the kit is missing: put it back as the kit placed it" for i, w in
            want.items() if i not in seen]
    return bad


def main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="python -m tools.places kit_services")
    ap.add_argument("cmd", choices=("table", "check"))
    ap.add_argument("place")
    ap.add_argument("--draft", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "table":
        t = table(a.place, a.draft)
        (PLACES / a.place / TABLE).write_text(json.dumps(t, indent=1) + "\n")
        for b in t["buildings"]:
            print(f"{b['section']:<28} doors {b['doors']}  roles {b['roles']}  stations {b['stations']}  signs {b['signs']}")
        print(f"{len(t['signs'])} kit signs, {len(t['stations'])} outdoor stations")
        return 0
    bad = faults(a.place)
    print("\n".join(bad) or "kitsigns: PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
