"""How each place of the province is built and what its outline is: one design a place, and the proof that no two
outlines are alike.

Source (committed, the single truth): `newworld/sources/styles/place_designs.jsonl`, one row a place, written by hand
to docs/design/province-silhouettes.md. A row's `method` says how the place is made: `kit` (custom from the kits in
`kit`), `source` (a source place the owner allows), `drafted` (it stands already; its row describes it as it is) or
`owner` (the owner's own concept art). Everything else that says how a place is built reads it from here: the place's
building style (stylesdb), its look and source notes (build_db) and the kits' lists of places (`kits`, below).

    python3 -m tools.newworld.place_designs check               every place designed, every row whole, outlines apart
    python3 -m tools.newworld.place_designs closest [-n 20]     the closest pairs, and the closest among neighbours
    python3 -m tools.newworld.place_designs table --out F.md    the table of every place's outline and its nearest likeness
    python3 -m tools.newworld.place_designs built <place> --mesh <place.obj>   the finished place against its design
    python3 -m tools.newworld.place_designs kits [--from register.json]
                                                               newworld/places/kits.jsonl again: our copy of the register
                                                               of kits (kits/register.json on the kit repository's main),
                                                               each family of kits with the places whose designs use it
    python3 -m tools.newworld.place_designs register [kit|rocks|city|...]   every kit we have (or one, or a kind): what it
                                                               is for, where it is, cost, picture, how to take it, the
                                                               places that stand on it today and, for one kit, its pieces
    python3 -m tools.newworld.place_designs sheets --out DIR    the outlines drawn, a sheet for each family, at one scale
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

from tools.newworld import frame as f
from tools.newworld import outlines

DESIGNS = f.ROOT / "sources" / "styles" / "place_designs.jsonl"
# What a design is checked by, a row a place in a file of its own beside the designs: the trick no other place shares,
# what the quests and stories need of it, and the building blocks it waits for. `rows` gives them joined.
CHECKS, CHECKED = "place_checks.jsonl", ("trick", "quest_needs", "story_needs", "blocks_owed")
KITS = f.ROOT / "places" / "kits.jsonl"
STATICS = f.ROOT / "sources" / "own" / "kit_statics.json"
KIT_REPO = Path.home() / "codex-city-kit-builder"
PLACES = f.ROOT / "story" / "data" / "db" / "place.jsonl"
METHODS = ("kit", "source", "drafted", "owner")
OURS = ("kit", "source")                                       # the rows that carry a whole design
SHORT = ("place_id", "method", "family", "shape", "crown", "stance", "silhouette", "outline")
WHOLE = (*SHORT, "tradition", "form", "landmark", "environment", "reason", "offers", "role", "builds", "materials",
         "kit", "grounding")
# What a minor place authored whole says besides (docs/design/province-silhouettes.md, "What a place is authored to").
# Its `landmark` is the one odd thing found only there, its `builds` what the place is made of, its `reason` why, and
# its `offers` what a player carries away or learns.
AUTHORED = ("what", "overworld", "approach", "water", "plants", "ground", "custom", "now", "surprise", "sense", "apart")
UNDER = ("none", "small", "large", "sprawling")
# The five things no other place of the province may share, each in a few words ("no sibling shares the trick").
TRICK = ("mass", "odd", "under", "does", "takes")
SHAPES = {
    "arch": "a mass with an opening through it", "bell": "a bell standing on its mouth", "block": "a square mass, flat on top",
    "bridge": "a mass carried over a gap", "bulb": "a round mass wider than its foot", "canopy": "a broad crown over thin legs",
    "cleft": "a mass split from its top", "colonnade": "a row of posts with nothing between", "cone": "one point on a wide foot",
    "cone-group": "several points together", "crescent": "a curve open on one side", "crown-deck": "a floor carried high",
    "dome": "one round roof", "dome-group": "several round roofs", "drum": "a round upright wall", "fallen": "a tall thing lying down",
    "fan": "a slope spread from one end", "fang": "one broken upright", "fishbone": "short rows off one long line",
    "frame": "crossed or braced legs", "gabled": "steep gable ends", "heap": "a pile with no straight line",
    "hull": "a ship's body", "hump": "a low rounded back", "ledge": "shelves on an upright face", "line": "a long low row",
    "long-roof": "one long ridge", "mast-group": "several thin uprights", "mound": "a raised round ground with things on it",
    "nest": "a bowl or ball hung or perched", "notch": "a gap cut in a slope", "palisade": "a wall of points",
    "pit": "a hollow with a rim", "pyramid": "steps up to one top", "raft-field": "a flat field on water",
    "ribs": "a row of curved bones", "ring": "a circle round an open middle", "root-arch": "roots standing over a hollow",
    "saddle": "two high ends with a dip between", "sail": "a leaning sheet", "screen": "a thin high wall",
    "spike": "one thin point", "spiral": "a coil that rises", "stair": "steps in one direction", "tower": "one upright mass",
    "tower-group": "several upright masses", "trunk": "a thick stem",
    "beast": "the body of a creature", "figure": "a carved person or a part of one", "vessel": "a jar or shell, wide over a narrow foot",
    "wave": "a curl about to fall", "cluster": "like forms standing close at different heights", "face": "a flat front with eyes and a mouth",
    "lattice": "a mass that the sky shows through", "stub": "what is left of something far larger",
}
ALIKE = 0.80          # no two places of the province may be more alike than this
NEAR_ALIKE = 0.70     # nor two places that a player can see on one journey
NEAR = 8              # each place's nearest neighbours that count as seen on one journey


def rows(path: Path = DESIGNS) -> list[dict]:
    out = [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()] if path.exists() else []
    more = path.with_name(CHECKS)
    out = joined(out, more.read_text(encoding="utf-8") if more.exists() else "")
    for d in out:
        if authored(d):                                        # its setting is said thing by thing
            d.setdefault("environment", " ".join(d.get(k, "") for k in ("water", "plants", "ground")).strip())
    return out


def joined(designs: list[dict], checks: str) -> list[dict]:
    own = {c["place_id"]: c for c in (json.loads(ln) for ln in checks.splitlines() if ln.strip())}
    return [d | own.get(d.get("place_id"), {}) for d in designs]


def write(designs: list[dict], path: Path = DESIGNS) -> None:
    """The designs and what they are checked by, each into its file."""
    def text(rs):
        return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rs)
    path.write_text(text({k: v for k, v in d.items() if k not in CHECKED} for d in designs), encoding="utf-8")
    path.with_name(CHECKS).write_text(text(r for d in designs if len(r := {k: d[k] for k in ("place_id", *CHECKED) if d.get(k)}) > 1), encoding="utf-8")


def authored(d: dict) -> bool:
    """A minor place authored whole: it says what is under it."""
    return "under" in d


def places(path: Path = PLACES) -> dict[str, dict]:
    return {p["id"]: p for p in (json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip())}


def look(d: dict) -> str:
    """The record's look note of a place with a whole design."""
    return " ".join(d[k] for k in ("silhouette", "form", "landmark"))


