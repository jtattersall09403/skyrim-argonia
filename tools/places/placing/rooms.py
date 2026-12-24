"""Every room a builder handed over, placed, written into the place files, and those a reader looks at drawn:

    python -m tools.places.placing rooms <place> --from <folder of room folders> [--rooms A,B] [--again] [--write "<why>"]
                                         [--draw A,B | all] [--views 2]
                                         [--draft <the city's ProjectDraft>]   the folders are outdoor spaces (open_air.py)

The placing pass is one process for the whole city (`batch`), so a model used in forty rooms is read once; every clear room goes
into the place files as one save (`--write`), with no look opened. Drawing is a pass of its own, of the rooms named alone. A
room whose files, pieces and code are as they were at its last clear run is passed over, and one placed and not yet written is
written by the next run. What each came to is a line of `rooms.jsonl` in the run's folder, with the lines for its builder.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

from tools.places import look

from . import gives

HERE = Path(__file__).parent
GALLERY = Path.home() / ".argonia/state/gallery/furnishing"
READ = ("furnish.json", "room.json", "solids.json")
CODE = ("furnish.py", "gives.py", "hung.py", "hung.json", "shelving.py", "scene.py", "open_air.py", "proposal.py", "space.py", "validate.py", "lay.py", "table.py", "compose.py", "resting.py", "resting.json", "goods.json", "story.json", "palettes.json", "trades.json", "words.json")
SIZE = (1280, 930)       # a still less the strip of text at its foot


def stamp(folder: Path, place: str | None = None) -> str:
    """What the room's pictures follow from: its three files, what it gives the player, and the code and lists that lay it."""
    h = hashlib.sha1()
    for f in [*(folder / n for n in READ), *(HERE / n for n in CODE)]:
        h.update(f.read_bytes() if f.exists() else b"-")
    if place and (own := gives.of(place, folder.name)):
        h.update(json.dumps(own, sort_keys=True).encode())
    return h.hexdigest()[:16]


def due(folders: list, last: dict, again: bool = False, place: str | None = None) -> list:
    """The rooms to do: never done, changed since, or not clear the last time."""
    return [f for f in folders if again or last.get(f.name, {}).get("stamp") != stamp(f, place) or last[f.name].get("verdict") != "clear"]


def counted(shot: dict, loose: list) -> dict:
    """What a view shows: furniture and stores, and the loose things on and about them."""
    n = len(set(shot["shown"]) & set(loose))
    return dict(pieces=len(shot["shown"]) - n, loose=n)


def caption(place: str, record: dict, room: str, seen: list) -> tuple:
    """What a picture says of itself: the room, and how much of what stands in it each view shows, counted from the camera
    against the drawn room. The builder's own words of what the room is are not a claim about the picture."""
    many = "; ".join(f"view {k + 1} shows {s['pieces']} pieces of furniture and stores and {s['loose']} loose things" for k, s in enumerate(seen))
    return f"{record.get('title') or room}, {place.capitalize()}", f"{many[:1].upper()}{many[1:]}."


def _look(place: str, *args: str) -> str:
    r = subprocess.run([sys.executable, "-m", "tools.places", "look", place, *args], capture_output=True, text=True)
    return r.stdout + r.stderr


def not_real(said: str) -> list:
    """What a still shows that is no real piece: the models the look drew as its striped stand-ins, by its own census."""
    try:
        census = json.JSONDecoder().raw_decode(said, said.index("{"))[0].get("census") or {}      # what the look says on starting comes after it
    except ValueError:
        return ["the look gave no account of what it drew"]
    return [f"{f['model'].split('/')[-1]}: {f.get('why')}" for f in census.get("failed") or []] or \
        ([f"{census['stand_in']} pieces"] if census.get("stand_in") else [])


def shoot(place: str, room: str | None, shot: dict, to: Path, again: bool = True) -> tuple[Path | None, list]:
    """(the still, the pieces in it that are not drawn from their real models). A still with one is no still."""
    from PIL import Image
    to.unlink(missing_ok=True)
    spec = ":".join(",".join(str(v) for v in shot[k]) for k in ("eye", "to"))
    said = _look(place, *(("in", room, "view", spec, "--plain", "--lit") if room else ("view", spec, "--plain", "--clear")))
    src = next((w.strip('",') for w in said.split() if w.strip('",').endswith((".png", ".jpg"))), None)
    if src is None and again:                # the look was stopped under it (the machine short of memory): it starts anew when asked
        return shoot(place, room, shot, to, again=False)
    if src is None:
        to.with_suffix(".txt").write_text(said)
        return None, ["no still was made"]
    if lost := not_real(said):
        return None, lost
    Image.open(src).convert("RGB").resize((1280, 960)).crop((0, 0, *SIZE)).save(to, quality=86)
    return to, []


