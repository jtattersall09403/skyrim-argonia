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
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MAIN = Path.home() / "skyrim-argonia"
BASE = Path.home() / ".argonia/scratch/kit-stills"
DERIVED = Path.home() / ".argonia/derived"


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


def placements(record: dict) -> list:
    """The pieces a room is built of, as the intake reads them, from the room's own refs."""
    return [dict(mesh=r["mesh"], type=r.get("type", "STAT"), position=r["position"], yaw=r.get("yaw", r.get("turn", 0.0)) or 0.0, scale=r.get("scale", 1.0) or 1.0, slot=r.get("slot"))
            for r in record.get("refs") or []]


def stage(city: str, place: str, kit: Path, rooms: list) -> tuple[Path, dict]:
    """The tree and the environment everything runs in: a checkout of this commit, the kit's rooms beside its models, and
    a models folder of its own in which every other folder is a link to ours."""
    top = BASE / city
    tree, derived, export = top / "tree", top / "derived", kit / "work/stills"
    if not tree.exists():
        top.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "-C", str(ROOT), "worktree", "add", "-q", "--detach", str(tree), "HEAD"], check=True)
    derived.mkdir(exist_ok=True)
    for d in DERIVED.iterdir():
        if d.name != f"argonia-{city}" and not (derived / d.name).exists():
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
        (export / "rooms" / n / "survey").mkdir(exist_ok=True)
        f = export / "rooms" / n / "survey/placements.json"
        if not f.exists():
            f.write_text(json.dumps(placements(json.loads((export / "rooms" / n / "room.json").read_text()))))
    venv = Path(os.environ.get("ARGONIA_KIT", Path.home() / "codex-city-kit-builder")) / ".venv"
    if not (kit / ".venv").exists():
        (kit / ".venv").symlink_to(venv)
    src = kit / "work" / city.title() / "src"
    if not src.exists():                # the kit's room reader, which only a staged build has and which is one for every place
        src.parent.mkdir(parents=True, exist_ok=True)
        src.symlink_to(next(iter(sorted(venv.parent.glob("work/*/src/clearance.py")))).parent)
    return tree, dict(os.environ, ARGONIA_DERIVED=str(derived), ARGONIA_KIT=str(kit), ARGONIA_BUILT=str(tree / "built-store"))


TAKE = """import sys
from pathlib import Path
from tools.places import kit_intake as k
export, place, city, *rooms = sys.argv[1:]
(k.ROOT / "newworld/places" / place).mkdir(parents=True, exist_ok=True)
(k.ROOT / "newworld/places" / place / "people.jsonl").touch()
outside = k.ROOT / "newworld/places" / place / "spaces/exterior"
outside.mkdir(parents=True, exist_ok=True)
(outside / "refs.jsonl").touch()
for n, lacks in k.rooms_only(Path(export), place, rooms, "Skyrim.esm/WhiterunAmrensHouse", city, whole=True).items():
    print(n, "staged" + (f", without {', '.join(lacks)}" if lacks else ""))
k.ensure_bundle(f"src.kit.{place}", k.ROOT / "out/places/bundles")
"""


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
    tree, env = stage(city, place, kit, rooms)
    export = kit / "work/stills"
    py = str(Path.home() / ".argonia/venv/bin/python") if (Path.home() / ".argonia/venv/bin/python").exists() else sys.executable
    subprocess.run([py, "-c", TAKE, str(export), place, city, *rooms], cwd=tree, env=env, check=True)
    names = ",".join(rooms)
    got = subprocess.run([py, "-m", "tools.places.placing", "rooms", place, "--from", str(export / "rooms"), "--rooms", names, "--draw", names, "--held"], cwd=tree, env=env)
    return got.returncode or bool(refused)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
