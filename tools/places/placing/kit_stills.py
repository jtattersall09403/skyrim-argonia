"""The pictures people see of a kit in the making: its rooms with the real held pieces in place.

    python -m tools.places.placing stills <city> <place> --kit <kit checkout with the export> [--rooms A,B]
    python -m tools.places.placing stills <city> <place> --hang A,B [--note "what it shows"]          those you have opened and found fit to show

A builder works where no game file is, so what it draws itself is a shell with blocks. This takes what it pushed (each
space's room.json, furnish.json and solids, and its exported models), places every piece by its own relations with the
code that will place it in the game, and draws it. All of it happens in a tree of its own under
`~/.argonia/scratch/kit-stills/<city>`: no place file, key table or models folder that anyone else reads is changed, so a
city can be drawn long before it is taken in. A space with no furniture, or with no loose thing chosen, is refused.
The stills wait in that folder; `--hang` puts the ones named into `~/.argonia/state/gallery/<city>` with their captions."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from tools.places import kit_intake

ROOT = Path(__file__).resolve().parents[3]
MAIN = Path.home() / "skyrim-argonia"
BASE = Path.home() / ".argonia/scratch/kit-stills"
DERIVED = Path.home() / ".argonia/derived"
EYES = 3            # of one room: a picture each


def bare(folder: Path) -> str | None:
    """Why a space is not drawn: it has no furniture, or nobody chose what lies in it."""
    f = folder / "furnish.json"
    said = json.loads(f.read_text()) if f.exists() else {}
    things = said.get("things") or []
    if not any(r.get("role") != "goods" for r in things):
        return "it stands bare"
    if not any(r.get("role") == "goods" for r in things) and not said.get("no_loose"):
        return "no loose thing is laid in it"
    return None


def said(record: dict) -> dict:
    """The record with what its rows are written in said outright. A room of a show of scenes often says it only in words;
    its bounds, always metres, tell: a piece may stand out of them, never several rooms' length away (the explorer's own rule)."""
    P, b = [r["position"][:3] for r in record.get("refs") or [] if r.get("position")], record.get("bounds")
    far = max((abs(v) for p in P for v in p), default=0)
    game = b and far > 2.5 * max(abs(v) for v in (*b["lo"], *b["hi"])) + 12
    return record if record.get("ref_frame") or not b or game else {**record, "ref_frame": "metres-ccw"}


def placements(folder: Path) -> list:
    """The pieces a room is built of, in the game's units and turns, as the intake reads them from the room's own refs."""
    record = said(json.loads((folder / "room.json").read_text()))
    record["refs"] = [{**r, "mesh": r.get("mesh") or r["key"]} for r in record.get("refs") or []]
    for r in record["refs"]:
        r.pop("key", None)
    return [dict(mesh=r["mesh"], type=r.get("type", "STAT"), position=r["position"], yaw=r.get("yaw", r.get("turn", 0.0)) or 0.0, scale=r.get("scale", 1.0) or 1.0, slot=r.get("slot"))
            for r in kit_intake.in_game(record)]


def eyes(kit: Path, city: str, room: str) -> list:
    """The views the kit's own scenes give of the room (scenes.json), as the drawing asks for them: in the game's units, by name."""
    f = kit / "cities" / city / "scenes.json"
    views = [v for s in (json.loads(f.read_text())["scenes"] if f.exists() else []) for v in s.get("views") or [] if v.get("room") == room]
    return [dict(name=v["name"], eye=[round(c * kit_intake.UNITS, 1) for c in v["eye"]], to=[round(c * kit_intake.UNITS, 1) for c in v["look"]], shown=[]) for v in views[:EYES]]


def models_of(draft: Path, city: str) -> str:
    """The name the kit's models go by, which is their folder's: a show of scenes (show-xanmeer) keeps its kit's own (Xanmeer)."""
    top = draft / "Data/meshes/Argonia"
    if not top.is_dir():
        raise SystemExit(f"{top} is not there: take the kit's export first")
    there = sorted(d.name.lower() for d in top.iterdir() if d.is_dir())
    return city if city in there or len(there) != 1 else there[0]


def mended(room: Path) -> list:
    """The copy of a room that is drawn, made such as our readers take, and what is told of it: a record that does not say its
    shell goes by its folder's name, and a spot held free that has no size (a flat mark, which the kit's own reader stops at)
    is left out."""
    f = room / "room.json"
    rec = json.loads(f.read_text())
    flat = [q for q in rec.get("reserves") or [] if min(map(float, q["extent"])) <= 0.0002]
    f.write_text(json.dumps({**rec, "shell": rec.get("shell") or room.name, "reserves": [q for q in rec.get("reserves") or [] if q not in flat]}))
    return ([f"{room.name}: drawn without the spots of no size its record holds free: {', '.join(q['role'] for q in flat)}"] if flat else []) + (
        [] if rec.get("shell") else [f"{room.name}: its record does not say its `shell`: taken by its folder's name"])