def _kits(d: dict) -> list[str]:
    return [k.strip() for k in re.split(r",(?![^(]*\))", d.get("kit", "")) if k.strip()]      # a comma in brackets is no break


def kit_names(path: Path = KITS) -> dict[str, str]:
    return {k["id"]: k["name"] for k in (json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip())}


def source_note(d: dict, kit_names: dict[str, str]) -> str:
    """The record's source note ("Built from") of a place with a whole design."""
    if d["method"] == "source":
        return d["source_note"]
    named = [kit_names.get(re.sub(r" \(.*", "", k), re.sub(r" \(.*", "", k)) + (f" with its {m.group(1)}" if (m := re.search(r"\((.*)\)", k)) else "")
             for k in _kits(d)]
    said = named[0] if len(named) == 1 else ", ".join(named[:-1]) + " and " + named[-1]
    return f"Built custom from the kit{'s' if len(named) > 1 else ''} {said}, to an outline of its own."


def kit_places(designs: list[dict], kits: list[dict]) -> dict[str, list[str]]:
    """Each kit's places: every kit-built place whose design uses it, and the others (drafted, the owner's, a source
    place) that the kit's row lists already."""
    built = {d["place_id"] for d in designs if d["method"] == "kit"}
    uses = {k["id"]: {p for p in k["places"] if p not in built or k.get("kind", "family") != "family"} for k in kits}
    for d in designs:
        for k in {re.sub(r" \(.*", "", k) for k in _kits(d)} & set(uses):
            uses[k].add(d["place_id"])
    return {k: sorted(v) for k, v in uses.items()}


def register(file: Path | None = None) -> list[dict]:
    """The rows of the register of kits: a file of it, or the kit repository's main as last fetched."""
    text = file.read_text(encoding="utf-8") if file else subprocess.run(
        ["git", "-C", str(KIT_REPO), "show", "origin/main:kits/register.json"], capture_output=True, text=True, check=True).stdout
    return json.loads(text)["kits"]


