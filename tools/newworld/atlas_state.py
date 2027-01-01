"""Whether the published Atlas (the new world's map page) is current with the place records and the fast travel network it shows.

    python3 -m tools.newworld.atlas_state check            # exit 1 when the Atlas is behind
    python3 -m tools.newworld.atlas_state owe PLACE...     # finalise: the page of PLACE is owed, not failing
    python3 -m tools.newworld.atlas_state mark-published --served FILE
        # after publishing every file of out/newworld/map: FILE is the artifact's list_files answer saved as JSON;
        # refused unless the served files are exactly the build's, path by path and sha256 by sha256

Runs on system python3 (no numpy). The tables are the ones tools/newworld/map_page.py reads for places and regions.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = Path("newworld/story/data/db")
TABLES = (
    "place", "place_alias", "place_danger", "place_design", "place_encounter", "place_influence", "place_kit", "place_lore",
    "place_name", "place_name_word", "place_piece", "place_quest_asker", "place_quest_need", "place_role", "place_state", "place_give", "place_kind", "place_law",
    "place_note", "place_source", "source", "place_terrain_need", "source_place", "region",
    "region_note", "region_note_source", "culture", "symbol", "cell", "road", "road_vertex", "border_vertex",
    "travel_mode", "travel_operator", "travel_stop", "travel_route",
)
TEMPLATE = Path("tools/newworld/map_page.html")
KITS = Path("newworld/places/kits.jsonl")     # each kit's name, on a place's page
PEOPLES = Path("newworld/sources/styles/identities.json")   # how each people builds, a page of its own
NETWORK = Path("newworld/sources/travel/network.json")  # the fast travel layer's source (tools/newworld/travel.py)
RECORD = Path(__file__).with_name("atlas.json")
BUILD = Path("out/newworld/map")   # the built page and its files, as tools/newworld/map_page.py writes them
MAP_CODE = ("tools/places/placemap.py", "tools/places/studio/web/js/placemap.js", "tools/places/studio/web/css/placemap.css",
            "tools/newworld/stills.py", "tools/ingame/walkfilm.py")
PLACES = "newworld/places"   # each place's committed files: what its map on the page is drawn from
# the generated layers the page reads from out/ (map_page.py): the terrain build (its heightmap is refused when it is not
# the build's own, so the build's record stands for it), the water rasters and shapes, the scope and the worldspaces
WORLD_INPUTS = ("out/newworld/terrain/build.json", "out/newworld/raster/water.png", "out/newworld/raster/foreign.png",
                "out/newworld/water_classified.json", "out/newworld/water_classified.png", "out/newworld/water_arrows.json",
                "out/newworld/scope_cells.json", "out/newworld/margin_cells.json", "out/newworld/plugin/worldspaces.json",
                "newworld/sources/worldspaces.json")
BUILT = Path("out/newworld/map.build.json")   # the sources' hash the page in out/ was built from (map_page.py writes it)


def sources_hash(root: Path = ROOT, skip=()) -> str:
    h = hashlib.sha256()
    for rel in [*(DB / f"{t}.jsonl" for t in TABLES), TEMPLATE, NETWORK, KITS, PEOPLES, *(Path(x) for x in WORLD_INPUTS)]:
        p = root / rel
        h.update(str(rel).encode() + b"\0" + (p.read_bytes() if p.exists() else b"") + b"\0")
    h.update(committed_maps(root, skip).encode())
    h.update(stills_key(root).encode())
    from tools.newworld.design_pages import dungeon_pages   # the finished dungeon designs that open from the page
    h.update(dungeon_pages.key(root).encode())
    from tools.ingame import walkfilm   # a place's newer walk film makes the Atlas behind
    h.update(walkfilm.key().encode())
    return h.hexdigest()[:16]


# What a place's map on the page is drawn from, by its readers: the draft bundle (tools/places/draft_bundle.py: place.json,
# spaces/, agent-edits/ and the FILES tables) and the map itself (tools/places/placemap.py: quests.jsonl, approaches.json
# through tools/places/approach.py); and the place's design (design.md), which the page shows beside the map. Nothing
# else of a place's folder reaches the page: the rulings, the walk faults
# and records, the time log, the ledger, the form ids, the promises and the notes are left out, so a commit of those
# never makes the Atlas behind.
MAP_FILES = ("place.json", "quests.jsonl", "approaches.json", "people.jsonl", "paths.jsonl", "clear.jsonl", "land.jsonl",
             "walk.jsonl", "paint.jsonl", "states.jsonl")
MAP_DIRS = ("spaces", "agent-edits")
PAGE_FILES = ("design.md",)   # read by the page itself, not by the map: a place's design (tools/newworld/map_page.py)


def map_input(rel: list[str]) -> bool:
    """Whether a file of a place's folder (its path parts below the folder) is read by the place's map or page."""
    return bool(rel) and (rel[0] in MAP_DIRS and len(rel) > 1 or len(rel) == 1 and rel[0] in (*MAP_FILES, *PAGE_FILES))


def map_pathspecs(pid: str) -> list[str]:
    """The git pathspecs of a place's map inputs."""
    return [f"{PLACES}/{pid}/{f}" for f in (*MAP_FILES, *MAP_DIRS)]


def stills_key(root: Path = ROOT) -> str:
    """The recent stills each place map pins (tools/newworld/stills.py): picked from the committed walk ledgers and
    the approved views from the air, never the image bytes; a new pick makes the Atlas behind."""
    from tools.newworld import stills
    return stills.key(root)


