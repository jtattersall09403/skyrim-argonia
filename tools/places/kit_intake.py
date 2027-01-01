"""Take a place built whole by the owner's city kit into our place files (docs/design/kit-built-places.md, skill
place-kit-intake).

The kit (jtattersall09403/codex-city-kit-builder) stages a city at our coordinates in `work/<City>/ProjectDraft`:
its models under `Data/`, one STAT or DOOR base a model (`bases.json`), the placed references by cell row
(`refs/cy*.jsonl`, or one `refs.jsonl` from a light kit), door slots (`interactions.json`) and reserved spots (`reservations.json`). This tool moves them
into our pipeline:

    python -m tools.places.kit_intake statics <ProjectDraft> --namespace gideon   # bases -> newworld/sources/own/kit_statics/gideon.json
    python -m tools.places.kit_intake data <ProjectDraft> --namespace gideon      # Data -> ~/.argonia/derived/argonia-<ns>/
    python -m tools.places.kit_intake sections <ProjectDraft>                     # the sections and their counts
    python -m tools.places.kit_intake refs <ProjectDraft> <place_id> --sections Watch   # refs -> spaces/exterior/refs.jsonl

A kit base is a static of ours keyed `ArgoniaOwn.esp:<6 hex>` in the kit block (KIT_BASE onward), stable for life:
a key once given to a model is never given to another, so a rerun after a kit rebuild keeps every id. The build writes
each as a `modelstatic` record under the place's own form ids (own_bases.plan_own).

An export taken in again is read against the last one taken: only what the kit changed since is applied, and what we changed since
stands, each clash listed (kit_last.py). What is built of the place is then edited: `built edit <place> --changed --why "<why>"`."""
from __future__ import annotations

import argparse
import itertools
import fcntl
import json
import math
import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

from tools.places import kit_last, kit_table
from tools.places.assets.resolve import remade, swap, to_write

ROOT = Path(__file__).resolve().parents[2]
KIT_FILE = kit_table.FOLDER
KIT_BASE = 0x0E0000          # the kit block of ArgoniaOwn.esp's pseudo keys (pack statics 00C000, banners 00D000)
KIT_END = 0x0EFFFF
# a kit made beside the towns', and each light-kit city, has its own, so two lanes never give one key
OWN_BLOCK = {"townware": (0x0F0000, 0x0F0FFF), "tsonac": (0x0F1000, 0x0F1FFF), "thorn": (0x0F2000, 0x0F2FFF),
             "highwater": (0x0F3200, 0x0F33FF), "teelfen": (0x0F3400, 0x0F35FF), "bodies": (0x0F3600, 0x0F363F),
             "thornmoth": (0x0F6000, 0x0F6FFF), "dressing": (0x0F7000, 0x0F73FF), "rocks": (0x0F8000, 0x0F83FF),
             "marshgate": (0x0F3640, 0x0F36FF), "coldbrine": (0x0F3700, 0x0F39FF)}
# a small place that shares a city's namespace: the block of its own pieces, by the prefix of their names. Its lane and
# the city's give keys at the same time, and one block for both gives one key to two pieces
PIECE_BLOCK = {"ARGYsa": (0x0F3000, 0x0F31FF)}
PLUGIN = "ArgoniaOwn.esp"
UNITS = 70.0
DERIVED = Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia" / "derived"))


def load(path: Path = KIT_FILE) -> dict:
    return kit_table.read(path)


# what Skyrim shuts with a door or a lid opens there: of its wardrobes, cupboards, dressers and strongboxes 24 are containers
# (Skyrim.esm, read 25 December 2026); a reed cupboard is open shelves. The held record a made one copies, and what the crosshair says over it.
SHUTS = ((r"Wardrobe$|LinenPress$|WatchPress$|ClothesPress$", "Skyrim.esm:024CA7", "Wardrobe"), (r"(?<!Reed)Cupboard$|Cabinet$", "Skyrim.esm:024CA4", "Cupboard"),
         (r"Coffer$|Strongbox$|(?<!Bench)Locker$|Chest$", "Skyrim.esm:09AF19", "Chest"))


def opens(row: dict) -> dict:
    """{sig, copy, name} of the container a kit's own static with a door or a lid is, by its model's own word; {} for anything else."""
    if row["sig"] != "STAT":
        return {}
    return next((dict(sig="CONT", copy=c, name=n) for word, c, n in SHUTS if re.search(word, row["kit"])), {})


def statics(draft: Path, namespace: str, path: Path = KIT_FILE, bases_file: Path | None = None) -> dict:
    """Every kit base as a row of the kit table (kit_table): keys kept from the file, a new model given the next free key."""
    bases = json.loads((bases_file or draft / "bases.json").read_text())
    pieces = draft / "pieces.json"
    told_of = json.loads(pieces.read_text()).get("pieces", {}) if pieces.is_file() else {}
    have = load(path)
    by_kit = {(v["namespace"], v["kit"]): k for k, v in have.items()}
    used = [int(k.split(":")[1], 16) for k in have]
    nxt: dict[tuple[int, int], int] = {}
    places, rec = ROOT / "newworld/places", f"statics-{namespace}"
    taken = (kit_last.last(rec, "rows", places) if path == KIT_FILE else None) or {}
    sent = dict(taken)
    for kit_key, b in sorted(bases.items()):
        if not b.get("model"):       # a stand-in (a Hist): the held piece goes there, never a base of ours
            continue
        lo, hi = b["obnd"][:3], b["obnd"][3:]
        row = {"edid": f"ArgoniaKit{namespace.title()}_{kit_key}", "model": b["model"].replace("\\", "/"),
               "bounds": [lo, hi], "sig": b["sig"], "kit": kit_key, "namespace": namespace}
        # a usable thing: the held record it copies, whose every field but its model it keeps
        row.update({f: b[f] for f in ("copy", "name") if b.get(f)})
        row.update(opens(row))
        if kit_key in told_of:        # what it is and which rooms want it, for the piece index
            row["about"] = f"{told_of[kit_key]['word']}: {told_of[kit_key]['rooms']}"
        k = by_kit.get((namespace, kit_key))
        if k is None:
            block = first, last = next((b for pre, b in PIECE_BLOCK.items() if kit_key.startswith(pre)),
                                       OWN_BLOCK.get(namespace, (KIT_BASE, KIT_END)))
            n = nxt.get(block) or max((n for n in used if first <= n <= last), default=first - 1) + 1
            if n > last:
                raise SystemExit("the kit block of ArgoniaOwn.esp is full")
            k = f"{PLUGIN}:{n:06X}"
            nxt[block] = n + 1
        sent[kit_key] = {"id": kit_key, **row}
        if old := have.get(k):          # what the kit changed of the row; its bounds are read from the model we hold (`measured`)
            row, _ = kit_last.fields(taken.get(kit_key) or {f: v for f, v in old.items() if f in row}, row, old)
            row["bounds"] = old["bounds"]
        have[k] = row
    if path == KIT_FILE:
        kit_last.keep(rec, "rows", list(sent.values()), places)
    kit_table.write(have, path)
    if path == KIT_FILE:
        leaner(namespace, have)
    return have


def leaner(namespace: str, table: dict | None = None) -> None:
    """The kit's own things the game draws one by one, cut to what a street shows (economy/alone.py): only what has not been."""
    from tools.kits.economy import alone
    n, was, now = alone.after(namespace, DERIVED, table=table)
    if n:
        print(f"{namespace}: {n} models that stand alone cut, {was:,} faces to {now:,}")


def data(draft: Path, namespace: str, leave: tuple[str, ...] = (), take: tuple[str, ...] = (), whole: bool = False) -> kit_last.Files:
    """The kit's models and textures into our derived folder (decision 0014: made on the machine, never committed): those the kit
    changed since its last export taken, and none we changed since (kit_last.Files; `take`, `whole`: as there). The
    models of the pieces in `leave` stay as ours are, each with its far one and its solids. The caller `settle`s what it returns."""
    dest = DERIVED / f"argonia-{namespace}"
    ours = {f.name: f for f in (dest / "meshes").rglob("solids/*.nif")}
    if bad := [f.name for f in (draft / "Data" / "meshes").rglob("*.nif") if f.parent.name != "solids" and (s := ours.get(f.name))
               and s.stat().st_size == f.stat().st_size and s.read_bytes() == f.read_bytes()]:
        raise SystemExit(f"{len(bad)} models of the export are our collision-only copies, nothing taken in: {', '.join(sorted(bad)[:5])}")
    painted(draft / "Data")
    got = kit_last.Files(namespace, DERIVED, ROOT / "newworld/places")
    got.take(draft / "Data", lambda n: n.endswith(".nif") and re.sub(r"(_[0-9a-f]{9})?(_lod_\d+)?\.nif$", "", n).removeprefix(f"ARG{namespace[:3].title()}") in leave,
             take, whole)
    models = {Path(k).stem for k in got.copied if k.endswith(".nif") and Path(k).parent.name != "solids"}
    if got.copied:
        measured(namespace, models)
        remade(DERIVED)
        leaner(namespace)
    print(got.told())
    return got


def lit(namespace: str) -> None:
    """The glow by night of what was just written: a kit's models come dark."""
    from tools.places.kit_lights import relit
    if n := relit(DERIVED, namespace):
        print(f"{n} models with lanterns or windows given their glow by night; the street blocks are drawn again from them (5a, 3e)")


def unpainted(export: Path, *ours: Path) -> list[str]:
    """Each sheet of our own (textures\\argonia) that a model of the export names and no folder holds: a kit paints its
    sheets by a command of its own, and models taken in without them are drawn purple by the game."""
    want = {m.decode().lower().replace("\\", "/") for f in (export / "meshes").rglob("*.nif")
            for m in re.findall(rb"textures\\argonia\\[\w\\ .-]+?\.dds", f.read_bytes(), re.I)}
    families = {w.split("/")[2] for w in want}
    held = {f"textures/argonia/{fam.name}/{f.relative_to(fam)}".lower() for root in (export, *ours)
            for fam in root.glob("[tT]extures/[aA]rgonia/*") if fam.name.lower() in families for f in fam.rglob("*.dds")}
    return sorted(want - held)


def unpictured(rows: list[dict]) -> list[str]:
    """The fault of the draft check: a placed model of our kits that asks for a sheet of ours which no folder of made
    models holds; the game draws it purple. The folders go to the play machine whole, so what is here is there."""
    from tools.kits.economy import blocks as K
    table, want = load(), {}
    for m in sorted({K.model_file(r, table) for r in rows if not r.get("removed") and (table.get(r.get("base")) or {}).get("namespace")}):
        if m.is_file():
            for x in set(re.findall(rb"textures\\argonia\\[\w\\ .-]+?\.dds", m.read_bytes(), re.I)):
                want.setdefault(x.decode().lower().replace("\\", "/"), []).append(m.stem)
    if not want:
        return []
    folders = sorted(DERIVED.glob("argonia-*"))
    ours = {fam.name.lower() for d in folders for fam in d.glob("[tT]extures/[aA]rgonia/*")}
    held = {str(f.relative_to(d)).lower() for d in folders for f in (d / "textures").rglob("*.dds")}
    gone = {w: v for w, v in want.items() if w.split("/")[2] in ours and w not in held}
    return [f"{len(v)} placed models ({v[0]} the first) ask for {w}, which no folder of made models holds, so the game draws them purple: "
            "paint it by the kit's own command and take the export in again (skill place-kit-intake, Models and bases)" for w, v in sorted(gone.items())]


def painted(export: Path) -> None:
    """Stops an intake (a place's, a room's, a road's) whose models name a sheet that nobody has painted."""
    if gone := unpainted(export, *sorted(DERIVED.glob("argonia-*"))):
        raise SystemExit(f"{len(gone)} sheets that the export's models name are neither in it nor in a folder of ours, nothing taken in: "
                         f"{', '.join(gone[:8])}: paint them by the kit's own command first (its draft/handover.md)")


def checkout(export: Path) -> Path | None:
    """The kit checkout an export was made in; a staged one (kit_stage) lies elsewhere and its Data is a link into it."""
    return next((p for f in (export, export / "Data") for p in f.resolve().parents if (p / "tools" / "register.py").is_file()), None)


def unseen_by_a_stranger(export: Path) -> list[str]:
    """Why a light kit's outside is not taken in: a district, outwork or outlying building of it in no picture, a picture
    nobody without a brief has read, one found broken, or one found basic and neither cured nor answered. The kit's own
    tools/handover.py judges it. Its rooms are taken in before their reading (`provisional`)."""
    root = checkout(export)
    if root is None or not (root / "tools" / "handover.py").is_file():
        return ["its checkout has no tools/handover.py: merge the kit repository's main into its branch"]
    if root not in export.resolve().parents:          # staged by kit_stage: the readings are in the draft it was staged from
        ids = {r["id"] for r in kit_refs(export)}
        drafts = [f.parent for f in root.glob("cities/*/draft/refs.jsonl") if ids & {json.loads(x)["id"] for x in f.read_text().splitlines() if x.strip()}]
        if len(drafts) != 1:
            return [f"staged from {len(drafts)} of its checkout's drafts: its readings cannot be found"]
        export = drafts[0]
    got = subprocess.run([sys.executable, str(root / "tools" / "handover.py"), "check", str(export.resolve())], capture_output=True, text=True)
    from tools.places.kit_provisional import without_the_walk
    stops, walk = without_the_walk((got.stdout or got.stderr).strip().splitlines())
    print("\n".join(walk))
    return [] if got.returncode == 0 else stops or walk or ["the kit's own check failed and said nothing"]