def show(name: str, title: str, note: str, stills: list) -> None:
    subprocess.run([sys.executable, str(GALLERY / "add.py"), name, title, note, *map(str, stills)], check=True)


def _of(argv: list, name: str, other=None):
    return argv[argv.index(name) + 1] if name in argv else other


FULL = 1.5e6        # KB: what one process may hold of a city's models before the next goes on with the rest


def batch(argv: list) -> int:
    """The placing pass, one process for a whole city: a model's triangles are read once for all its rooms. Says `@@ <room>`
    as each is done; a room that breaks says why and the rest go on. `--eyes A,B`: rooms whose views are found too."""
    import resource
    import traceback
    place, src, base = argv[0], Path(_of(argv, "--from")), Path(_of(argv, "--base"))
    draft, eyes = _of(argv, "--draft"), set((_of(argv, "--eyes") or "").split(","))
    for room in _of(argv, "--rooms").split(","):
        t0, out = time.time(), base / room
        if (out / "taken.json").exists():       # done before this process was stopped and started again
            print(f"@@ {room} 0.0", flush=True)
            continue
        try:
            if draft:
                from . import open_air
                open_air.take(place, room, src / room, Path(draft), out, eyes=room in eyes)
            else:
                from . import furnish
                furnish.take(place, room, src / room, out, sheet=False, eyes=room in eyes)
        except (Exception, SystemExit):  # noqa: BLE001 - one room's fault is its builder's to read, not the city's
            (out / "broke.txt").parent.mkdir(parents=True, exist_ok=True)
            (out / "broke.txt").write_text(traceback.format_exc()[-1500:])
        print(f"@@ {room} {time.time() - t0:.1f}", flush=True)
        if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss > FULL:
            break
    return 0