def stage(city: str, models: str, place: str, kit: Path, rooms: list) -> tuple[Path, dict]:
    """The tree and the environment everything runs in: a checkout of this commit, the kit's rooms beside its models, and
    a models folder of its own in which every other folder is a link to ours."""
    top = BASE / city
    tree, derived, export = top / "tree", top / "derived", kit / "work/stills"
    if not tree.exists():
        top.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "-C", str(ROOT), "worktree", "add", "-q", "--detach", str(tree), "HEAD"], check=True)
    else:                               # its code is this commit's, not the one of the last time
        now = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
        subprocess.run(["git", "-C", str(tree), "checkout", "-q", "--force", "--detach", now], check=True)
    derived.mkdir(exist_ok=True)
    for d in DERIVED.iterdir():
        if d.name != f"argonia-{models}" and not (derived / d.name).exists():
            (derived / d.name).symlink_to(d)
    ours, theirs = tree / "out/places/bundles", [p for p in (MAIN / "out/places/bundles").iterdir() if not p.name.startswith((".", "draft.")) and (p / "bundle.json").exists()]
    ours.mkdir(parents=True, exist_ok=True)
    for p in theirs:
        if not (ours / p.name).is_symlink() and not (ours / p.name).exists():
            (ours / p.name).symlink_to(p.resolve())
    if not (ours / f"ground.{place}").exists():     # a room asks for the ground its place stands on and draws none of it: the least one serves
        grounds = [p for p in theirs if p.name.startswith("ground.")]
        (ours / f"ground.{place}").symlink_to(min(grounds, key=lambda p: sum(f.stat().st_size for f in p.rglob("*") if f.is_file())).resolve())
    draft = kit / "cities" / city / "draft"
    shutil.rmtree(export, ignore_errors=True)
    export.mkdir(parents=True)          # inside the kit's checkout: the placing run finds the kit's own code above a room's folder
    (export / "Data").symlink_to(draft / "Data")
    for n in rooms:
        shutil.copytree(draft / "rooms" / n, export / "rooms" / n)
        for told in mended(export / "rooms" / n):
            print(told)
        (export / "rooms" / n / "survey").mkdir(exist_ok=True)
        f = export / "rooms" / n / "survey/placements.json"
        if not f.exists():
            f.write_text(json.dumps(placements(export / "rooms" / n)))
        if e := eyes(kit, city, n):
            (export / "rooms" / n / "eyes.json").write_text(json.dumps(e))
    venv = Path(os.environ.get("ARGONIA_KIT", Path.home() / "codex-city-kit-builder")) / ".venv"
    if not (kit / ".venv").exists():
        (kit / ".venv").symlink_to(venv)
    src = kit / "work" / models.title() / "src"
    if not src.exists():                # the kit's room reader, which only a staged build has and which is one for every place
        src.parent.mkdir(parents=True, exist_ok=True)
        src.symlink_to(next(iter(sorted(venv.parent.glob("work/*/src/clearance.py")))).parent)
    return tree, dict(os.environ, ARGONIA_DERIVED=str(derived), ARGONIA_KIT=str(kit), ARGONIA_BUILT=str(tree / "built-store"))


TAKE = """import json, sys
from pathlib import Path
from tools.places import kit_intake as k, kit_plants
from tools.places.placing.kit_stills import fires_to_draw
export, place, city, *rooms = sys.argv[1:]
for n in rooms:                         # a plant no held one serves is left out of the drawing and said
    f = Path(export, "rooms", n, "room.json")
    rec, stay = json.loads(f.read_text()), []
    for p in rec.get("plants") or []:
        try:
            kit_plants.rows([p], place, n)
            stay.append(p)
        except SystemExit as e:
            print(f"{n}: drawn without a plant: {e}")
    fires, told = fires_to_draw(rec.get("fires") or [], place, n)
    print(*told, sep="\\n", end="\\n" if told else "")
    f.write_text(json.dumps({**rec, "plants": stay, "fires": fires}))
(k.ROOT / "newworld/places" / place).mkdir(parents=True, exist_ok=True)
(k.ROOT / "newworld/places" / place / "people.jsonl").touch()
outside = k.ROOT / "newworld/places" / place / "spaces/exterior"
outside.mkdir(parents=True, exist_ok=True)
(outside / "refs.jsonl").touch()
def take(names):
    for n, lacks in k.rooms_only(Path(export), place, names, "Skyrim.esm/WhiterunAmrensHouse", city, whole=True).items():
        print(n, "staged" + (f", without {', '.join(lacks)}" if lacks else ""))
try:
    take(rooms)
except SystemExit as e:                 # one room's record stops only that room
    print(e)
    for n in rooms:
        try:
            take([n])
        except SystemExit as e:
            print(f"{n}: not taken: {e}")
k.ensure_bundle(f"src.kit.{place}", k.ROOT / "out/places/bundles")
"""