def sync_kits(designs: list[dict], kits: list[dict], path: Path = KITS) -> int:
    """Write our copy of the register. The count of rows that changed."""
    was = {k["id"]: k for k in rows(path)}
    want = kit_places(designs, kits)
    new = [{f: v for f, v in k.items() if f not in ("owed", "borrows")} | {"places": want[k["id"]]} for k in kits]
    path.write_text("".join(json.dumps(k, ensure_ascii=False) + "\n" for k in new), encoding="utf-8")
    return sum(was.get(k["id"]) != k for k in new) + len(was.keys() - {k["id"] for k in new})


def owner(row: dict, kits: list[dict]) -> str | None:
    """The kit a static of ours belongs to: the row whose `models` start its namespace and name, the longest first."""
    name = f"{row['namespace']}:{row['kit']}"
    got = [(len(m), k["id"]) for k in kits for m in k.get("models") or [] if name.startswith(m)]
    return max(got)[1] if got else None


def used(kits: list[dict], place: str | None = None, places: Path = f.ROOT / "places") -> dict[str | None, Counter]:
    """{kit: {(place, static id): pieces placed}} from the places' own rows; None holds what no row owns."""
    own = {i: owner(r, kits) for i, r in json.loads(STATICS.read_text(encoding="utf-8")).items()}
    out: dict[str | None, Counter] = defaultdict(Counter)
    for file in sorted(places.glob(f"{place or '*'}/spaces/*/refs.jsonl")):
        for base in re.findall(r'"base": ?"(ArgoniaOwn\.esp:[^"]+)"', file.read_text(encoding="utf-8")):
            if base in own:
                out[own[base]][file.parts[-4], base] += 1
    return out


def unregistered(place: str | None = None, kits: list[dict] | None = None, places: Path = f.ROOT / "places") -> list[str]:
    """A place may stand only on kits the register has (skill place-source, rule 7)."""
    names = {i: r["kit"] for i, r in json.loads(STATICS.read_text(encoding="utf-8")).items()}
    lost = defaultdict(Counter)
    for (p, base), n in used(rows(KITS) if kits is None else kits, place, places).get(None, {}).items():
        lost[p][names[base]] += n
    return [f"{p}: {sum(c.values())} pieces of a kit the register of kits lacks ({', '.join(sorted(c)[:3])}): give the kit its row in "
            "kits/register.json of the kit repository, then `python3 -m tools.newworld.place_designs kits`" for p, c in sorted(lost.items())]


def reading(kits: list[dict], what: str | None) -> list[str]:
    """The register as a person reads it: every kit, one kind of them, or one kit whole with its pieces."""
    picked = [k for k in kits if what in (None, k["id"], k["kind"])]
    if not picked:
        return [f"no kit or kind {what!r}: {', '.join(k['id'] for k in kits)}"]
    use, table, out = used(kits), json.loads(STATICS.read_text(encoding="utf-8")), []
    for k in picked:
        by = Counter()
        for (p, _), n in use.get(k["id"], {}).items():
            by[p] += n
        out += [f"{k['id']} ({k['kind']}, {k['state']}): {k['look']}",
                f"  made for {k.get('first_place') or ', '.join(k['places'][:3]) or 'no place yet'}; {k.get('repo')} {k.get('branch') or 'main'}"
                f"{' at ' + k['commit'] if k.get('commit') else ''}: {', '.join(k.get('folders') or []) or 'no folder yet'}",
                f"  cost: {k.get('cost') or 'not made yet'}; picture: {'docs/' + k['picture'] + ' in the kit repository' if k.get('picture') else 'none'}",
                f"  stands today in: {', '.join(f'{p} ({n})' for p, n in by.most_common()) or 'no place'}" if k.get("models") else "  stands today in: its pieces are counted with the kit whose models it uses"]
        out += [f"  {n}: {k[n]}" for n in ("pieces", "take") if k.get(n)]
        if what == k["id"]:
            out += [f"    {i}  {r['kit']}  {' x '.join(str(round((b - a) / 70, 1)) for a, b in zip(*r['bounds'], strict=True))} m"
                    for i, r in sorted(table.items(), key=lambda q: q[1]["kit"]) if owner(r, kits) == k["id"]]
    return out