def rooms_unsound(export: Path, draft: Path | None, names: list[str], namespace: str) -> list[str]:
    """What stops rooms from being taken in, read or unread (`kit_provisional.unsound`)."""
    from tools.kits import budgets
    from tools.places.kit_provisional import great, unsound
    slots = None if draft is None else {s for d in json.loads((draft / "interactions.json").read_text()) for s in (d["slot"], d.get("partner")) if s}
    return unsound({n: room_files(export / "rooms" / n) for n in names}, models_folder(export, namespace), slots,
                   lambda files: {Path(r["k"]).stem: r["tris"] for r in budgets.pooled(budgets._file, [str(f) for f in files])},
                   great(draft or export))


def provisional(export: Path, place: str, names: list[str]) -> None:
    """Marks each room just taken in whose picture has not passed its reading, with the kit's commit, and says which."""
    from tools.places.kit_provisional import mark, worst
    root = checkout(export)
    if root is None:
        raise SystemExit(f"{export} is in no checkout of the kit: the rooms' commit cannot be written")
    commit = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    rows = defaultdict(list)
    for f in sorted(root.glob("cities/*/draft/seen.json")):
        for r in json.loads(f.read_text(encoding="utf-8")):
            rows[re.sub(r"\W", "_", r.get("room") or "")].append(r)
    said = Counter(mark(place, n, commit, worst(rows.get(re.sub(r"\W", "_", n), []))) for n in names)
    print(f"kit {commit[:8]}: " + ", ".join(f"{v} {k}" for k, v in said.items()) + "; every one not passed is marked provisional")


def outside_mark(export: Path, place: str) -> None:
    """Marks a place's outside with each picture it still owes, or takes the mark away when its hand-over passes."""
    from tools.places.kit_provisional import OUTSIDE, mark
    bad, root = unseen_by_a_stranger(export), checkout(export)
    commit = "" if root is None else subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    worst = next((w for w in ("broken", "basic") if any(f": {w}" in b for b in bad)), "unread")
    says = f"{len(bad)} owed: " + "; ".join(re.sub(r"^\S+/", "", ": ".join(b.split(": ")[:2])) for b in bad)
    mark(place, OUTSIDE, commit, {"read": worst, "says": says} if bad else {"read": "good"})
    if bad:
        print(f"{place}: its outside is provisional, not at 90: {says}")


def clear(folder: Path, namespace: str) -> int:
    """A kit export's models and pictures deleted once ours hold every one of them (an export is 1 to 3 GB, made again in
    minutes): its records (placements, rooms, ground) stay. Returns the bytes freed; a file we lack stops it."""
    dest, files = DERIVED / f"argonia-{namespace}", [f for f in (folder / "Data").rglob("*") if f.is_file()]
    lacks = [f for f in files if not (dest / f.relative_to(folder / "Data")).is_file()]
    if lacks:
        raise SystemExit(f"{len(lacks)} files of {folder / 'Data'} are not taken in ({lacks[0].name} the first): nothing is deleted")
    size = sum(f.stat().st_size for f in files)
    shutil.rmtree(folder / "Data", ignore_errors=True)
    return size


PIECE = 6000               # triangles: the most any of Skyrim's own building pieces should be matched by, but a landmark's


def dear(rows: list[dict]) -> list[str]:
    """What a kit's models, measured by tools.kits.budgets, say of the setting they were exported with: Gideon's pieces
    stood at 286 of 623 over the most, its bay 24,738 triangles for 3,332, for one word left out of the command."""
    over = sorted((r for r in rows if r["tris"] > PIECE), key=lambda r: -r["tris"])
    if not over:
        return []
    return [f"{len(over)} of {len(rows)} models have over {PIECE:,} triangles, {over[0]['tris']:,} the most: the first kit's "
            "pieces are exported with KIT_PROFILE=game; ask its agents for each left over the most",
            *(f"  {Path(r['k']).stem} {r['tris']:,}" for r in over[:12])]


def cost(folder: Path) -> list[str]:
    """`dear` of every near model under a hand-over's Data."""
    from tools.kits import budgets
    files = [str(f) for f in (folder / "Data" / "meshes").rglob("*.nif") if "_lod_" not in f.name.lower()]
    return dear(budgets.pooled(budgets._file, sorted(files)))