def committed_maps(root: Path = ROOT, skip=()) -> str:
    """The place maps' committed inputs: the git object id at HEAD of each file of each place's folder and of the
    map code. Never a place's `edits/` folder (the owner's saves and notes, which the studio commits as he works and
    no map draws: the draft's own key leaves it out the same way), the generated maps under out/ nor a working tree's
    uncommitted edits; the page's maps are drawn from these same committed files when it is built."""
    import subprocess
    out = subprocess.run(["git", "ls-tree", "-r", "HEAD", f"{PLACES}/", *MAP_CODE], cwd=root, capture_output=True,
                         text=True).stdout
    rows = []
    for ln in out.splitlines():
        if chr(9) not in ln:
            continue
        meta, path = ln.split(chr(9), 1)
        parts = path.split("/")
        if path.startswith(PLACES + "/") and ("@" in parts[2] or not map_input(parts[3:])):
            continue   # a variant draft's folder, or a file no place map reads
        if path.startswith(PLACES + "/") and parts[2] in skip:
            continue   # a place whose page is owed (owe)
        rows.append(f"{meta.split()[2]} {path}")
    rows.sort()
    return "\n".join(rows)


def record(path: Path = RECORD) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def owed_current(rec: dict, root: Path = ROOT) -> bool:
    """Behind only by the places a finalise owes: everything else is as it was when they were owed."""
    o = rec.get("owed") or {}
    return bool(o.get("places")) and sources_hash(root, o["places"]) == o.get("rest")


def owe(places, root: Path = ROOT, path: Path = RECORD) -> str | None:
    """Record that the Atlas page of these places is owed: a finalise commits a place's new files, builds the page
    and wakes an agent to publish it; until it is published and marked, the Atlas is behind by these places alone
    and the check passes (the owed entry names them). Refused when the Atlas is already behind by anything else.
    mark-published clears it."""
    msg = check(root, path)
    if msg:
        return msg
    rec = record(path)
    names = sorted(set((rec.get("owed") or {}).get("places", [])) | set(places))
    rec["owed"] = {"places": names, "rest": sources_hash(root, names),
                   "since": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}
    path.write_text(json.dumps(rec, indent=2) + "\n")
    return None


def check(root: Path = ROOT, path: Path = RECORD) -> str | None:
    rec, now = record(path), sources_hash(root)
    if rec.get("published_hash") == now or owed_current(rec, root):
        return None
    return (f"Atlas behind: the place records are at {now}, the published page at {rec.get('published_hash')}. "
            f"Rebuild and republish it ({rec.get('url', 'no url recorded')}): "
            "python3 tooling/pages.py owed, publish what it prints, python3 tooling/pages.py mark atlas --version <the publish's version>")


def record_build(root: Path = ROOT) -> str:
    """Written by map_page.py when it builds: the sources' hash the page in out/ is built from."""
    h = sources_hash(root)
    (root / BUILT).parent.mkdir(parents=True, exist_ok=True)
    (root / BUILT).write_text(json.dumps({"sources_hash": h, "built": datetime.now(timezone.utc).strftime(
        "%Y-%m-%d %H:%M UTC")}) + "\n")
    return h


def build_stale(root: Path = ROOT) -> str | None:
    """Why the page in out/ is older than its sources, or None: a build is marked published only while every source
    is as it was when it was built (2026-12-11: the page stayed four days behind its world unseen)."""
    try:
        built = json.loads((root / BUILT).read_text())["sources_hash"]
    except (OSError, ValueError, KeyError):
        return f"no record of what the page in {BUILD} was built from ({BUILT}): build it again"
    now = sources_hash(root)
    return None if built == now else (f"the page in {BUILD} was built from sources at {built}; they are at {now} now: "
                                      "build it again (~/.argonia/venv/bin/python -m tools.newworld.map_page) and publish that")


def build_files(root: Path = ROOT) -> dict:
    """{served path: sha256} of every file of the built page."""
    d = root / BUILD
    return {p.relative_to(d).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(d.rglob("*")) if p.is_file()}


def served_faults(served: dict, built: dict) -> list:
    """How the served artifact differs from the build. served is list_files' answer ({"files": [{path, sha256}]})."""
    got = {f["path"]: f.get("sha256") for f in served.get("files", [])}
    bad = [f"missing on the artifact: {p}" for p in sorted(built.keys() - got.keys())]
    bad += [f"served but not built: {p}" for p in sorted(got.keys() - built.keys())]
    bad += [f"differs from the build: {p}" for p in sorted(built.keys() & got.keys()) if got[p] != built[p]]
    return bad


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "check"
    if cmd == "check":
        msg = check()
        owed = (record().get("owed") or {}).get("places") if not msg and record().get("published_hash") != sources_hash() else None
        print(msg or (f"Atlas owed: the page of {', '.join(owed)} is built and waits to be published" if owed else "Atlas current"))
        return 1 if msg else 0
    if cmd == "owe":
        msg = owe(argv[1:])
        print(msg or f"owed {' '.join(argv[1:])}")
        return 1 if msg else 0
    if cmd == "mark-published":
        if len(argv) != 3 or argv[1] != "--served":
            print("mark-published needs --served FILE: the artifact's list_files answer, saved as JSON")
            return 2
        stale = build_stale()
        if stale:
            print(f"not marked: {stale}")
            return 1
        bad = served_faults(json.loads(Path(argv[2]).read_text()), build_files())
        if bad:
            print(f"not marked: the artifact does not serve the build ({len(bad)} files)")
            print("\n".join(bad[:20]))
            return 1
        rec = record()
        rec.pop("owed", None)
        rec["published_hash"] = sources_hash()
        rec["published"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        RECORD.write_text(json.dumps(rec, indent=2) + "\n")
        print(f"recorded {rec['published_hash']}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