def style_row(d: dict) -> dict:
    """The place's building style, as stylesdb's rows are written."""
    return {"id": f"place.{d['place_id']}", "place_id": d["place_id"], "builds": d["builds"], "materials": d["materials"],
            "form": d["form"], "grounding": "EXTRAPOLATED",
            "source": "newworld/sources/styles/place_designs.jsonl (docs/design/province-silhouettes.md)"}


def neighbours(where: dict[str, dict], n: int = NEAR) -> set[tuple[str, str]]:
    """The pairs of places a player meets one after the other: each place with its n nearest."""
    ids = sorted(where)
    out = set()
    for a in ids:
        near = sorted((math.dist((where[a]["world_x"], where[a]["world_y"]), (where[b]["world_x"], where[b]["world_y"])), b)
                      for b in ids if b != a)[:n]
        out |= {tuple(sorted((a, b))) for _, b in near}
    return out


def check(designs: list[dict] | None = None, where: dict[str, dict] | None = None, kits: set[str] | None = None) -> list[str]:
    designs = rows() if designs is None else designs
    where = places() if where is None else where
    kits = set(kit_names()) if kits is None else kits
    errs = []
    by = Counter(d["place_id"] for d in designs)
    errs += [f"{i}: {n} designs" for i, n in by.items() if n > 1]
    errs += [f"{i}: no place of that id" for i in by if i not in where]
    errs += [f"{i}: no design" for i in where if i not in by and i != "proving-ground"]
    for d in designs:
        i = d["place_id"]
        if d["method"] not in METHODS:
            errs.append(f"{i}: method {d['method']!r}, want one of {', '.join(METHODS)}")
        errs += [f"{i}: {k} is empty" for k in (WHOLE if d["method"] in OURS else SHORT) if (k != "kit" or d["method"] == "kit") and not str(d.get(k) or "").strip()]
        if authored(d):
            errs += [f"{i}: {k} is empty" for k in AUTHORED if not str(d.get(k) or "").strip()]
            u = d["under"]
            if u.get("scale") not in UNDER or not u.get("text"):
                errs.append(f"{i}: under wants a scale ({', '.join(UNDER)}) and a text")
            errs += [f"{i}: trick wants {k}, in a few words" for k in TRICK if not (d.get("trick") or {}).get(k)]
        if d.get("shape") not in SHAPES:
            errs.append(f"{i}: shape {d.get('shape')!r} is not one of place_designs.SHAPES")
        if d["method"] == "source" and not d.get("source_note"):
            errs.append(f"{i}: a source place needs its source_note")
        if d["method"] == "kit":
            errs += [] if d.get("interiors") else [f"{i}: interiors is empty (how many it has and of what kinds, and what sets them apart from other places')"]
            errs += [f"{i}: kit {k!r} is not in newworld/places/kits.jsonl" for k in {re.sub(r" \(.*", "", k) for k in _kits(d)} - kits]
        try:
            hung = outlines.floating(d["outline"])
        except (ValueError, TypeError) as e:
            errs.append(f"{i}: {e}")
            continue
        if hung > 1:
            errs.append(f"{i}: {hung:.0f} square metres of its outline hang in the air: give each mass something to stand on")
    said: dict = defaultdict(list)
    for d in designs:
        said[(d["shape"], d["crown"].lower())].append(d["place_id"])
    errs += [f"{', '.join(v)}: the same shape and the same crown" for v in said.values() if len(v) > 1]
    if any("outline" in e for e in errs):
        return errs
    near = neighbours({i: where[i] for i in by if i in where})
    for a, b, like, close in closest(designs, near):
        if like > ALIKE or (close and like > NEAR_ALIKE):
            errs.append(f"{a}, {b}: outlines {like:.2f} alike{' and next to each other' if close else ''} "
                        f"(at most {NEAR_ALIKE if close else ALIKE}): change the mass, height or roof line of one, not its ornament")
    return errs