def place_all(place: str, src: Path, base: Path, names: list, eyes: set, draft: str | None):
    """(room, seconds) of each room as it is done, from as many processes one after another as the machine's memory wants."""
    left = list(names)
    while left:
        went = len(left)
        run = subprocess.Popen([sys.executable, "-m", "tools.places.placing", "batch", place, "--from", str(src), "--base", str(base), "--rooms", ",".join(left),
                                "--eyes", ",".join(eyes), *(["--draft", draft] if draft else [])], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        said = []
        for line in run.stdout:
            said.append(line)
            if line.startswith("@@ "):
                _, room, took = line.split()
                if room not in left:
                    continue
                left.remove(room)
                yield room, float(took), ""
        run.wait()
        if len(left) == went:       # it did not start, or the first room took the whole process with it
            yield left.pop(0), 0.0, "".join(said)[-600:]


def write(place: str, base: Path, rooms: list, why: str) -> dict:
    """What each room's run came to put into the committed place files as one save, a stroke a room; no look is opened for it."""
    from tools.places.look import verbs
    strokes = [s for r in rooms if (s := json.loads((base / r / "ops.json").read_text()))]
    return verbs.write_agent_save(place, strokes, why) if strokes else {}


def best_of(shots: list, n: int) -> list:
    """The views that show the most between them: the fullest, then the one with the most the others missed. One that shows
    nothing placed is never taken; where things are sold one of them is a buyer's."""
    out, seen = [], set()
    left = [q for q in shots if q["shown"]]
    while left and len(out) < n:
        q = max([p for p in left if p.get("sells") and not out] or left, key=lambda q: (len(set(q["shown"]) - seen), len(q["shown"])))
        left.remove(q)
        if any(q["eye"] == p["eye"] and q["to"] == p["to"] for p in out):
            continue
        out.append(q)
        seen |= set(q["shown"])
    return sorted(out, key=shots.index)         # a great room is seen from its door first


def picture_of(place: str, room: str, folder: Path, out: Path, draft, views: int) -> dict:
    got = json.loads((out / "taken.json").read_text())
    record = json.loads((folder / "room.json").read_text())
    shots = best_of(got["shots"], views)
    if not shots:                   # a picture with nothing of the room in it says nothing of it
        return dict(stills=[], undrawn=["no view of it shows anything that was placed"])
    shot = [shoot(place, None if draft else room, s, out / f"view{k + 1}.jpg") for k, s in enumerate(shots)]
    stills, undrawn = [p for p, _ in shot], sorted({w for _, lost in shot for w in lost})
    if stills and all(stills):
        show(f"{place}-{room}", *caption(place, record, room, [counted(s, got["loose"]) for s in shots]), stills)
    return dict(stills=[str(p) for p in stills if p], undrawn=undrawn)


def main(argv: list) -> int:
    place, src = argv[0], Path(_of(argv, "--from"))
    only, draft, why, draw = _of(argv, "--rooms"), _of(argv, "--draft"), _of(argv, "--write"), _of(argv, "--draw", "")
    base = Path.home() / ".argonia/scratch/furnish" / place / ("outdoors" if draft else "")
    base.mkdir(parents=True, exist_ok=True)
    log = base / "rooms.jsonl"
    last = {r["room"]: r for r in map(json.loads, log.read_text().splitlines())} if log.exists() else {}
    names = only.split(",") if only else sorted(p.name for p in src.iterdir() if (p / "furnish.json").exists())
    seen = set(names if draw == "all" else draw.split(",") if draw else ())

    def has_eyes(n):
        f = base / n / "taken.json"
        return f.exists() and bool(json.loads(f.read_text()).get("shots"))
    todo = [f.name for f in due([src / n for n in names], last, "--again" in argv, None if draft else place)]
    todo += [n for n in names if n in seen and n not in todo and not has_eyes(n)]
    print(f"{place}: {len(todo)} of {len(names)} rooms to place, {len(seen)} to draw", flush=True)
    seals = {n: stamp(src / n, None if draft else place) for n in todo}
    for n in todo:
        for old in ("taken.json", "ops.json", "broke.txt"):         # a run that breaks leaves nothing of the last one to be taken for its own
            (base / n / old).unlink(missing_ok=True)

    from tools.places.look.daemon import load_session
    if todo and load_session(place)["strokes"]:         # strokes an old run left open would stand in every room
        _look(place, "reset")

    def keep(row):
        last[row["room"]] = row
        with log.open("a") as h:
            h.write(json.dumps(row) + "\n")
    for room, took, said in place_all(place, src, base, todo, seen, draft):
        out = base / room
        got = json.loads((out / "taken.json").read_text()) if (out / "taken.json").exists() else None
        row = dict(room=room, stamp=seals[room], verdict=got["verdict"] if got else "broke", seconds=round(took, 1), written=False)
        if got is None:
            row["said"] = said or ((out / "broke.txt").read_text()[-600:] if (out / "broke.txt").exists() else "")
        else:
            row.update(back=got["back"], owed=got["owed"], walking=got["walking"], goods=got["goods_said"], counts=got["counts"], fullness=got.get("fullness"), loose=len(got["loose"]))
        keep(row)
        print(f"{room}: {row['verdict']}, {row['seconds']} s{', owed ' + ', '.join(row['owed']) if row.get('owed') else ''}" + "".join(f"\n  {i}: {w}" for i, w in (row.get("back") or {}).items())
              + "".join(f"\n  {w}" for w in [*(row.get("walking") or []), *(row.get("goods") or [])]) + (f"\n  {row['said']}" if "said" in row else ""), flush=True)
    clear = [n for n in names if last.get(n, {}).get("verdict") == "clear"]
    owed = [n for n in clear if not last[n].get("written", True) and (base / n / "ops.json").exists()]
    if why and owed:
        got = write(place, base, owed, why)
        for n in owed:
            keep(dict(last[n], written=True))
        from ..stock import fill
        from . import loose
        loose.level(place)               # what was laid down and is worth taking has its stock row, or the build takes it away
        fill.level(place, base)          # and each container has in it what its builder said
        print(f"written: {len(owed)} rooms, {got.get('ops', 0)} strokes, {got.get('save')}" + (f"; left for the owner {got['left_for_owner']}" if got.get("left_for_owner") else ""), flush=True)
    drawn = [n for n in clear if n in seen]
    if drawn:
        opened = not look._alive()
        _look(place, "reset")            # a session with an old run's strokes in it would strip the new one
        for n in drawn:
            t0 = time.time()
            if not why and not last[n].get("written", True) and (base / n / "ops.json").exists():
                _look(place, *(() if draft else ("in", n)), "op", str(base / n / "ops.json"))
            got = picture_of(place, n, src / n, base / n, draft, int(_of(argv, "--views", 2)))
            print(f"{n}: {len(got['stills'])} stills, {time.time() - t0:.1f} s" + "".join(f"\n  no picture: {w}" for w in got["undrawn"]), flush=True)
        if opened:                       # the look this run opened goes with it, its browser too
            look.kill_daemon()
    return 0 if len(clear) == len(names) else 1