def kit_refs(draft: Path) -> list[dict]:
    out = []
    for f in sorted((draft / "refs").glob("cy*.jsonl")):
        out += [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
    one = draft / "refs.jsonl"       # a light kit's one file: the base by its kit key, one turn about the upright
    for line in one.read_text().splitlines() if one.exists() else ():
        r = json.loads(line)
        out.append({"base": f"{PLUGIN}:{r['key']}", "rx": 0, "ry": 0, "rz": r["turn"], **r})
    doors = draft / "interactions.json"
    for d in json.loads(doors.read_text()) if out and one.exists() and doors.exists() else ():
        # an opening with no leaf (a dark gap between two roots) is no piece of the building: only the door list has it
        if d.get("leaf") is False and not any(r["base"].endswith(f":{d['key']}") and math.dist(r["pos"], d["pos"]) < 1 for r in out):
            near = min(out, key=lambda r: math.dist(r["pos"], d["pos"]))
            out.append({"id": d["id"], "base": f"{PLUGIN}:{d['key']}", "section": near["section"], "pos": d["pos"],
                        "rx": 0, "ry": 0, "rz": d["turn"], "scale": 1})
    return out


def models_folder(export: Path, namespace: str) -> Path:
    """The export's folder of models under `meshes/Argonia`, however its maker wrote its capitals (TeelFen)."""
    top = export / "Data" / "meshes" / "Argonia"
    return next((d for d in top.iterdir() if d.name.lower() == namespace), top / namespace.title()) if top.is_dir() else top / namespace.title()


def in_sections(sec: str, prefixes: list[str], exclude: list[str]) -> bool:
    return any(sec.startswith(p) for p in prefixes) and not any(sec.startswith(p) for p in exclude)


def pose_key(r: dict) -> str:
    """A kit ref's pose as the intake wrote it (base, place, turn, scale), as a short hash: stamped on the row at
    intake, so a row still carrying its stamp is provably the kit's own, untouched by us."""
    import hashlib
    q = [r.get("base"), [round(float(v), 1) for v in r.get("pos") or []],
         [round(float(v), 4) for v in r.get("rot") or []], round(float(r.get("scale") or 1.0), 4)]
    return hashlib.sha1(json.dumps(q).encode()).hexdigest()[:12]


def untouched(r: dict) -> bool:
    """Whether an exterior row is the owner's kit ref exactly as the intake placed it (doors and signs the kit
    authored are kept as designed and never judged for fit, seat or gap: owner, 2026-12-19)."""
    k = r.get("kit") or {}
    return bool(k.get("pose")) and not r.get("removed") and k["pose"] == pose_key(r)


HIST_STAND_IN = re.compile(r"Hist(Tree|Trunk|Crown)?s?\d*[A-Za-z]?$")   # a kit's Hist is a stand-in, named so
# the held living Hists (King of the Murkmire), each with its height above its own foot (its bounds' top, origin at the foot)
HELD_HIST = {"King of the Murkmire.esp:035B34": 1612, "King of the Murkmire.esp:035B35": 1031,
             "King of the Murkmire.esp:0D72B7": 1381, "King of the Murkmire.esp:0D72B8": 593,
             "King of the Murkmire.esp:0D72B9": 421}


def held_hist(row: dict, bounds: list) -> dict:
    """The held Hist that stands where a kit's stand-in did (owner, 2026-12-23: every Hist tree is our owned model):
    the one nearest its height, scaled to that height, at its foot and turn. It is ours, not the kit's: no `kit`."""
    tall = bounds[1][2] * float(row.get("scale") or 1.0)
    base = min(HELD_HIST, key=lambda k: abs(math.log(tall / HELD_HIST[k])))
    return {**{k: v for k, v in row.items() if k != "kit"}, "base": base, "kind": "tree",
            "scale": round(tall / HELD_HIST[base], 3),
            "why": f"the held Hist in the place of the kit's stand-in {row['kit']['id']}, {tall / UNITS:.1f} m tall"}


def place_rows(draft: Path, place_id: str, prefixes: list[str], exclude: list[str], namespace: str,
               table: dict | None = None) -> list[dict]:
    """The place's kit refs as exterior rows of ours: an id minted from the kit's identity, the base's kit key, the
    pose as staged (world units, radians), seated free (the kit's heights stand; the ground is patched to them)."""
    from tools.places.draft.io import mint
    table = load() if table is None else table
    keys = {v["kit"]: k for k, v in table.items() if v["namespace"] == namespace}
    listed = draft / "bases.json"
    stand_ins = {k: b["obnd"] for k, b in json.loads(listed.read_text()).items() if not b.get("model")} if listed.exists() else {}
    rows = []
    for r in kit_refs(draft):
        if not in_sections(r["section"], prefixes, exclude):
            continue
        kit = r["base"].split(":", 1)[1]
        if kit in stand_ins:
            if not HIST_STAND_IN.search(kit):
                raise SystemExit(f"{kit}: has no model and is not a Hist's stand-in; the kit exports it or takes it out")
            o = stand_ins[kit]
            rows.append(held_hist({"id": mint(place_id, "kit", r["id"]), "edid": None,
                                   "pos": [round(v, 3) for v in r["pos"]], "rot": [r["rx"], r["ry"], r["rz"]],
                                   "scale": r["scale"], "layer": "place", "flags": [], "seat": {"mode": "free"},
                                   "kit": {"id": r["id"], "section": r["section"]}}, [o[:3], o[3:]]))
            continue
        base = keys.get(kit)
        if base is None:
            raise SystemExit(f"{kit}: not in the kit table (run statics first)")
        rows.append({"id": mint(place_id, "kit", r["id"]), "edid": None, "base": base,
                     "kind": "door" if table[base]["sig"] == "DOOR" else "static",
                     "pos": [round(v, 3) for v in r["pos"]], "rot": [r["rx"], r["ry"], r["rz"]], "scale": r["scale"],
                     "layer": "place", "flags": [], "seat": {"mode": "free"},
                     "kit": {"id": r["id"], "section": r["section"]}})
        if HIST_STAND_IN.search(kit):
            rows[-1] = held_hist(rows[-1], table[base]["bounds"])
            continue
        rows[-1]["kit"]["pose"] = pose_key(rows[-1])
    return sorted(rows, key=lambda q: q["id"])


DISC = {"scale": 1.6}      # our woven disc signs lie flat in their model, their face up: how one hangs on a wall


def signs(draft: Path, place_id: str) -> list[dict]:
    """The signs of ours a kit left a place for: a reservation whose role is `sign` and whose `note` is the piece's editor
    id, its `pos` the middle of the sign, its `yaw` the way it looks (none: a post, stood at `pos` by its middle)."""
    import numpy as np

    from tools.places.build import angles, rotation
    from tools.places.draft.io import mint
    from tools.places.shape import model
    f = ROOT / "out" / "places" / "catalogue" / "bases.jsonl"
    want = [x for x in json.loads((draft / "reservations.json").read_text()) if x.get("role") == "sign" and x.get("note")]
    held = {b["edid"]: b for b in map(json.loads, f.read_text().splitlines()) if b.get("edid") in {x["note"] for x in want}} if want else {}
    if lost := {x["note"] for x in want} - set(held):
        raise SystemExit(f"the kit left a place for signs we do not hold: {sorted(lost)}")
    out = []
    for x in want:
        b, look = held[x["note"]], float(x["yaw"] or 0)
        P = model(b["model"]).P
        size, M = 1.0, rotation(0, 0, look)
        if x["note"].startswith("ArgoniaSignDisc"):
            size = DISC["scale"]
            face = np.array([math.sin(look), math.cos(look), 0.0])            # the face, up in the model, looks out from the wall
            up = np.array([0, 0, 1.0])
            east = np.cross(up, face)
            roll = rotation(1.5708, 1.05592, 3.14159).T @ up                  # the model's own up, as Helstrom's lodge has it
            side = np.cross([0, 0, 1.0], roll)
            M = np.column_stack([east, up, face]) @ np.column_stack([-side, roll, [0, 0, 1.0]]).T
            if np.linalg.det(M) < 0:
                M = np.column_stack([-east, up, face]) @ np.column_stack([-side, roll, [0, 0, 1.0]]).T
        elif x["yaw"] is not None:
            size = 0.8                                                        # a hung cloth: clear of the floor under it
        mid = M @ ((P.min(0) + P.max(0)) / 2) * size
        rot = angles(M)
        if np.abs(rotation(*rot) - M).max() > 1e-4:
            rot = angles(M.T)
        row = {"id": mint(place_id, "kit-sign", x["id"]), "edid": None, "base": b["key"], "kind": "clutter" if x["yaw"] is not None else "static",
               "pos": [round(float(v), 2) for v in np.array(x["pos"]) - mid], "rot": [round(float(v), 5) for v in rot],
               "scale": size, "layer": "place", "flags": [], "seat": {"mode": "free"},
               "why": f"the sign the kit left a place for at {x.get('building') or 'the street'}"}
        row["kit"] = {"id": x["id"], "sign": x["note"], "pose": pose_key(row)}
        out.append(row)
        if x["note"].startswith("ArgoniaSignDisc") and not x.get("back"):    # hung from an arm, read from both ways up the street
            face = [math.sin(look), math.cos(look)]
            thick = float(P[:, 2].max() - P[:, 2].min()) * size
            row["pos"] = [round(row["pos"][i] + face[i] * thick / 2, 2) for i in (0, 1)] + row["pos"][2:]
            row["kit"]["pose"] = pose_key(row)
            want.append({**x, "id": f"{x['id']}/back", "yaw": look + math.pi, "back": True,
                         "pos": [x["pos"][i] - face[i] * thick / 2 for i in (0, 1)] + x["pos"][2:]})
    return out


PLANES = "a wall of the kit's own closed stone, hiding what stands behind it"


def planes(draft: Path, place_id: str, height, tris=None) -> tuple[list[dict], list[str]]:
    """The kit's occlusion planes (`occlusion.json`: `at` the middle, `wide`, `high`, `along` x or y) as rows of ours, only
    those that hold against the pieces as they stand here (tools/places/occlusion.py). (rows, what is wrong with the rest)."""
    from tools.places import occlusion
    from tools.places.draft.io import mint
    rows = []
    turned = draft / "occluders.json"          # the light kit's second city hands each plane its own yaw (`turn`)
    given = json.loads((turned if turned.exists() else draft / "occlusion.json").read_text())
    for x in given if isinstance(given, list) else given["planes"]:      # a small place writes its list bare, or empty
        yaw = x["turn"] if "turn" in x else math.pi / 2 if x["along"] == "y" else 0
        rows.append({"id": mint(place_id, "kit-plane", json.dumps([x["inside"], x["at"], x.get("along", x.get("turn"))])), "edid": None, "base": occlusion.PLANE,
                     "kind": "marker", "pos": x["at"], "rot": [0, 0, round(yaw, 5)], "scale": 1.0,
                     "primitive": occlusion.shape(x["wide"] / 2, x["high"] / 2), "layer": "place", "flags": [], "seat": {"mode": "free"},
                     "why": f"{PLANES}: {x['inside']}"})
    if not rows:
        return [], []
    if tris is None:
        import numpy as np

        from tools.places import footing
        from tools.places.interiors import _solid_tris
        there = [json.loads(ln) for ln in (ROOT / "newworld/places" / place_id / "spaces/exterior/refs.jsonl").read_text().splitlines()]
        built = {r["id"]: {k: r.get(k) for k in ("pos", "rot", "scale")} for r in there if r.get("kit") and r.get("kind") != "door"}
        got = [t for p in footing.scene_pieces(place_id, built)[0] if p["id"] in built and p.get("model") and p.get("m") is not None
               and (t := _solid_tris(p)) is not None]
        tris = np.concatenate(got) if got else np.zeros((0, 3, 3))
    bad = occlusion.faults(rows, tris, height)
    lost = {b.split(":")[0] for b in bad}
    left = [r for r in rows if r["id"] not in lost]
    while over := occlusion.crowded(left):          # the kit lists its planes biggest first: the smallest there goes
        bad.append(f"{over[-1]['id']}: {len(over)} occlusion planes in 25 cells, the smallest left out")
        left.remove(over[-1])
    return left, bad


def told(v, became: dict[str, list[str]]):
    """A record that points at a joined model, pointing at the pieces it came apart into."""
    if isinstance(v, dict):
        return {k: told(x, became) for k, x in v.items()}
    if isinstance(v, list):
        return [y for x in v for y in (became[x] if isinstance(x, str) and x in became else [told(x, became)])]
    return became[v][0] if isinstance(v, str) and v in became else v


def measured(namespace: str, models: set[str], path: Path = KIT_FILE) -> int:
    """The row of each model just taken in given the bounds of the model we hold now: a change to a model that stands where it stood
    names no row, and its old bounds went on being read."""
    from tools.navmesh.nif_bounds import bounds
    table, n = load(path), 0
    for v in table.values():
        if not isinstance(v, dict) or v.get("namespace") != namespace or v.get("kit") not in models:
            continue
        f = DERIVED / f"argonia-{namespace}" / "meshes" / v["model"].replace("\\", "/")
        if f.is_file():
            b = bounds(f.read_bytes())
            b = [[*map(math.floor, b["lo"])], [*map(math.ceil, b["hi"])]]
            n += b != v["bounds"]
            v["bounds"] = b
    if n:
        kit_table.write(table, path)
    return n


def changed(work: Path, places: dict[str, tuple[str, ...]], namespace: str, origin: tuple[float, float],
            leave: tuple[str, ...] = (), shift: dict[str, tuple] | None = None, take: tuple[str, ...] = ()) -> dict:
    """A change to a taken-in city's own code (the kit's tools/changed.py) brought in alone: its models over ours, its
    new pieces as rows, the rows it took away gone, every other row as it is. `places` gives each place its kit
    sections' beginnings, the place with none taking the rest; `origin` is the city's own 0, 0 in our world; `leave`
    names pieces not taken yet; `shift` is how far, in metres, the first transfer set each place off its spot in the city's
    plan (`applied_m` of its registration.json). A joined model whose member changed goes and its members (`of` it) stand apart; where
    we have already moved or taken out the joined model, ours stands and it is told in `ours`."""
    from tools.places.draft.io import mint
    from tools.places.hands import write_rows
    rec = json.loads((work / "changed.json").read_text())
    rec["new"] = [p for p in rec["new"] if not p["mesh"].removeprefix(f"ARG{namespace[:3].title()}").startswith(leave or ("\0",))]
    files_in = data(work, namespace, leave, take, whole=True)
    table = room_statics(work, namespace, placed=rec["new"]) if rec["new"] else load()
    keys = {v["kit"]: k for k, v in table.items() if v["namespace"] == namespace}
    rest = next((p for p, s in places.items() if not s), None)
    home = lambda sec: next((p for p, s in places.items() if s and sec.startswith(s)), rest)   # noqa: E731

    def at(p, sec):
        return [round(v + o + m * UNITS, 3) for v, o, m in zip(p, (*origin, 0), (shift or {}).get(home(sec), (0, 0, 0)))]
    files = {p: ROOT / "newworld" / "places" / p / "spaces" / "exterior" / "refs.jsonl" for p in places}
    rows = {p: [json.loads(line) for line in f.read_text().splitlines() if line.strip()] for p, f in files.items()}
    there = {(r.get("kit") or {}).get("id"): r for rs in rows.values() for r in rs}
    named = set()
    for p in rec["new"]:         # a ring of one model turned about one spot is as many pieces, each with its own id
        k = f"{namespace}/changed/{p['mesh']}/" + "/".join(str(round(v)) for v in p["position"])
        ids = (k, f"{k}/{math.degrees(p['yaw']) % 360:.0f}", *(f"{k}/{n}#" for n in range(len(rec["new"]))))
        if k in there and math.cos(there[k]["rot"][2] - p["yaw"]) < .9999:      # an earlier change gave the plain id to another of the ring
            ids = ids[1:]
        p["id"] = next(i for i in ids if i not in named)
        named.add(p["id"])
        p["here"] = k
    spot = lambda v: tuple(round(x, 1) for x in v)   # noqa: E731
    done = {spot(p["of"]) for p in rec["new"] if p.get("of") and (p["id"] in there or p["here"] in there)}     # taken apart by an earlier change
    gone, ours = set(), []
    for key, x, y, z, *_, sec in rec["gone"]:
        q = at([x * UNITS, y * UNITS, z * UNITS], sec)
        hit = {r["id"] for rs in rows.values() for r in rs
               if table.get(r["base"], {}).get("kit", "").startswith(f"ARG{namespace[:3].title()}{key}")
               and max(abs(a - b) for a, b in zip(r["pos"], q)) < 2}
        gone |= hit
        if not hit and not (key == "Fixed" and spot((x, y, z)) in done):
            ours.append((key, x, y, z))
    if rec.get("whole"):         # what an earlier change of ours brought in and this one no longer has
        still = {p["id"] for p in rec["new"]}
        gone |= {r["id"] for rs in rows.values() for r in rs
                 if (k := (r.get("kit") or {}).get("id", "")).startswith(f"{namespace}/changed/") and k not in still}
    apart = {tuple(at([v * UNITS for v in g[1:4]], g[-1])): [] for g in rec["gone"] if g[0] == "Fixed"}
    joined = {spot(g[1:4]) for g in ours if g[0] == "Fixed"}
    new = {p: [] for p in places}
    for p in rec["new"]:
        if p.get("of") and spot(p["of"]) in joined:
            continue
        place = home(p["section"])
        if place is None:
            raise SystemExit(f"{p['mesh']}: its section {p['section']} belongs to none of {', '.join(places)}")
        kit = p["id"]
        row = {"id": mint(place, "kit", kit), "edid": None, "base": keys[p["mesh"]],
               "kind": "door" if p["type"] == "DOOR" else "static", "pos": at(p["position"], p["section"]), "rot": [0, 0, p["yaw"]],
               "scale": p["scale"], "layer": "place", "flags": [], "seat": {"mode": "free"},
               "kit": {"id": kit, "section": p["section"]}}
        row["kit"]["pose"] = pose_key(row)
        old = there.get(kit)
        if old and old["id"] == row["id"] and old["kit"].get("pose") == row["kit"]["pose"]:
            row = old            # taken in before and set the same: ours, with what we have since done to it
        elif old and old["kit"].get("pose") and not untouched(old) and old["id"] not in take:      # the kit set it anew and so did we: ours stands, and is told
            ours.append((p["mesh"], *p["position"]))
            row = {**old, "kit": row["kit"]}
        new[place].append(row)
        if p.get("of"):
            apart.setdefault(tuple(at([v * UNITS for v in p["of"]], p["section"])), []).append(row["id"])
    became = {r["id"]: ids for q, ids in apart.items() if ids for rs in rows.values() for r in rs
              if r["id"] in gone and max(abs(a - b) for a, b in zip(r["pos"], q)) < 2}
    for p, f in files.items():
        ids = {r["id"] for r in new[p]}
        if ids or any(r["id"] in gone for r in rows[p]):
            stay = [r for r in rows[p] if r["id"] not in gone | ids]
            for r in stay:       # a footing course says whose foot it stands under
                for old in (i for i in became if i in (r.get("why") or "")):
                    r["why"] = r["why"].replace(old, became[old][0])
            write_rows(f, stay + new[p])
        kept = ROOT / "newworld" / "places" / p / "promises.jsonl"
        if kept.exists() and became:
            kept.write_text("".join((json.dumps(told(json.loads(line), became), ensure_ascii=False)
                                     if any(i in line for i in became) else line) + "\n" for line in kept.read_text().splitlines()))
    return {"models": len(rec["made"]), "new": {p: len(v) for p, v in new.items()}, "gone": len(gone), "ours": ours, "files": files_in}


def room_statics(room: Path, namespace: str, path: Path = KIT_FILE, placed: list[dict] | None = None) -> dict:
    """A kit room's models as kit statics (bounds read from each NIF), keys kept as `statics` keeps them."""
    from tools.navmesh.nif_bounds import bounds
    mesh_dir = models_folder(room, namespace)
    bases = {}
    for p in placed or json.loads((room / "survey" / "placements.json").read_text()):
        b = bounds((mesh_dir / f"{p['mesh']}.nif").read_bytes())
        bases[p["mesh"]] = {"sig": p["type"], "model": f"Argonia\\{mesh_dir.name}\\{p['mesh']}.nif",
                            "obnd": [*map(math.floor, b["lo"]), *map(math.ceil, b["hi"])]}
    tmp = room / "Review" / "bases.json"
    tmp.parent.mkdir(exist_ok=True)
    tmp.write_text(json.dumps(bases))
    return statics(room, namespace, path, bases_file=tmp)


def room_rows(room: Path, place_id: str, space: str, outside_door: str, namespace: str,
              table: dict | None = None) -> tuple[list[dict], dict]:
    """A kit room as an interior of ours: its pieces as rows in the room's own cell (game units, the room's frame),
    its door the room's hatch or leaf paired with the exterior door `outside_door` (our id) both ways, each arrival
    where the kit set it. Returns (the room's rows, the exterior door's `door` field)."""
    from tools.places.draft.io import mint
    table = load() if table is None else table
    keys = {v["kit"]: k for k, v in table.items() if v["namespace"] == namespace}
    rec = json.loads((room / "room.json").read_text())
    rows, door_id = [], None
    for i, p in enumerate(json.loads((room / "survey" / "placements.json").read_text())):
        rid = mint(place_id, "kit-room", space, str(i), p["mesh"])
        row = {"id": rid, "edid": None, "base": keys[p["mesh"]], "kind": "door" if p["type"] == "DOOR" else "static",
               "pos": [round(float(v), 3) for v in p["position"]], "rot": [0, 0, float(p["yaw"])], "scale": p["scale"],
               "layer": "place", "flags": [], "seat": {"mode": "free"}, "kit": {"room": rec["shell"], "slot": p.get("slot")}}
        if p["type"] == "DOOR" and door_id is None:
            door_id = rid
            x, y, z, a = rec["arrival"]
            row["door"] = {"to_space": "exterior", "to_ref": outside_door}
            inside = {"to_pos": [round(x * UNITS, 2), round(y * UNITS, 2), round(z * UNITS, 2)], "to_rot": [0, 0, float(a)]}
        rows.append(row)
    if door_id is None:
        raise SystemExit(f"{rec['shell']}: the room has no door")
    return rows, {"to_space": space, "to_ref": door_id, **inside}


def solid_boxes(tris, parts=()) -> list[list[float]]:
    """Each solid of a model's collision (its triangles, game units) as the box the kit's room reader takes: middle
    and size in metres, then its three axes as the columns of a matrix written by rows. `parts` is how many
    triangles each shape has (`Collision.parts`): a doorway's posts and lintel meet at their corners and are three. What
    one shape holds is told apart by the corners it shares. A box, tilted or not, comes back exactly; any other solid stands in the
    smallest upright box that holds it: turned along one side of its outline from above, never along its diagonal."""
    import numpy as np
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import ConvexHull, QhullError
    if not len(tris):
        return []
    if len(parts) > 1:
        return [b for t in np.split(tris, np.cumsum(parts)[:-1]) for b in solid_boxes(t)]
    pts, ix = np.unique(np.round(tris.reshape(-1, 3), 2), axis=0, return_inverse=True)
    ix = ix.reshape(-1, 3)
    a, b = np.r_[ix[:, 0], ix[:, 1]], np.r_[ix[:, 1], ix[:, 2]]
    _, part = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (len(pts), len(pts))), directed=False)
    out = []
    for k in np.unique(part):
        q = pts[part == k] / UNITS
        axes, off = None, .02
        if len(q) == 8:   # a box: three square edges from its first corner reach a neighbour each
            d = q[1:] - q[0]
            n = np.linalg.norm(d, axis=1)
            for i, j, m in itertools.combinations(range(7), 3):
                e = np.array([d[i] / n[i], d[j] / n[j], d[m] / n[m]])
                skew = abs(e @ e.T - np.eye(3)).max()       # a long slab's thin face has a diagonal that is nearly square as well: the squarest three are its edges
                if skew < off:
                    w = (q - q[0]) @ e.T
                    if all(np.minimum(abs(w[:, c]), abs(w[:, c] - w[:, c].max())).max() < .01 for c in range(3)):
                        axes, off = e, skew
        if axes is None:
            axes = np.eye(3)
            try:
                rim = q[ConvexHull(q[:, :2]).vertices, :2]
            except (QhullError, ValueError):      # a line from above
                rim = q[[0, np.argmax(np.linalg.norm(q[:, :2] - q[0, :2], axis=1))], :2]
            side = np.roll(rim, -1, 0) - rim
            side = side[np.linalg.norm(side, axis=1) > .005]
            side /= np.linalg.norm(side, axis=1)[:, None]
            size = [np.ptp(rim @ e) * np.ptp(rim @ [-e[1], e[0]]) + 1e-3 * np.ptp(rim @ [-e[1], e[0]]) for e in side]
            u = np.r_[side[np.argmin(size)], 0] if len(side) else axes[0]
            axes = np.array([u, [-u[1], u[0], 0], [0, 0, 1]])
        if np.linalg.det(axes) < 0:
            axes = axes * [[1], [1], [-1]]
        w = q @ axes.T
        out.append([round(float(v), 5) for v in (*(((w.min(0) + w.max(0)) / 2) @ axes), *np.ptp(w, axis=0), *axes.T.ravel())])
    return out