def built(designs: list[dict], where: dict[str, dict], place: str, mesh: Path, up: str, metre: float) -> tuple[list[str], list[str]]:
    """(what was measured, faults) of a finished place against the outline it was designed to: its own side is the one of
    twelve round it that is most like its design; from that side no other place may be more like it than the pass marks."""
    lines = {d["place_id"]: d["outline"] for d in designs}
    side, own = max(((t, outlines.against(outlines.from_mesh(mesh, t, up, metre), {place: lines[place]})[place])
                     for t in range(0, 180, 15)), key=lambda q: q[1])
    like = outlines.against(outlines.from_mesh(mesh, side, up, metre), {i: t for i, t in lines.items() if i != place})
    near = {i for q in neighbours({i: where[i] for i in lines}) if place in q for i in q}
    top = sorted(like.items(), key=lambda q: -q[1])[:3]
    said = [f"{place}: {own:.2f} like its design, seen from {side} degrees round; next {', '.join(f'{i} {v:.2f}' for i, v in top)}"]
    errs = [f"{place} as built is more like {i} ({v:.2f}) than like its own design ({own:.2f})" for i, v in top[:1] if v >= own]
    errs += [f"{place} as built is {v:.2f} like {i}{', next to it' if i in near else ''} (at most {NEAR_ALIKE if i in near else ALIKE})"
             for i, v in like.items() if v > (NEAR_ALIKE if i in near else ALIKE)]
    return said, errs


def closest(designs: list[dict], near: set[tuple[str, str]]) -> list[tuple[str, str, float, bool]]:
    return [(a, b, like, (a, b) in near) for like, a, b in outlines.pairs({d["place_id"]: d["outline"] for d in designs})]


def table(designs: list[dict], where: dict[str, dict]) -> str:
    """Every place's shape, crown and foot, with the place its outline is most like and how alike they are."""
    best: dict[str, tuple[float, str]] = {}
    for a, b, like, _ in closest(designs, set()):
        best.setdefault(a, (like, b))
        best.setdefault(b, (like, a))
    out = ["| Place | Family | Shape | Its crown | It stands on | Most like (1.00 is the same) |", "| --- | --- | --- | --- | --- | --- |"]
    for d in sorted(designs, key=lambda d: (d["family"], where[d["place_id"]]["name"])):
        like, b = best[d["place_id"]]
        out.append(f"| {where[d['place_id']]['name']} | {d['family']} | {d['shape']} | {d['crown']} | {d['stance']} | {where[b]['name']}, {like:.2f} |")
    return ("# Every place's outline, and the place it is most like\n\nWritten by `python3 -m tools.newworld.place_designs table "
            "--out docs/design/province-silhouettes-table.md` from the\ndesigns; never edited by hand. The measure and the pass "
            "marks are in [province-silhouettes](province-silhouettes.md).\n\n") + "\n".join(out) + "\n"


def sheets(designs: list[dict], where: dict[str, dict], out: Path) -> list[Path]:
    fam = defaultdict(list)
    for d in designs:
        fam[d["family"]].append(d)
    return [outlines.sheet([(where[d["place_id"]]["name"], d["outline"]) for d in ds], k[0].upper() + k[1:],
                           out / (re.sub(r"\W+", "-", k.lower()) + ".jpg")) for k, ds in sorted(fam.items())]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices=("check", "closest", "table", "sheets", "kits", "built", "register"))
    ap.add_argument("place", nargs="?")
    ap.add_argument("--mesh", type=Path)
    ap.add_argument("--from", dest="register", type=Path, help="kits: the register to copy, when not the kit repository's main")
    ap.add_argument("--up", choices=("z", "y"), default="z")
    ap.add_argument("--metre", type=float, default=1.0, help="the mesh file's units in a metre")
    ap.add_argument("-n", type=int, default=20)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    designs, where = rows(), places()
    if a.do == "check":
        errs = check(designs, where) + unregistered()
        print("\n".join(errs) or f"place designs: {len(designs)} places, every outline its own")
        return 1 if errs else 0
    if a.do == "closest":
        got = closest(designs, neighbours({d["place_id"]: where[d["place_id"]] for d in designs}))
        for x in got[:a.n]:
            print(f"{x[2]:.2f} {x[0]} {x[1]}")
        print("next to each other")
        for x in [x for x in got if x[3]][:a.n]:
            print(f"{x[2]:.2f} {x[0]} {x[1]}")
        return 0
    if a.do == "built":
        said, errs = built(designs, where, a.place, a.mesh, a.up, a.metre)
        print("\n".join(said + errs))
        return 1 if errs else 0
    if a.do == "register":
        print("\n".join(reading(rows(KITS), a.place)))
        return 0
    if a.do == "kits":
        print(f"{sync_kits(designs, register(a.register))} kit rows changed")
        return 0
    if not a.out:
        ap.error("--out is needed")
    if a.do == "table":
        a.out.write_text(table(designs, where), encoding="utf-8")
        print(a.out)
    else:
        print("\n".join(str(p) for p in sheets(designs, where, a.out)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