def fires_to_draw(fires: list, place: str, room: str) -> tuple[list, list]:
    """(the room's fires as they are drawn, what is told of them). A bed too small or too great for any flame Skyrim lays is
    drawn with the nearest one; a fire no flame serves is left out. Either is the kit's to mend before the room is taken in."""
    from tools.places import kit_fires
    out, told = [], []
    for f in fires:
        why = ""
        for q in (f, *({**f, "width": w} for w in (.56, .6, 1.5))):
            try:
                kit_fires.rows([q], place, room)
            except SystemExit as e:
                why = why or str(e)
                continue
            out.append(q)
            break
        if why:
            told.append(f"{room}: drawn {'with the nearest flame' if out and out[-1].get('id') == f.get('id') else 'without a fire'}: {why}")
    return out, told


def gather(city: str, place: str, kit: Path, rooms: list, since: float = 0.0) -> list:
    """Each room's stills and what each shows, side by side in `pictures/` for a page to take: <room>-<n>.jpg and pictures.json.
    Returns the rooms with none. A still older than `since` is an earlier run's, and no picture of a room that broke in this one."""
    out, none = BASE / city / "pictures", []
    out.mkdir(exist_ok=True)
    f = out / "pictures.json"
    all_of = json.loads(f.read_text()) if f.exists() else {}
    for n in rooms:
        for old in out.glob(f"{n}-*.jpg"):
            old.unlink()
        made, named = Path.home() / ".argonia/scratch/furnish" / place / n, eyes(kit, city, n)
        all_of[n] = []
        for k, v in enumerate(named or [dict(name="in the room")] * 2, 1):
            if (still := made / f"view{k}.jpg").exists() and still.stat().st_mtime >= since:
                shutil.copy(still, out / f"{n}-{k}.jpg")
                all_of[n].append(dict(file=f"{n}-{k}.jpg", name=v["name"]))
        if not all_of[n]:
            none.append(n)
    f.write_text(json.dumps(all_of, indent=1))
    return none


def hang(city: str, place: str, names: list, said: str | None = None) -> int:
    """The stills a reader found fit, into the city's own lane of the gallery."""
    for n in names:
        _, title, note, stills = json.loads((Path.home() / ".argonia/scratch/furnish" / place / n / "still.json").read_text())
        title = re.sub(re.escape(place), city.title(), title, flags=re.I)          # the city's name: its number on the map is ours
        for s in stills:
            s = shutil.copy(s, Path(s).with_name(f"{n}-{Path(s).name}"))           # two rooms' first views are two pictures
            subprocess.run([sys.executable, str(ROOT / "tooling/gallery.py"), "add", city, s, "--title", title, "--note", said or note], check=True)
    return 0


def main(argv: list) -> int:
    of = lambda name: argv[argv.index(name) + 1] if name in argv else None
    city, place = argv[:2]
    if of("--hang"):
        return hang(city, place, of("--hang").split(","), of("--note"))
    kit = Path(of("--kit")).resolve()
    draft = kit / "cities" / city / "draft"
    rooms = of("--rooms").split(",") if of("--rooms") else sorted(p.parent.name for p in draft.glob("rooms/*/room.json"))
    refused = {n: w for n in rooms if (w := bare(draft / "rooms" / n))}
    for n, w in refused.items():
        print(f"{n}: not drawn, {w}")
    rooms = [n for n in rooms if n not in refused]
    if not rooms:
        return 1
    models = models_of(draft, city)
    tree, env = stage(city, models, place, kit, rooms)
    export = kit / "work/stills"
    py = str(Path.home() / ".argonia/venv/bin/python") if (Path.home() / ".argonia/venv/bin/python").exists() else sys.executable
    subprocess.run([py, "-c", TAKE, str(export), place, models, *rooms], cwd=tree, env=env, check=True)
    names = ",".join(rooms)
    since = time.time()
    got = subprocess.run([py, "-m", "tools.places.placing", "rooms", place, "--from", str(export / "rooms"), "--rooms", names, "--draw", names, "--held", "--again"], cwd=tree, env=env)
    none = gather(city, place, kit, rooms, since)
    for n in none:
        print(f"{n}: no picture of it was made")
    return bool(none or refused or got.returncode)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