def packed(models: dict[str, Path], city: dict | None = None, old: bytes = b"") -> tuple[dict, bytes]:
    """(each piece's drawn runs by material and its solids, their packed corners), from the models the game has. A piece of `city` with no model
    here is carried over from its own packed corners, `old`."""
    import numpy as np

    from tools.navmesh.nif import collision
    from tools.places.assets import nifglb
    pieces, blob, at = {}, [], 0
    for m in [*models, *(k for k in (city or {}).get("pieces", {}) if k not in models)]:
        runs = []
        if m in models:
            raw = models[m].read_bytes()
            for sh in nifglb.dump(raw)["shapes"]:
                t = np.asarray(sh["m"], "f8").reshape(3, 4)
                i = sh["I"].ravel()
                v = np.column_stack([(sh["P"] @ t[:, :3].T + t[:, 3])[i] / UNITS, (sh["N"] @ t[:, :3].T)[i], sh["UV"][i]])
                runs.append((Path(sh["tex"][0].replace("\\", "/")).stem, v.astype("<f4").tobytes()))
            had = {"1": [], "hulls": solid_boxes((c := collision(raw, whole=True)).tris, c.parts), "sockets": []}
        else:
            had = city["pieces"][m]
            runs = [(w, old[i:i + k * 32]) for w, i, k in had["0"]]
        pieces[m] = {**had, "0": []}
        for w, b in runs:
            pieces[m]["0"].append([w, at, len(b) // 32])
            blob.append(b)
            at += len(b)
    return pieces, b"".join(blob)


def room_atlas(rec: dict, placements: list[dict], mesh_dir: Path, dest: Path) -> list[str]:
    """A light-kit city's room in the form the kit's own room reader takes (`roomcheck.geometry`): `room.json`, and in
    `atlas/` the packed corners (`city0.bin`: place, normal, texture place; metres) with `city.json`, which gives each
    piece's runs of corners by material, its solids as boxes, and where every piece stands (metres, turning
    counter-clockwise). It is made from the exported models themselves. Returns the models the export lacks (the street
    doors' leaves, which are the exterior's)."""
    want = sorted({p["mesh"] for p in placements})
    lacks = [m for m in want if not (mesh_dir / f"{m}.nif").exists()]
    pieces, blob = packed({m: mesh_dir / f"{m}.nif" for m in want if m not in lacks})
    layout = [[p["mesh"], *(float(v) / UNITS for v in p["position"]), -float(p["yaw"]), rec["shell"], *[float(p["scale"])] * 3]
              for p in placements if p["mesh"] in pieces]
    (dest / "atlas").mkdir(parents=True, exist_ok=True)
    (dest / "atlas" / "city0.bin").write_bytes(blob)
    (dest / "atlas" / "city.json").write_text(json.dumps({"pieces": pieces, "layout": layout, "surfaces": {}}))
    (dest / "room.json").write_text(json.dumps(rec, indent=1))
    index = dest.parent / "index.json"
    rows = json.loads(index.read_text()) if index.exists() else {}
    index.write_text(json.dumps({**rows, rec.get("slot") or rec["shell"]: rec}, indent=1))
    return lacks


def atlases_again(namespace: str, kit: Path | None = None) -> list[str]:
    """Every room whose models were made again since its atlas was, its atlas made again from the models as the game has them, every piece
    standing where it stood: the placing run reads a room's drawn and solid faces there, and what it stands against a bench the game no longer
    has stands through the one it has. A room the kit's own bake wrote calls its pieces without the models' prefix. Returns the rooms made again."""
    made, mesh_dir = [], DERIVED / f"argonia-{namespace}" / "meshes" / "Argonia" / namespace.title()
    bare = {re.sub(r"^ARG[A-Z][a-z]{2}", "", f.stem): f for f in mesh_dir.glob("*.nif") if "_lod_" not in f.name}
    for f in sorted(((kit or KIT_REPO) / "work" / namespace.title() / "atlas" / "rooms").glob("*/atlas/city.json")):
        city = json.loads(f.read_text())
        models = {m: q for m in city["pieces"] if (q := mesh_dir / f"{m}.nif").is_file() or (q := bare.get(m))}
        if not models or not city.get("surfaces") and len(models) < len(city["pieces"]):
            continue
        if max(m.stat().st_ctime for m in models.values()) <= (corners := f.with_name("city0.bin")).stat().st_mtime:      # a copy keeps its date, not its change
            continue
        pieces, blob = packed(models, city, corners.read_bytes())
        for q, text in ((f, json.dumps({**city, "pieces": pieces}).encode()), (corners, blob)):      # the corners last: their date says the room is done
            tmp = q.with_suffix(".tmp")
            tmp.write_bytes(text)
            tmp.replace(q)
        made.append(f.parents[1].name)
    return made


def space_taken(place_id: str, space: str, new: list[dict], head: dict | None, take=()) -> None:
    """A space's rows from the kit written over those that stand by kit_last's rule, and a room's header (`head`) with them."""
    from tools.places.hands import write_rows
    places = ROOT / "newworld/places"
    d = places / place_id / "spaces" / space
    d.mkdir(parents=True, exist_ok=True)
    f, h = d / "refs.jsonl", d / "space.json"
    there = [json.loads(line) for line in f.read_text().splitlines() if line.strip()] if f.exists() else []
    if by_change := [r["id"] for r in there if "/changed/" in str((r.get("kit") or {}).get("id"))]:
        raise SystemExit(f"{place_id} {space}: {len(by_change)} of its pieces came by `kit_intake changed`, which knows them by another id than a whole "
                         "export does, so the whole one would take each out and put it in again: bring the kit's change in by `kit_intake changed`")
    if head is not None:
        was = json.loads(h.read_text()) if h.exists() else {}
        old = (kit_last.last(place_id, f"{space}/space.json", places) or {}).get("space")
        now, clash = kit_last.fields(old or {**head, **was}, {"id": "space", **head}, was, bool(take) and space in take) if was else (head, [])
        kit_last.keep(place_id, f"{space}/space.json", [{"id": "space", **head}], places)
        now.pop("id", None)
        if now != was:
            h.write_text(json.dumps(now, indent=1) + "\n")
        for w in clash:
            print(f"  CLASH {space}: {w} of its header: ours stands (`--take {space}` for the kit's)")
    rows, n = kit_last.rows(place_id, space, there, new, take, places)
    if rows != there:
        write_rows(f, rows)
    print(kit_last.told(place_id, space, n))


def rooms_only(export: Path, place_id: str, names: list[str], copy_of: str, namespace: str, take=(), whole: bool = False) -> dict[str, list[str]]:
    """Some rooms of a light-kit city taken in before its exterior is: the models, the kit's room folder, and the
    room's place files without its street door. For the lane that furnishes them; the city's own intake writes them
    again with their doors. Returns each room's lacking models."""
    from tools.places import kit_fires, kit_lights, kit_plants
    from tools.places.draft.io import mint
    files_in = data(export, namespace, take=tuple(take), whole=whole)
    title = namespace.title()
    meshes = models_folder(export, namespace)
    root = KIT_REPO / "work" / title / "atlas" / "rooms"
    pdir = ROOT / "newworld" / "places" / place_id
    if not (pdir / "place.json").exists():
        (pdir / "place.json").write_text(json.dumps(
            {"place_id": place_id, "source_id": f"kit.{place_id}", "kind": "kit", "similar": [],
             "kit": {"repo": "jtattersall09403/codex-city-kit-builder", "branch": f"build/{namespace}-interior",
                     "namespace": namespace, "sections": [], "why": "rooms only, before the exterior's intake"}}, indent=1) + "\n")
    lacks = {}
    for name in names:
        room = export / "rooms" / name
        rec, placed = (json.loads((room / f).read_text()) for f in ("room.json", "survey/placements.json"))
        lacks[name] = room_atlas(rec, placed, meshes, root / name)
        here = [p for p in placed if p["mesh"] not in lacks[name]]
        table = room_statics(export, namespace, placed=here)
        keys = {v["kit"]: k for k, v in table.items() if v["namespace"] == namespace}
        space_taken(place_id, name, [
            {"id": mint(place_id, "kit-room", name, str(i), p["mesh"]), "edid": None, "base": keys[p["mesh"]],
             "kind": "door" if p["type"] == "DOOR" else "static", "pos": [round(float(v), 3) for v in p["position"]],
             "rot": [0, 0, float(p["yaw"])], "scale": p["scale"], "layer": "place", "flags": [], "seat": {"mode": "free"},
             "kit": {"room": rec["shell"], "slot": p.get("slot")}} for i, p in enumerate(here)]
            + (fires := kit_fires.rows(rec.get("fires") or [], place_id, name)) + kit_lights.rows(rec, place_id, name, fires)
            + kit_plants.rows(rec.get("plants") or [], place_id, name),
            {"copy_of": copy_of, "cut": {"empty": True}, "name": rec["title"], "kit": {"room": rec["shell"]}}, take)
    files_in.settle(f"{place_id}: rooms of the kit's export taken in")
    return lacks


def inward(door: dict) -> float:
    """The clockwise turn that looks from a room's street door into the room. One light kit writes its `arrival` turn
    counter-clockwise and another clockwise; the one that looks from the opening to the arrival point is meant."""
    x, y, _, a = (float(v) for v in door["arrival"])
    dx, dy = x - float(door["position"][0]), y - float(door["position"][1])
    if math.hypot(dx, dy) < .1:
        return -a % (2 * math.pi)
    return max((-a, a), key=lambda t: math.cos(t - math.atan2(dx, dy))) % (2 * math.pi)


def hung(door: dict, leaf: list, two: bool = False) -> list[tuple[list[float], float]]:
    """How a light kit's street door hangs in its room (the pose of each leaf: place in game units, turn clockwise): the
    leaf its building wears outside, seen from within. `door` is the row of room.json's `doors`: its `position` is the
    middle of the opening on the floor, its `arrival` turns to look into the room (`inward`). `leaf` is
    the leaf's bounds; a leaf modelled from its hinge (its x from 0) stands at the jamb and runs across the opening, its
    -y to the street as outside; a leaf modelled about its middle stands in the middle."""
    look = inward(door)
    across = (math.cos(look), -math.sin(look))
    x, y, z = (float(v) * UNITS for v in door["position"][:3])
    wide = float(leaf[1][0]) - float(leaf[0][0])
    if leaf[0][0] < -wide / 4:                                   # about its middle
        return [([round(x, 3), round(y, 3), round(z, 3)], round(look, 5))]
    half = wide if two else wide / 2
    return [([round(x + s * half * across[0], 3), round(y + s * half * across[1], 3), round(z, 3)], round((look + t) % (2 * math.pi), 5))
            for s, t in (((-1, 0.0), (1, math.pi)) if two else ((-1, 0.0),))]


def street_leaves(listed: list[dict], by_kit: dict, ours: list[dict] = (), own: dict | None = None) -> tuple[dict, dict]:
    """({slot: the exterior's leaf or pair of leaves}, {slot inside: the door's record}), of this place alone: a draft of
    a city and its fort lists both's. A small place says the room's own slot as a door's partner, and its leaf is matched
    by model (`own`: {kit piece: base}) and place."""
    out, step = {}, {}
    for d in listed:
        pair = [i for i in (d["id"], d.get("partner")) if i]
        if all(i in by_kit for i in pair):
            out[d["slot"]] = [by_kit[i] for i in pair]
            continue
        leaf = [by_kit[d["id"]]] if d["id"] in by_kit else [
            r for r in ours if d.get("key") and r["base"] == (own or {}).get(d["key"]) and math.dist(r["pos"], d["pos"]) < 1.0]
        if leaf:
            out[d["slot"]] = leaf
            if d.get("partner"):
                out[d["partner"]], step[d["partner"]] = leaf, d
    return out, step


def room_files(folder: Path) -> list:
    """A room's record and what stands in it: `survey/placements.json`, or the `refs` a small place writes in the record."""
    rec, f = json.loads((folder / "room.json").read_text()), folder / "survey" / "placements.json"
    return [rec, in_game(rec, json.loads(f.read_text()) if f.exists() else rec["refs"], folder.name)]


def in_game(rec: dict, placed: list | None = None, name: str = "the room") -> list:
    """A room's pieces in the game's units and turns, by what its record says they are written in."""
    placed = rec["refs"] if placed is None else placed
    if placed and "key" in placed[0]:          # in the outside's own words: the piece's key, metres, one turn
        for d in rec["doors"]:                 # and a door goes by its own id, which its partner outside gives
            d["slot"] = d["id"]
        placed = [{"mesh": p["key"], "type": kind, "slot": p.get("id") if kind == "DOOR" else None, "yaw": p["turn"],
                   "position": [v * UNITS for v in p.get("pos") or p["position"]], "scale": p.get("scale", 1)}
                  for kind, rows in (("STAT", placed), ("DOOR", rec["doors"])) for p in rows]
    elif rec.get("ref_frame"):                 # said outright: metres, turns counter-clockwise (the kits' rule); the game's own turn the other way
        if rec["ref_frame"] != "metres-ccw":
            raise SystemExit(f"{name}: its ref_frame is {rec['ref_frame']!r}; metres-ccw is the one this reads")
        street = {d["slot"] for d in rec["doors"]}
        placed = [{"type": "STAT", "scale": 1, **p, "position": [v * UNITS for v in p["position"]], "yaw": -float(p["yaw"])} for p in placed
                  if not p.get("thing") and (p.get("type") != "DOOR" or p.get("slot") in street or ".gate-" in (p.get("slot") or ""))]
    elif "metres" in rec.get("turns", ""):     # in metres, with the furniture beside the shell and the leaves of its cells:
        street = {d["slot"] for d in rec["doors"]}          # the furnishing is placed from furnish.json, an inner opening stays open, a cell's gate is hung
        placed = [{**p, "position": [v * UNITS for v in p["position"]]} for p in placed
                  if not p.get("thing") and (p["type"] != "DOOR" or p.get("slot") in street or ".gate-" in (p.get("slot") or ""))]
    return placed


GATE_LOCK = {"level": "Adept", "key": None, "flags": "0"}   # a cell or a store's cage stands shut, picked or opened by its keeper


def gates(rec: dict, placed: list, keys: dict, place_id: str, name: str) -> list:
    """The rows of a room's cell gates, each hung where its maker hung it: a gaol whose cells stand open holds nobody."""
    from tools.places.draft.io import mint
    return [{"id": mint(place_id, "kit-room", name, "gate", p["slot"]), "edid": None, "base": keys[p["mesh"]], "kind": "door",
             "pos": [round(float(v), 3) for v in p["position"]], "rot": [0, 0, round(float(p["yaw"]) % (2 * math.pi), 5)], "scale": 1, "layer": "place",
             "flags": [], "seat": {"mode": "free"}, "lock": dict(GATE_LOCK), "kit": {"room": rec["shell"], "slot": p["slot"]}}
            for p in placed if p["type"] == "DOOR" and ".gate-" in (p.get("slot") or "") and p["mesh"] in keys]


def rooms_paired(export: Path, draft: Path, place_id: str, names: list[str], heads: dict, namespace: str, take=()) -> dict[str, dict]:
    """A light-kit city's rooms with every street door paired with the exterior's leaf of the same slot, both ways, each
    leaf of a pair with its own (`draft`: the exterior's folder, whose interactions.json says which leaf is whose).
    `heads`: {room: {copy_of, name}}, `*` for the rest. Each piece's id comes from what it is and where it stands, so an
    export with more pieces keeps every id of the pieces that stayed. The exterior is taken in first (`refs`)."""
    from tools.places import kit_fires, kit_lights, kit_plants
    from tools.places.draft.io import mint
    from tools.places.hands import write_rows
    files_in = data(export, namespace, take=tuple(take))
    title = namespace.title()
    meshes = models_folder(export, namespace)
    pdir = ROOT / "newworld" / "places" / place_id
    ext_f = pdir / "spaces" / "exterior" / "refs.jsonl"
    ext = [json.loads(line) for line in ext_f.read_text().splitlines() if line.strip()]
    by_kit = {(r.get("kit") or {}).get("id"): r for r in ext}
    leaves, step = street_leaves(json.loads((draft / "interactions.json").read_text()), by_kit, ext,
                                 {v["kit"]: k for k, v in load().items() if v["namespace"] == namespace})
    doors_were = {r["id"]: dict(r["door"]) for r in ext if r.get("door")}
    recs = {n: room_files(export / "rooms" / n) for n in names}
    table = room_statics(export, namespace, placed=[p for _, ps in recs.values() for p in ps if (meshes / f"{p['mesh']}.nif").exists()])
    keys = {v["kit"]: k for k, v in table.items() if v["namespace"] == namespace}
    out = {}
    for name, (rec, placed) in recs.items():
        lacks = room_atlas(rec, placed, meshes, KIT_REPO / "work" / title / "atlas" / "rooms" / name)
        rows, seen, n_doors = [], Counter(), 0
        for p in placed:
            if p["type"] == "DOOR":
                continue                                          # hung below, from the record of the opening
            at = [round(float(v), 3) for v in p["position"]]
            what = (p["mesh"], *map(str, (round(v) for v in at)), f"{float(p['yaw']) % (2 * math.pi):.2f}")
            seen[what] += 1
            rows.append({"id": mint(place_id, "kit-room", name, *what, str(seen[what])), "edid": None, "base": keys[p["mesh"]],
                         "kind": "static", "pos": at, "rot": [0, 0, float(p["yaw"])], "scale": p["scale"], "layer": "place",
                         "flags": [], "seat": {"mode": "free"}, "kit": {"room": rec["shell"], "slot": p.get("slot")}})
        rows += gates(rec, placed, keys, place_id, name)
        for d in rec["doors"]:
            if d.get("leaves") and not d.get("partner") and d["slot"] not in leaves:      # a door between two parts of the one room
                own = [p for p in placed if p["type"] == "DOOR" and p.get("slot") == d["slot"]]
                if not own:
                    raise SystemExit(f"{name}: the door {d['slot']} leads nowhere outside and has no leaf of its own")
                for i, p in enumerate(own):
                    rows.append({"id": mint(place_id, "kit-room", name, "door", d["slot"], str(i)), "edid": None, "base": keys[p["mesh"]],
                                 "kind": "door", "pos": [round(float(v), 3) for v in p["position"]], "rot": [0, 0, float(p["yaw"])],
                                 "scale": p["scale"], "layer": "place", "flags": [], "seat": {"mode": "free"},
                                 "kit": {"room": rec["shell"], "slot": d["slot"]}})
                    n_doors += 1
                continue
            outside = leaves[d["slot"]]
            inner = [p for p in placed if p["type"] == "DOOR" and p.get("slot") == d["slot"] and p["mesh"] in keys]
            if len(inner) != len(outside):
                inner = []
            # a leaf made for the inside alone (a lid seen from below, a street leaf whose back the kit left out as unseen)
            within = keys.get(d.get("base")) or (keys[inner[0]["mesh"]] if inner else None)
            poses = hung(d, table[within or outside[0]["base"]]["bounds"], len(outside) == 2)
            stood = inner or [p for p in placed if p["type"] == "DOOR" and d["slot"] in step and p.get("slot") == d["slot"]]
            if stood:                                                 # the leaf's own row says how its maker hung it
                poses = [([round(float(v), 3) for v in p["position"]], round(float(p["yaw"]) % (2 * math.pi), 5)) for p in stood]
            for i, (o, (pos, turn)) in enumerate(zip(outside, poses, strict=True)):
                rid = mint(place_id, "kit-room", name, "door", d["slot"], str(i))
                row = {"id": rid, "edid": None, "base": within or o["base"], "kind": "door", "pos": pos, "rot": [0, 0, turn], "scale": 1,
                       "layer": "place", "flags": [], "seat": {"mode": "free"}, "kit": {"room": rec["shell"], "slot": d["slot"]},
                       "door": {"to_space": "exterior", "to_ref": o["id"]}}
                x, y, z, _ = d["arrival"]
                held = dict(o["door"]) if (o.get("door") or {}).get("by") == "hand" else None
                o["door"] = {**(o.get("door") or {}), "to_space": name, "to_ref": rid,
                             "to_pos": [round(x * UNITS, 2), round(y * UNITS, 2), round(z * UNITS, 2)],
                             "to_rot": [0, 0, round(inward(d), 5)]}
                b = table[o["base"]]["bounds"]
                ways(o, row, b[1][0] if len(outside) == 2 else (b[0][0] + b[1][0]) / 2, back=i == 1)
                if d["slot"] in step:                                 # the step out as the kit set it, looking away from the leaf
                    m, at = step[d["slot"]]["middle"], [round(float(v), 2) for v in step[d["slot"]]["arrival"]]
                    row["door"].update(to_pos=at, to_rot=[0, 0, round(math.atan2(at[0] - m[0], at[1] - m[1]) % (2 * math.pi), 5)])
                    o["door"]["arrival"] = list(at)
                if held:                                              # a way through a hand of ours set stays as it set it
                    o["door"].update({k: held[k] for k in ("arrival", "to_pos", "to_rot") if k in held})
                rows.append(row)
                n_doors += 1
        head = {**heads.get("*", {}), **heads.get(name, {})}
        fires = kit_fires.rows(rec.get("fires") or [], place_id, name)
        there = pdir / "spaces" / name / "space.json"
        was = json.loads(there.read_text()) if there.exists() else {}
        space_taken(place_id, name, rows + fires + kit_lights.rows(rec, place_id, name, fires) + kit_plants.rows(rec.get("plants") or [], place_id, name),
                    {"copy_of": head.get("copy_of") or was["copy_of"], "cut": {"empty": True}, "name": head.get("name") or rec["title"],
                     "kit": {"room": rec["shell"]}}, take)
        out[name] = {"pieces": len(rows) - n_doors, "doors": n_doors, "fires": len(fires), "lacks": lacks}
        street_doors(place_id, name, ext, doors_were, take)
    write_rows(ext_f, ext)
    files_in.settle(f"{place_id}: rooms of the kit's export taken in")
    return out


def street_doors(place_id: str, room: str, ext: list[dict], stood: dict[str, dict], take=()) -> None:
    """The outside doors just paired with `room`, each way through that stood already changed only as the kit changed it."""
    places, space = ROOT / "newworld/places", f"exterior/doors/{room}"
    mine = [r for r in ext if (r.get("door") or {}).get("to_space") == room]
    new, last = [{"id": r["id"], **r["door"]} for r in mine], kit_last.last(place_id, space, places)
    for r, q in zip(mine, new, strict=True):
        was = stood.get(r["id"]) or {}
        if was.get("to_ref") != q["to_ref"]:        # never paired, or with another leaf
            continue
        old = (last or {}).get(r["id"]) or {**was, **{k: kit_last.UNKNOWN for k in q if k in was}}
        got, clash = kit_last.fields(old, q, {"id": r["id"], **was}, r["id"] in take)
        r["door"] = {k: v for k, v in got.items() if k != "id"}
        for w in clash:
            print(f"  CLASH {r['id']}: {w} of the street door of {room}: ours stands (`--take {r['id']}` for the kit's)")
    kit_last.keep(place_id, space, new, places)


STEP_OUT = 100.0   # units: a step out from an outside door's leaf, where its way out lands (place-doors, The arrival)


def ways(ext: dict, room_door: dict, middle: float = 0.0, back: bool = False) -> None:
    """A kit door pair's ways through, each in the space it leads to: into the room at the kit's arrival (the outside
    door's `to_pos`, `to_rot`), out a step from the outside leaf on its open side, facing away from it (the room
    door's `to_pos`, `to_rot`, and the outside door's `arrival`, the same value). A kit building stands behind its
    leaf's local +y, so its open side is local -y. `middle`: how far along the leaf's own x the middle of its opening
    is (0 for a leaf modelled about its middle, half its width for one modelled from its hinge)."""
    x, y, z = ext["pos"]
    t = float((ext.get("rot") or [0, 0, 0])[2])
    x, y = x + middle * math.cos(t), y - middle * math.sin(t)
    if back:                                                      # the second leaf of a pair hangs turned about
        t += math.pi
    out = [round(x - STEP_OUT * math.sin(t), 2), round(y - STEP_OUT * math.cos(t), 2), round(z, 2)]
    d = room_door["door"]
    if "arrival" in d:   # an older intake wrote the room's arrival on the room's own door
        ext["door"].setdefault("to_pos", d.pop("arrival"))
    if "arrival_yaw" in d:
        ext["door"].setdefault("to_rot", [0, 0, float(d.pop("arrival_yaw"))])
    d["to_pos"], d["to_rot"] = out, [0, 0, round((t + math.pi) % (2 * math.pi), 5)]
    ext["door"]["arrival"] = list(out)


BODY = 28.0        # units: a standing body's half width, with a little room
VIEWS = (0, 15, -15, 30, -30, 45, -45, 60, -60, 75, -75, 90, -90)


def stand(mid, out: float, pts, floor, sees) -> tuple[list[float], float] | None:
    """Where a player steps out of a door whose opening's middle is `mid` (on the floor) and whose open side looks along
    `out`: the free spot nearest a step straight out with a body's room round it, 120 units open ahead and the leaf in
    sight, and the heading. `pts`: the points of what stands near; `floor(x, y)`: the walked height there or None;
    `sees(eye)`: whether the crosshair reaches the leaf from there. None when no spot serves."""
    import numpy as np
    f, s = np.array([math.sin(out), math.cos(out)]), np.array([math.cos(out), -math.sin(out)])
    tall = pts[(pts[:, 2] > mid[2] + 30) & (pts[:, 2] < mid[2] + 125)][:, :2]
    spots = sorted(((a, b) for a in range(40, 221, 10) for b in range(-100, 101, 10)), key=lambda v: math.hypot(v[0] - STEP_OUT, v[1]))
    for a, b in spots:
        at = np.array(mid[:2]) + a * f + b * s
        if len(tall) and (np.linalg.norm(tall - at, axis=1) < BODY).any():
            continue
        z = floor(*at)
        if z is None or abs(z - mid[2]) > 24 or not sees(np.array([*at, z + 110.0])):
            continue
        for turn in VIEWS:
            h = out + math.radians(turn)
            if math.cos(h - math.atan2(at[0] - mid[0], at[1] - mid[1])) < math.cos(math.radians(55)):
                continue                                           # never looking back along the wall it came out of
            rel = tall - at
            ahead, across = rel @ [math.sin(h), math.cos(h)], np.abs(rel @ [math.cos(h), -math.sin(h)])
            if not ((ahead > 0) & (ahead < 125) & (across < BODY)).any():
                return [round(float(at[0]), 2), round(float(at[1]), 2), round(float(z), 2)], round(h % (2 * math.pi), 5)
    return None


def open_side(look: float, mid, arrival) -> float:
    """Which way a door's open side looks: a leaf's `look`, or its opposite where the kit's own arrival stands on the
    other side (the dark plane of a passage with no leaf is seen from its +y)."""
    ahead = (arrival[0] - mid[0]) * math.sin(look) + (arrival[1] - mid[1]) * math.cos(look)
    return look + math.pi if ahead < 0 else look


def walked(mesh: float | None, land: float | None, z0: float) -> float | None:
    """The height a body walks at before a door whose floor is `z0`: the higher of the pieces' floor and our land there;
    None where neither is, or where the land stands over a step above (a bank buries what lies under it). A door that
    opens on bare earth has its way out on that earth, never on the nearest piece beside it."""
    if land is not None and land > z0 + 40.0:
        return None
    return max((z for z in (mesh, land) if z is not None and z >= z0 - 40.0), default=None)


def cut_at(tris, z: float, step: float = 8.0):
    """[N, 3] points every `step` along the lines in which the triangles cut the level `z`: a wall of two great triangles
    has no corner near a body that stands against it."""
    import numpy as np
    out = [np.zeros((0, 3))]
    for t in tris[(tris[:, :, 2].min(1) < z) & (tris[:, :, 2].max(1) > z)]:
        ends = [t[i] + (t[j] - t[i]) * (z - t[i][2]) / (t[j][2] - t[i][2]) for i, j in ((0, 1), (1, 2), (2, 0)) if (t[i][2] - z) * (t[j][2] - z) < 0]
        if len(ends) == 2:
            n = max(2, int(np.linalg.norm(ends[1] - ends[0]) // step) + 2)
            out.append(ends[0] + (ends[1] - ends[0]) * np.linspace(0, 1, n)[:, None])
    return np.concatenate(out)


MOST_TURN = math.radians(55)     # an arrival's most turn from straight on (draft check allows 60)


def room_spot(mid, look: float, at, tris) -> tuple[list[float], float] | None:
    """Where one lands inside a room when the kit's own arrival `at` stands in a wall or a stair's side, or off the floor:
    the free spot nearest a step in from the door (`mid`, looking in along `look`); None when `at` serves or none is free."""
    import numpy as np

    from tools.places.draft import doors as D
    if mid[2] - at[2] > 80:                        # a hatch: the kit lands one on the floor under it, at its ladder's foot
        return None
    tris = tris[(np.abs(tris[:, :, :2].clip(np.array(at[:2]) - 400, np.array(at[:2]) + 400) - tris[:, :, :2]).max(2).min(1) == 0)
                | (np.ptp(tris[:, :, :2], axis=1).max(1) > 200)]
    pts = np.concatenate([tris.reshape(-1, 3), *(cut_at(tris, at[2] + h) for h in (35, 55, 75, 100, 120))])

    def floor(x, y):
        return D._floor_over(tris, np.array([x, y, mid[2] + 40.0]), mid[2] - 40.0)
    tall = pts[(pts[:, 2] > at[2] + 30) & (pts[:, 2] < at[2] + 125)][:, :2]
    if floor(at[0], at[1]) is not None and not (np.linalg.norm(tall - np.array(at[:2]), axis=1) < BODY).any():
        return None
    return stand(mid, look, pts, floor, lambda eye: True)


def standing_by(rows: list[dict], bases: dict, spots: list, reach: float) -> list[list[tuple[dict, "object"]]]:
    """For each of `spots`, the pieces with a point of their surface within `reach` of it on the ground, each with its points as it
    stands. Every piece is posed once, for all the spots, and only the points of one that stands by a spot stay in memory."""
    import numpy as np

    from tools.places.draft import doors as D
    at = np.array([s[:2] for s in spots], float).reshape(-1, 2)
    out: list[list] = [[] for _ in spots]
    for n, r in enumerate(rows):
        got = D._pose_pts(r, bases.get(r["base"]) or {})
        if n % 200 == 199:
            D._POSED.clear()
        if got is None or not len(got[0]):
            continue
        P = got[0]
        lo, hi = P[:, :2].min(0), P[:, :2].max(0)
        for i in np.flatnonzero(((at > lo - reach) & (at < hi + reach)).all(1)):
            if (np.linalg.norm(P[:, :2] - at[i], axis=1) < reach).any():
                out[i].append((r, P))
    D._POSED.clear()
    return out


def clear_ways(place: str, rooms: set[str] | None = None) -> list[str]:
    """Each street door's way out set where a body stands free of what the kit built before the door (a counter, a post),
    and each arrival into a room turned to where the room opens. Every other arrival is left; with `rooms`, only the doors of
    those rooms are looked at. Returns what no spot serves."""
    import numpy as np

    from tools.places import signhang
    from tools.places.draft import doors as D
    from tools.places.hands import write_rows
    from tools.places.look.scene import Scene
    pdir = ROOT / "newworld" / "places" / place
    refs, bases, ground = D.place_inputs(place)
    bases = D.with_catalogue(refs, bases)
    ext_f = pdir / "spaces" / "exterior" / "refs.jsonl"
    ext = [json.loads(x) for x in ext_f.read_text().splitlines() if x.strip()]
    solid = [r for r in refs if r.get("kind") not in ("marker", "light", "actor", "plant", "tree", "door", "activator", "other") and not r.get("removed")]
    short, moved = [], 0
    doors = [e for e in ext if e.get("kit") and (d := e.get("door") or {}).get("to_space") and d["to_space"] != "exterior" and d.get("arrival")
             and d.get("by") != "hand"        # a way out a hand of ours set (a pit's foot no walking mesh reaches: out at its head)
             and (not rooms or d["to_space"] in rooms)]
    turned: dict = {}                                 # the rooms' rows, written once at the end: the place's files are read once for every room
    by = standing_by(solid, bases, [e["pos"] for e in doors], 500)
    for i, e in enumerate(doors):
        d, (here, by[i]) = e["door"], (by[i], [])
        f = pdir / "spaces" / d["to_space"] / "refs.jsonl"
        rows = turned.get(f) or [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
        back = next(r for r in rows if r["id"] == d["to_ref"])
        cloud = D._pose_pts(e, bases[e["base"]])[0]
        near = [r for r, _ in here]
        T = [np.asarray(t).reshape(-1, 3, 3) for r in near if (t := signhang._mesh(r, bases)) is not None]
        T = np.concatenate(T) if T else np.zeros((0, 3, 3))
        T = T[(np.abs(T.mean(1)[:, :2] - e["pos"][:2]) < 600).all(1)]
        P = np.concatenate([p for _, p in here]) if here else np.zeros((0, 3))
        P = P[np.linalg.norm(P[:, :2] - e["pos"][:2], axis=1) < 500]
        yaw = float(back["door"]["to_rot"][2])
        look = float((e.get("rot") or [0, 0, 0])[2]) + math.pi               # the open side of a kit leaf is its -y
        if any(o is not e and (o.get("door") or {}).get("to_space") == d["to_space"] and math.dist(o["pos"], e["pos"]) < 200
               and math.cos(float(o["rot"][2]) - float(e["rot"][2])) < 0 and o["id"] < e["id"] for o in ext):
            look += math.pi                                                  # a pair's second leaf hangs turned about
        mid = [*((cloud[:, :2].min(0) + cloud[:, :2].max(0)) / 2), e["pos"][2]]
        look = open_side(look, mid, d["arrival"])
        leaf = cloud.mean(0)

        def floor(x, y, T=T, z0=e["pos"][2]):
            return walked(D._floor_over(T, np.array([x, y, z0 + 40.0]), z0 - 40.0), ground.height(float(x), float(y)), z0)

        def sees(eye, T=T, leaf=leaf):
            return not signhang._seg_hits(eye, leaf + (eye - leaf) / np.linalg.norm(eye - leaf) * 6.0, T)
        got = stand(mid, look, P, floor, sees)
        if got is None:
            short.append(f"{d['to_space']}: no free spot before its street door at {mid[0]:.0f},{mid[1]:.0f}")
        elif math.dist(got[0], d["arrival"]) > 1 or abs(math.sin(got[1] - yaw)) > .01:
            d["arrival"], back["door"]["to_pos"], back["door"]["to_rot"] = got[0], list(got[0]), [0, 0, got[1]]
            turned[f] = rows
            moved += 1
        sc = Scene(place, None, space=d["to_space"], floor=False)
        from tools.places import surfaces
        from tools.places.draft import geom
        R = [t for p in sc.pieces if p.get("model") and p.get("kind") not in ("door", "clutter", "light", "actor")
             and geom.solid({"model": p["model"]}) for _, t in surfaces._shapes(p, sc.bases)]
        if not R:
            continue
        R = np.concatenate(R)
        own = D._pose_pts(back, bases[back["base"]])[0]
        at = [*((own[:, :2].min(0) + own[:, :2].max(0)) / 2), back["pos"][2]]
        out_ = math.atan2(d["to_pos"][0] - at[0], d["to_pos"][1] - at[1])
        inn = room_spot(at, out_, d["to_pos"], R)
        if inn:
            d["to_pos"], d["to_rot"] = inn[0], [0, 0, inn[1]]
            moved += 1
            continue
        eye = np.array([*d["to_pos"][:2], d["to_pos"][2] + 100.0])

        def ahead(h, eye=eye, R=R):
            return not surfaces._hits(eye, np.array([math.sin(h), math.cos(h), 0.0]), R, 125.0)
        now = float(d["to_rot"][2])
        seen = D.room_view(d["to_pos"], now, R, back)
        if seen is None and ahead(now):
            continue
        off = (math.radians(seen[2]) - out_ + math.pi) % (2 * math.pi) - math.pi if seen else now - out_
        most = max(-MOST_TURN, min(MOST_TURN, off))                          # never looking back along the door's wall
        turns = [part * most for part in (1, .8, .6, .4, .2, 0)] + [math.radians(t) for t in (-20, 20, -40, 40, -55, 55)]
        if (h := next((out_ + t for t in turns if ahead(out_ + t)), None)) is not None:          # as far toward the room as stays clear ahead
            d["to_rot"] = [0, 0, round(h % (2 * math.pi), 5)]
            moved += 1
    posts = [r for r in ext if (r.get("kit") or {}).get("sign") and r["kind"] == "static"]
    for r, here in zip(posts, standing_by(solid, bases, [r["pos"] for r in posts], 600)):      # a post of ours (a totem) stands on the paving, clear of the kit's things
        own = D._pose_pts(r, bases[r["base"]])[0]
        mid, low = np.array(r["pos"], float), float(own[:, 2].min())
        here = [(q, p) for q, p in here if q["id"] != r["id"]]
        T = np.concatenate([np.asarray(t).reshape(-1, 3, 3) for q, _ in here if (t := signhang._mesh(q, bases)) is not None])
        P = np.concatenate([p for _, p in here])
        wide = float(np.linalg.norm(own[:, :2] - mid[:2], axis=1).max())
        got = sorted((math.hypot(a, b), a, b, z) for a in range(-400, 401, 25) for b in range(-400, 401, 25)
                     if (z := D._floor_over(T, np.array([mid[0] + a, mid[1] + b, low + 60.0]), low - 200.0)) is not None)
        pave = Counter(round(z / 8) for *_, z in got).most_common(1)[0][0] * 8 if got else 0      # the floor most of the ground there is
        for _, a, b, z in got:
            at = mid[:2] + [a, b]
            tall = P[(P[:, 2] > z + 16) & (P[:, 2] < z + 150)][:, :2]
            if abs(z - pave) < 12 and not (len(tall) and (np.linalg.norm(tall - at, axis=1) < wide + 10).any()):
                r["pos"] = [round(float(at[0]), 2), round(float(at[1]), 2), round(float(mid[2] + z - low), 2)]
                r["kit"]["pose"] = pose_key(r)
                break
        else:
            short.append(f"no free paving for the post {r['id']}")
    for f, rows in turned.items():
        write_rows(f, rows)
    write_rows(ext_f, ext)
    print(moved, "ways through set clear")
    return short


KIT_REPO = Path(os.environ.get("ARGONIA_KIT", Path.home() / "codex-city-kit-builder"))


def room_dir(place_id: str, space: str) -> Path | None:
    """The kit's own folder of a kit-built place's room (its room.json: views, reserves), or None (not a kit room, or
    the kit is not staged on this machine)."""
    places = Path(os.environ.get("PLACES_DIR") or ROOT / "newworld" / "places")      # a source place's view stands elsewhere (srcview)
    kit = json.loads((places / place_id / "place.json").read_text()).get("kit") or {}
    if not kit:
        return None
    d = KIT_REPO / "work" / str(kit.get("namespace") or place_id).capitalize() / "atlas" / "rooms" / space
    return d if (d / "room.json").exists() else None


def views(room: Path) -> dict[str, dict]:
    """A kit room's own judging views by use (room.json `views`: Entry, Hearth, Work, Craft, Rise, Loft): each its eye
    and the point it looks at in game units, and its lens (mm)."""
    rec = json.loads((room / "room.json").read_text())
    return {k: {"eye": [round(c * UNITS, 1) for c in v[0]], "target": [round(c * UNITS, 1) for c in v[1]], "lens": v[2]}
            for k, v in (rec.get("views") or {}).items()}


def spots(room: Path) -> list[dict]:
    """A kit room's reserved spots (`room.json` `reserves`), read only: each its role, where the thing's underside
    stands in the room's frame in game units (the kit's reserve height is the underside, never an origin), its turn
    and its extent in game units. A spot is where a hand places a thing of ours by looking (place-interiors); nothing
    is written from it."""
    rec = json.loads((room / "room.json").read_text())
    out = []
    for r in rec.get("reserves") or []:
        x, y, z, yaw = (list(r["position"]) + [0.0])[:4]
        out.append({"role": r["role"], "underside": [round(x * UNITS, 1), round(y * UNITS, 1), round(z * UNITS, 1)],
                    "yaw": round(float(yaw), 4), "extent": [round(v * UNITS, 1) for v in (r.get("extent") or [])]})
    return out


def paint_rows(intent: dict, textures: dict[str, str], pins: dict[str, tuple[float, float]]) -> dict[str, list[dict]]:
    """The kit's symbolic ground paint (ProjectDraft/ground-intent.json rows, each naming a texture by editor id) as
    paint.jsonl strokes of the place whose pin is nearest the stroke's middle, each texture resolved to our land
    texture's key (`textures`: editor id, or a light kit's plain word for the ground -> key); numbered from paint.0001 in each place."""
    out: dict[str, list[dict]] = {p: [] for p in pins}
    for r in intent["rows"]:
        pts = r.get("polygon") or [p[:2] for p in r.get("points") or []]
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        place = min(pins, key=lambda p: (pins[p][0] - cx) ** 2 + (pins[p][1] - cy) ** 2)
        said = r.get("edid") or r.get("want") or r["ground"]
        row = {k: v for k, v in r.items() if k not in ("id", "edid", "want", "ground")}
        row.update(texture=textures[said], by="agent", why=f"{r.get('why', '')} (the city kit's {said})")
        out[place].append(row)
    for rows in out.values():
        for i, row in enumerate(rows, 1):
            row["id"] = f"paint.{i:04d}"
    return out


def make_ground(place_id: str, root: Path) -> Path | None:
    """A place's ground bundle (`ground.<place_id>`), extracted from our world file round the place when no tool has made it yet.
    Only under the bundles root the extractor writes to; elsewhere (a test's root) None."""
    from tools.places import extract
    if Path(root).resolve() != extract.BUNDLES.resolve():
        return None
    return extract.run(extract.ground_job(extract.load_place(place_id), None))


def ensure_ground(bundle_id: str, root: Path) -> bool:
    """A place's ground bundle made again when it is gone (tidying a full disk deletes what can be made again), whether a kit built the
    place or it was carried. Returns whether it stands."""
    if (root / bundle_id / "bundle.json").exists():
        return True
    if not (ROOT / "newworld/places" / bundle_id.removeprefix("ground.") / "place.json").exists():
        return False
    with (root / f".{bundle_id}.lock").open("w") as one:
        fcntl.flock(one, fcntl.LOCK_EX)
        return (root / bundle_id / "bundle.json").exists() or make_ground(bundle_id.removeprefix("ground."), root) is not None


def ensure_bundle(bundle_id: str, root: Path) -> bool:
    """The source bundle of a kit-built place (`src.kit.<place_id>`), made on demand and never committed: the kit's
    statics as its bases, no refs (the place's refs are its own files), and the place's ground as the source's ground,
    since the kit builds at our coordinates. The tools read a kit place through it as they read a carried one. Returns
    whether it was made."""
    if not bundle_id.startswith("src.kit."):
        return False
    place_id = bundle_id[len("src.kit."):]
    with (root / f".{bundle_id}.lock").open("w") as one:       # two spaces of a place filled at once both ask for it and for its ground
        fcntl.flock(one, fcntl.LOCK_EX)
        ground = root / f"ground.{place_id}"
        if not (ground / "bundle.json").exists():
            ground = make_ground(place_id, root)
            if ground is None:
                return False
        return _made_bundle(place_id, bundle_id, root, ground)


def _made_bundle(place_id: str, bundle_id: str, root: Path, ground: Path) -> bool:
    bdir = root / bundle_id
    table = load()
    stamp = {"kit_statics": kit_table.digest(), "rows": 2,
             "ground": json.loads((ground / "bundle.json").read_text()).get("stamp")}
    bj = bdir / "bundle.json"
    if bj.exists() and json.loads(bj.read_text()).get("stamp") == stamp:
        return True
    tmp = bdir.with_name(bdir.name + ".part")
    shutil.rmtree(tmp, ignore_errors=True)
    (tmp / "spaces" / "exterior").mkdir(parents=True)
    gmeta = json.loads((ground / "bundle.json").read_text())
    meta = {"bundle_id": bundle_id, "kind": "source", "title": f"The owner's city kit at {place_id}",
            "plugins": gmeta.get("plugins", []), "source_plugins": [], "worldspace": gmeta.get("worldspace"),
            "worldspace_edid": gmeta.get("worldspace_edid"), "anchor": gmeta.get("anchor"),
            "cells": gmeta.get("cells", []), "stamp": stamp}
    bj_tmp = tmp / "bundle.json"
    bj_tmp.write_text(json.dumps(meta, indent=1))
    # a made bed or chest is what its row says, by its own name: read as a nameless static, no check knows a bed for one
    kinds = {"DOOR": "Door", "FURN": "Furniture", "CONT": "Container"}
    rows = [{"key": k, "edid": v["edid"], "type": kinds.get(v["sig"], "Static"),
             "kind": kinds.get(v["sig"], "Static").lower(), "name": v.get("name"), "model": v["model"],
             "plugin": PLUGIN, "bounds": v["bounds"], "nordic": False} for k, v in sorted(table.items())]
    (tmp / "bases.jsonl").write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows))
    (tmp / "npcs.jsonl").write_text("")
    gx = ground / "spaces" / "exterior"
    sj = json.loads((gx / "space.json").read_text())
    (tmp / "spaces" / "exterior" / "space.json").write_text(json.dumps({**sj, "refs": 0, "doors": 0}, indent=1))
    (tmp / "spaces" / "exterior" / "refs.jsonl").write_text("")
    (tmp / "spaces" / "exterior" / "navmesh.jsonl").write_text("")
    for f in ("terrain.json", "terrain.f32"):
        shutil.copyfile(gx / f, tmp / "spaces" / "exterior" / f)
    if bdir.is_symlink():   # a link to another tree's copy (the look daemon's bundles): this tree's own made in its place
        bdir.unlink()
    shutil.rmtree(bdir, ignore_errors=True)
    tmp.rename(bdir)
    return True


@__import__("tools.places.heavy_lock", fromlist=["heavy_main"]).heavy_main("kit_intake")
def main(argv: list[str] | None = None) -> int:
    from tools.places.heavy_lock import heavy_lock
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] in (["planes"], ["clear-ways"]):         # the whole place's meshes in memory
        with heavy_lock(f"places kit_intake {argv[0]} {argv[-1]}", world="none"):
            return _main(argv)
    return _main(argv)


def _main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="kit_intake")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("statics", "data", "sections"):
        p = sub.add_parser(name)
        p.add_argument("draft", type=Path)
        p.add_argument("--namespace", default="gideon")
        if name == "data":
            p.add_argument("--owed", help='the lead\'s dated order, "lead, <date>: <why>": the outside goes in with its unpassed pictures owed')
    p = sub.add_parser("refs")
    p.add_argument("draft", type=Path)
    p.add_argument("place")
    p.add_argument("--sections", nargs="+", required=True, help="the section name prefixes of this place")
    p.add_argument("--exclude", nargs="*", default=[])
    p.add_argument("--namespace", default="gideon")
    TAKES = [p]
    p = sub.add_parser("room")
    TAKES.append(p)
    p.add_argument("room", type=Path, help="a kit room's game folder (RoomDraft-*/<Shell>)")
    p.add_argument("place")
    p.add_argument("space")
    p.add_argument("--door", required=True, help="our id of the exterior door the room is entered by")
    p.add_argument("--name", required=True, help="the room's name, shown on its door and inside")
    p.add_argument("--copy-of", required=True, help="the header cell `<source_id>/<cell edid>` (lighting, sound, flags)")
    p.add_argument("--namespace", default="gideon")
    p = sub.add_parser("rooms", help="some rooms of a light-kit city, before its exterior is taken in")
    TAKES.append(p)
    p.add_argument("export", type=Path, help="the city's interior export (Data/ and rooms/<Room>/)")
    p.add_argument("place")
    p.add_argument("--rooms", nargs="+", required=True)
    p.add_argument("--copy-of", default="Skyrim.esm/WhiterunAmrensHouse", help="the header cell")
    p.add_argument("--namespace", required=True)
    p.add_argument("--draft", type=Path, help="the exterior's ProjectDraft, once taken in: every street door paired both ways")
    p = sub.add_parser("changed", help="what a change to a taken-in city's own code changed, alone")
    TAKES.append(p)
    p.add_argument("work", type=Path, help="the folder the kit's tools/changed.py ran in")
    p.add_argument("places", nargs="+", help="each place the city was taken into, as place or place=Section,Section (the beginnings of its kit sections)")
    p.add_argument("--leave", default="", help="pieces not to take yet, comma apart")
    p.add_argument("--registration", type=Path, help="registration.json of the first ProjectDraft: where each place was set")
    p.add_argument("--keep", action="store_true", help="leave the change's models on the disk")
    p.add_argument("--origin", type=float, nargs=2, required=True, help="the city's own 0, 0 in our world")
    p.add_argument("--namespace", default="gideon")
    p = sub.add_parser("clear", help="delete exports' models and pictures once ours hold them all (`changed` does it for its own)")
    p.add_argument("folders", type=Path, nargs="+")
    p.add_argument("--namespace", required=True)
    p = sub.add_parser("atlases", help="the room atlases older than their models made again (ARGONIA_KIT: another checkout's)")
    p.add_argument("namespace")
    p = sub.add_parser("swap", help="models made beside (ARGONIA_DERIVED) set over the made ones, once no update of the play machine reads them")
    p.add_argument("beside", type=Path)
    p = sub.add_parser("spots", help="a kit room's reserved spots, read only")
    p.add_argument("room", type=Path, help="a kit room's game folder (RoomDraft-*/<Shell>)")
    p = sub.add_parser("ways", help="write every kit door pair's ways through of a place already taken in")
    p.add_argument("place")
    p = sub.add_parser("planes", help="a light kit's occlusion planes that hold in its walls as they stand here")
    p.add_argument("draft", type=Path); p.add_argument("place")
    p = sub.add_parser("clear-ways", help="every way out set clear of what stands before its door, every way in turned to the open room, every plant eased out of a doorway")
    p.add_argument("place")
    p.add_argument("--rooms", default="", help="Room1,Room2: only the doors of these rooms, after a taking of some rooms alone")
    for p in [*TAKES, sub.choices["data"]]:
        p.add_argument("--take", default="", help="ids or pieces, comma apart: the kit's version of these, where we changed them too")
    a = ap.parse_args(argv)
    take = tuple(filter(None, getattr(a, "take", "").split(",")))
    if a.cmd == "planes":
        from tools.places.hands import write_rows
        from tools.places.draft.doors import place_inputs
        rows, bad = planes(a.draft, a.place, place_inputs(a.place)[2].height)
        f = ROOT / "newworld/places" / a.place / "spaces/exterior/refs.jsonl"
        there = [json.loads(ln) for ln in f.read_text().splitlines() if PLANES not in ln]
        write_rows(f, there + rows)
        print("\n".join(bad)); print(f"{a.place}: {len(rows)} occlusion planes stand, {len(bad)} let the eye out and are left")
        return
    if a.cmd == "clear-ways":
        from tools.places.kit_plants import doorways
        short = clear_ways(a.place, set(filter(None, a.rooms.split(","))))
        print("\n".join(short))
        n, gone = (0, []) if a.rooms else doorways(a.place)      # the ways set, the kit's plants are eased out of them: one step, never a second to remember
        print(f"{n} plants turned or made smaller clear of the doors, {len(gone)} taken out: {' '.join(gone)}")
        return bool(short)
    if a.cmd in ("data", "changed", "room", "rooms"):
        to_write(DERIVED)
    if a.cmd == "changed":
        places = {p: tuple(filter(None, s.split(","))) for p, _, s in (q.partition("=") for q in a.places)}
        if any(places.values()) and not a.registration:
            raise SystemExit("a place of its own sections may stand off its spot in the city's plan: give --registration <ProjectDraft>/registration.json")
        shift = {v["id"]: v["applied_m"] for v in json.loads(a.registration.read_text()).values()} if a.registration else {}
        got = changed(a.work, places, a.namespace, tuple(a.origin), tuple(filter(None, a.leave.split(","))), shift, take)
        print(got["models"], "models,", got["new"], "new rows,", got["gone"], "gone")
        for key, *at in got["ours"]:
            print(f"  {key} at {at} is not in our rows as the kit set it: ours stands; look at it")
        print("\n".join(cost(a.work)))
        lit(a.namespace)
        got["files"].settle(f"a change of the kit taken in for {', '.join(places)}")
        if not a.keep and not a.leave and not got["files"].clash:
            print(f"{clear(a.work, a.namespace) / 2**20:,.0f} MB of the export deleted: ours hold every file")
        return 0
    if a.cmd == "ways":
        from tools.places.hands import write_rows
        pdir = ROOT / "newworld" / "places" / a.place
        ext_f = pdir / "spaces" / "exterior" / "refs.jsonl"
        ext_rows = [json.loads(line) for line in ext_f.read_text().splitlines() if line.strip()]
        n, table = 0, load()
        for e in ext_rows:
            d = e.get("door") or {}
            if e.get("base") in table and table[e["base"]]["bounds"][0][0] > -1 and d.get("to_space"):
                raise SystemExit("a leaf modelled from its hinge has its ways written by `rooms ... --draft`")
            if not (e.get("kit") and d.get("to_space") and d["to_space"] != "exterior"):
                continue
            f = pdir / "spaces" / d["to_space"] / "refs.jsonl"
            rows = [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
            ways(e, next(r for r in rows if r["id"] == d["to_ref"]))
            write_rows(f, rows)
            n += 1
        write_rows(ext_f, ext_rows)
        print(n, "door pairs given their ways through")
        return 0
    if a.cmd == "swap":
        from tools.places import kit_baked
        from tools.places.kit_lights import relit
        for d in sorted(a.beside.glob("argonia-*")):
            relit(a.beside, name := d.name.removeprefix("argonia-"))
            got, off = kit_baked.solids(d / "meshes", KIT_REPO / "work" / name.title() / "atlas" / "rooms")
            print(f"{name}: the solids of {len(got)} rooms the kit baked taken again" + (f"; not in the piece's own frame: {', '.join(off)}" if off else ""))
        print(f"{kit_baked.bare(a.beside, DERIVED)} collision-only copies made again")
        print(swap(a.beside), "files set over the made models: land the rows that go with them now")
        from tools.places import built
        for d in sorted(a.beside.glob("argonia-*")):
            built.accept_models(d.name, "models made beside set over the made ones")
        for d in sorted(a.beside.glob("argonia-*")):
            print(f"{d.name}: {len(atlases_again(d.name.removeprefix('argonia-')))} rooms' atlases made again")
        return 0
    if a.cmd == "atlases":
        print(*atlases_again(a.namespace), "made again")
        return 0
    if a.cmd == "data" and a.namespace != "gideon" and (bad := unseen_by_a_stranger(a.draft)):
        if a.owed:
            from tools.places.kit_provisional import owed
            late, bad = owed(bad, a.owed)
            print("\n".join(["taken in provisionally, each of these owed:", *late]))
    if a.cmd == "data" and a.namespace != "gideon" and bad:
        print("\n".join(["not taken in: the hand-over has to show every part of it, read by a stranger (skill place-kit-session, A hand-over is judged by its pictures)", *bad]))
        return 1
    if a.cmd == "rooms" and (bad := rooms_unsound(a.export, a.draft, a.rooms, a.namespace)):
        print("\n".join(["not taken in: a room's files, cost, collision and doors pass first (skill place-kit-interiors, Rooms before their reading)", *bad]))
        return 1
    if a.cmd == "rooms" and a.draft:
        meta = json.loads((ROOT / "newworld" / "places" / a.place / "place.json").read_text())
        heads = {"*": {"copy_of": a.copy_of}, **((meta["kit"].get("rooms") or {}).get("heads") or {})}
        for name, n in rooms_paired(a.export, a.draft, a.place, a.rooms, heads, a.namespace, take).items():
            print(name, *(f"{k} {v}" for k, v in n.items() if k != "lacks"))
        provisional(a.export, a.place, a.rooms)
        return 0
    if a.cmd == "rooms":
        for name, lacks in rooms_only(a.export, a.place, a.rooms, a.copy_of, a.namespace, take).items():
            print(name, "taken in" + (f"; the exterior's own models, not in this export: {', '.join(lacks)}" if lacks else ""))
        provisional(a.export, a.place, a.rooms)
        return 0
    if a.cmd == "clear":
        for f in a.folders:
            print(f"{f}: {clear(f, a.namespace) / 2**20:,.0f} MB freed")
        return 0
    if a.cmd == "spots":
        for sp in spots(a.room):
            print(json.dumps(sp))
        return 0
    if a.cmd == "room":
        from tools.places import kit_fires, kit_lights, kit_plants
        from tools.places.hands import write_rows
        files_in = data(a.room, a.namespace, take=take)
        room_statics(a.room, a.namespace)
        rows, outside = room_rows(a.room, a.place, a.space, a.door, a.namespace)
        pdir = ROOT / "newworld" / "places" / a.place
        ext = pdir / "spaces" / "exterior" / "refs.jsonl"
        ext_rows = [json.loads(line) for line in ext.read_text().splitlines() if line.strip()]
        hit = [r for r in ext_rows if r["id"] == a.door]
        if not hit:
            raise SystemExit(f"{a.door}: not an exterior ref of {a.place}")
        stood = {a.door: dict(hit[0].get("door") or {})}
        hit[0]["door"] = {**stood[a.door], **outside}
        ways(hit[0], next(r for r in rows if r["id"] == outside["to_ref"]))
        rec = json.loads((a.room / "room.json").read_text())
        fires = kit_fires.rows(rec.get("fires") or [], a.place, a.space)
        rows += fires + kit_lights.rows(rec, a.place, a.space, fires) + kit_plants.rows(rec.get("plants") or [], a.place, a.space)
        space_taken(a.place, a.space, rows, {"copy_of": a.copy_of, "cut": {"empty": True}, "name": a.name, "kit": {"room": rec["shell"]}}, take)
        street_doors(a.place, a.space, ext_rows, stood, take)
        write_rows(ext, ext_rows)
        files_in.settle(f"{a.place}: {a.space} taken in from the kit")
        print(len(rows), "room refs;", a.door, "->", outside["to_ref"])
        return 0
    if a.cmd == "statics":
        print(len(statics(a.draft, a.namespace)), "kit statics")
    elif a.cmd == "data":
        files_in = data(a.draft, a.namespace, take=take)
        lit(a.namespace)
        files_in.settle(f"the {a.namespace} kit's export taken in")
        print("\n".join(cost(a.draft)))
    elif a.cmd == "sections":
        for s, n in sorted(Counter(r["section"] for r in kit_refs(a.draft)).items()):
            print(n, s)
    else:
        from tools.places import kit_fires, kit_plants
        rows = place_rows(a.draft, a.place, a.sections, a.exclude, a.namespace)
        rows += kit_fires.outside(a.draft, a.place, a.sections, a.exclude) + kit_plants.outside(a.draft, a.place, a.sections, a.exclude)
        rows += signs(a.draft, a.place)
        d = ROOT / "newworld" / "places" / a.place / "spaces" / "exterior"
        space_taken(a.place, "exterior", rows, None, take)
        for r in rows:
            if r["base"] in HELD_HIST:
                print(f"{r['id']}: {r.get('why', 'a root-tree')}: {r['base']} at {r['pos']}, scale {r['scale']}")
        print(len(rows), "refs")
        if a.namespace != "gideon" and (d.parents[1] / "place.json").exists():
            outside_mark(a.draft, a.place)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
