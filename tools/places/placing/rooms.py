"""Every room a builder handed over, placed, written into the place files, and those a reader looks at drawn:

    python -m tools.places.placing rooms <place> --from <folder of room folders> [--rooms A,B] [--again] [--write "<why>"]
                                         [--draw A,B | all] [--views 2]
                                         [--draft <the city's ProjectDraft>]   the folders are outdoor spaces (open_air.py)
    python -m tools.places.placing carried <place> [--from <folder of lists>] [the same options]     rooms with no builder (carried.py)

The placing pass is one process for the whole city (`batch`), so a model used in forty rooms is read once; every clear room goes
into the place files as one save (`--write`), with no look opened. Drawing is a pass of its own, of the rooms named alone. A
room that is furnished stays as it is: a run with no `--rooms` places those never furnished, and `--rooms` says which others are to be
changed. One asked for is placed when its own list has changed since it was placed, and with `--again` whatever its list; one placed
and not yet written is written by the next run as it was placed. What each came to is a line of `rooms.jsonl` in the run's folder,
with the lines for its builder.
"""
from __future__ import annotations

import contextlib
import ctypes
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from tools.places import look

from . import enough, gives, roomkey

HERE = Path(__file__).parent
GALLERY = Path.home() / ".argonia/state/gallery/furnishing"
READ = ("furnish.json", "room.json", "solids.json")
SIZE = (1280, 930)       # a still less the strip of text at its foot


def stamp(folder: Path, place: str | None = None) -> str:
    """The room's own list as it was placed: its builder's three files and what the place's record has it give the player."""
    h = hashlib.sha1()
    for f in (folder / n for n in READ):
        said = f.read_bytes() if f.exists() else b"-"
        if f.name == "room.json" and said.startswith(b"{"):         # what the shell cost to make, and what it gives (told by the place's own record), place nothing
            said = json.dumps({k: v for k, v in json.loads(said).items() if k not in ("cost", "gives")}, sort_keys=True).encode()
        h.update(said)
    if place and (own := gives.of(place, folder.name)):
        h.update(json.dumps(own, sort_keys=True).encode())
    return h.hexdigest()[:16]


def carried_stamp(f: Path) -> str:
    """The same of a room of no builder's."""
    return hashlib.sha1(f.read_bytes()).hexdigest()[:16]


def due(names: list, last: dict, seals: dict, named: bool = False, again: bool = False, place: str | None = None, base: Path | None = None, stood: set | frozenset = frozenset()) -> list:
    """The rooms to place. `stood`: those furnished already, passed over unless the run was asked for them (`named`). One asked for, or
    never furnished, is placed when its list is not the one it was placed from (`seals`), when its run broke off or no longer stands
    as it was worked out, and whenever `again` says so. The same list that was sent back is sent back again, so it waits for a change."""
    def same(n):
        row = last.get(n)
        if row is None or row.get("verdict") == "broke" or base and place and not roomkey.stands(place, n, row, base / n):
            return False
        return str(row.get("stamp")).split(".")[0] == seals[n]
    return [n for n in names if (named or n not in stood) and (again or not same(n))]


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


FULL = 1.2e6        # KB: what one process may hold of a city's models before the next goes on with the rest


def forget() -> int:
    """What was read of the room just done is let go (the city's models stay); how much is still held, KB, swapped or not."""
    import gc
    for name, of in (("tools.places.placing.scene", "_LOOK"), ("tools.places.use_space", "_FLOOR"), ("tools.places.shape", "_POSED"), ("tools.places.shape", "_SORTED"), ("tools.places.interiors", "_SHELLS"), ("tools.places.placing.clash", "MET")):
        if name in sys.modules:
            getattr(sys.modules[name], of).clear()
    if (m := sys.modules.get("tools.places.look.geom")) is not None:
        m._in_world.cache_clear()
    if (m := sys.modules.get("tools.places.shape")) is not None:
        getattr(m.posed, "just", {}).clear()
    if (m := sys.modules.get("tools.places.use_space")) is not None and hasattr(m._others, "last"):
        m._others.last[:] = None, None, 0, []
    gc.collect()
    with contextlib.suppress(OSError, AttributeError):      # what was freed goes back to the machine: a quarter of a gigabyte a room
        ctypes.CDLL(None).malloc_trim(0)
    said = dict(q.split(":", 1) for q in Path("/proc/self/status").read_text().splitlines() if ":" in q)
    return sum(int(said.get(k, "0").split()[0]) for k in ("VmRSS", "VmSwap"))


def batch(argv: list) -> int:
    """The placing pass, one process for a whole city: a model's triangles are read once for all its rooms. Says `@@ <room>`
    as each is done; a room that breaks says why and the rest go on. `--eyes A,B`: rooms whose views are found too."""
    import faulthandler
    import traceback

    from tools.places import cold
    faulthandler.enable(sys.__stdout__, all_threads=False)      # a crash inside a library says the line it was called from, and the room's row says it on
    cold.using()
    from .quicker import look_kept
    look_kept()
    place, src, base = argv[0], Path(_of(argv, "--from")), Path(_of(argv, "--base"))
    draft, theirs, eyes = _of(argv, "--draft"), "--carried" in argv, set((_of(argv, "--eyes") or "").split(","))
    for room in _of(argv, "--rooms").split(","):
        t0, out = time.time(), base / room
        if (out / "taken.json").exists():       # done before this process was stopped and started again
            print(f"@@ {room} 0.0", flush=True)
            continue
        try:
            if draft:
                from . import open_air
                open_air.take(place, room, src / room, Path(draft), out, eyes=room in eyes)
            elif theirs:
                from . import carried
                carried.take(place, room, json.loads((src / f"{room}.json").read_text()), out)
            else:
                from . import furnish
                furnish.take(place, room, src / room, out, sheet=False, eyes=room in eyes)
        except (Exception, SystemExit):  # noqa: BLE001 - one room's fault is its builder's to read, not the city's
            (out / "broke.txt").parent.mkdir(parents=True, exist_ok=True)
            (out / "broke.txt").write_text(traceback.format_exc()[-1500:])
        print(f"@@ {room} {time.time() - t0:.1f}", flush=True)
        if forget() > FULL:
            break
    return 0


GREAT = 600.0       # m2 of floor: a palace takes over twice the memory of a house, and is measured and let in as a kind of its own


def great(folder: Path) -> bool:
    f = folder / "room.json"
    return f.exists() and sum(float(r.get("area") or 0) for r in json.loads(f.read_text()).get("rooms") or [] if isinstance(r, dict)) > GREAT


def place_all(place: str, src: Path, base: Path, names: list, eyes: set, draft: str | None, at_once: int = 1, theirs: bool = False):
    """(room, seconds, what was said) of each room as it is done, from `at_once` processes, each let in by the machine's one
    admission (as `placing batch` starts) and followed by another when it has read as many models as it may hold."""
    import queue
    import threading
    done: queue.Queue = queue.Queue()

    def share(left, *words):
        while left:
            went = len(left)
            run = subprocess.Popen([sys.executable, "-m", "tools.places.placing", "batch", place, *words, "--from", str(src), "--base", str(base), "--rooms", ",".join(left),
                                    "--eyes", ",".join(eyes), *(["--draft", draft] if draft else []), *(["--carried"] if theirs else [])], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            said = []
            for line in run.stdout:
                said.append(line)
                if line.startswith("@@ "):
                    _, room, took = line.split()
                    if room in left:
                        left.remove(room)
                        done.put((room, float(took), ""))
            run.wait()
            if len(left) == went:       # it did not start, or the first room took the whole process with it
                done.put((left.pop(0), 0.0, "".join(said)[-1500:]))
    large = [n for n in names if great(src / n)]
    small = [n for n in names if n not in large]
    for k in range(at_once):
        if small[k::at_once]:
            threading.Thread(target=share, args=(small[k::at_once],), daemon=True).start()
    if large:
        threading.Thread(target=share, args=(large, "--great"), daemon=True).start()
    for _ in names:
        yield done.get()


def made_for(src: Path, names: list) -> None:
    """The pieces the city's own session made for these rooms, taken in before any room is placed: each new one gets its key
    here, once, so that rooms placed side by side never give two pieces one key."""
    from tools.places.ware import made

    from .furnish import kit_put
    if not names:
        return
    table = kit_put(src / names[0]).table()["pieces"]
    used = {r.get("piece") for n in names for r in json.loads((src / n / "furnish.json").read_text())["things"]}
    root = next((q for q in src.resolve().parents if (q / made.CURE).exists()), None)
    made.take_in({w: table[w] for w in used if w in table and made.of(table[w]["form"])}, kit=root)


PART = 1000         # strokes' rows in one save: the repository takes no file over 1 MB


def write(place: str, base: Path, rooms: list, why: str) -> dict:
    """What each room's run came to put into the committed place files, a stroke a room, in saves of about PART rows; no look is
    opened for it. A room lies whole in one save."""
    from tools.places.look import verbs
    parts: list = [[]]
    for s in (json.loads((base / r / "ops.json").read_text()) for r in rooms):
        if parts[-1] and sum(map(len, parts[-1])) + len(s) > PART:
            parts.append([])
        if s:
            parts[-1].append(s)
    got: dict = {}
    for p in filter(None, parts):
        one = verbs.write_agent_save(place, p, why)
        got = dict(save=" ".join(filter(None, (got.get("save"), one["save"]))), ops=got.get("ops", 0) + one["ops"], left_for_owner=[*got.get("left_for_owner", ()), *one["left_for_owner"]])
    return got


def emptier(place: str, base: Path, room: str) -> str:
    """What a run would lose against the room as it stands (density): a room at the mark, or fuller than the run's, is never written over by it."""
    f = base / room / "taken.json"
    was, got = enough._read(place).get(room) or {}, json.loads(f.read_text()) if f.exists() else {}
    if not (was.get("floor_m2") and got.get("much") and got.get("like")):
        return ""
    want = enough.counts(got["like"], was["floor_m2"], was["wall_m"])

    def full(r):
        return min(1.0, (1 - r["floor_bare"]) * r["floor_m2"] / max(want["covered"], 0.1)) + min(1.0, r["wall_used"] * r["wall_m"] / max(want["walls"], 0.1))
    a, b = full(was), full(got["much"])
    return f"it stands at {a / 2:.0%} of Skyrim's middle and this run brings it to {b / 2:.0%}" if b < a - 0.04 else ""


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


def picture_of(place: str, room: str, folder: Path, out: Path, draft, views: int, held: bool = False) -> dict:
    got = json.loads((out / "taken.json").read_text())
    record = json.loads((folder / "room.json").read_text())
    asked_for = folder / "eyes.json"        # the kit's own views of the room, in its order (kit_stills.py)
    shots = json.loads(asked_for.read_text()) if held and asked_for.exists() else best_of(got["shots"], views)
    if not shots:                   # a picture with nothing of the room in it says nothing of it
        return dict(stills=[], undrawn=["no view of it shows anything that was placed"])
    shot = [shoot(place, None if draft else room, s, out / f"view{k + 1}.jpg") for k, s in enumerate(shots)]
    stills, undrawn = [p for p, _ in shot], sorted({w for _, lost in shot for w in lost})
    if stills and all(stills):
        said = [f"{place}-{room}", *caption(place, record, room, [counted(s, got["loose"]) for s in shots]), [str(p) for p in stills]]
        (out / "still.json").write_text(json.dumps(said))
        if not held:
            show(*said)
    return dict(stills=[str(p) for p in stills if p], undrawn=undrawn)


def main(argv: list) -> int:
    if "--hang" in argv:             # stills drawn with --held and since read by a reader go up
        for n in _of(argv, "--hang").split(","):
            show(*json.loads((Path.home() / ".argonia/scratch/furnish" / argv[0] / n / "still.json").read_text()))
        return 0
    from . import carried
    theirs = "--carried" in argv        # no builder's folders but lists of our own, a file a room
    place, src = argv[0], Path(_of(argv, "--from") or carried.LISTS / argv[0])
    only, draft, why, draw = _of(argv, "--rooms"), _of(argv, "--draft"), _of(argv, "--write"), _of(argv, "--draw", "")
    base = Path(_of(argv, "--base") or Path.home() / ".argonia/scratch/furnish" / place) / ("outdoors" if draft else "")
    base.mkdir(parents=True, exist_ok=True)
    log = base / "rooms.jsonl"
    last = {r["room"]: r for r in map(json.loads, log.read_text().splitlines())} if log.exists() else {}
    names = only.split(",") if only else sorted(carried.lists(place, src)) if theirs else sorted(p.name for p in src.iterdir() if (p / "furnish.json").exists())
    seen = set(names if draw == "all" else draw.split(",") if draw else ())

    def has_eyes(n):
        f = base / n / "taken.json"
        return f.exists() and bool(json.loads(f.read_text()).get("shots"))
    of = None if draft or theirs else place
    seals = {n: carried_stamp(src / f"{n}.json") if theirs else stamp(src / n, of) for n in names}
    from . import asked
    if said := _of(argv, "--things"):
        os.environ[asked.THINGS] = said
    edit = asked.things()
    stood = asked.dressed(place) if draft else asked.furnished(place)
    passed = [n for n in names if n in stood and n not in seen and not only]
    names = [n for n in names if n not in passed]
    if not_so := asked.takes_whole(names, stood, why, (_of(argv, "--first") or "").split(",")) if only else []:
        print(f"{place}: {', '.join(not_so)}: furnished already, and {asked.NOT_HIS}", flush=True)
        return 1
    todo = names if edit else due(names, last, seals, bool(only), "--again" in argv, of, base, stood)
    if passed:
        print(f"{place}: {len(passed)} furnished rooms stay as they are; `--rooms` changes those it names", flush=True)
    todo += [n for n in names if n in seen and n not in todo and not has_eyes(n)]
    print(f"{place}: {len(todo)} of {len(names)} rooms to place, {len(seen)} to draw", flush=True)
    thin = {}
    if not draft and edit and not theirs:
        thin = enough.unknown(src, todo)
        todo = [n for n in todo if n not in thin]
        made_for(src, todo)
        for n, w in thin.items():
            print(f"{n}: not placed, its list is to be mended first\n" + "\n".join(f"  {q}" for q in w), flush=True)
    elif not draft and not edit:           # a list that cannot fill its room is its author's to add to now, not after a run has shown it
        ask = [n for n in todo if not enough.at_mark(base / n)]
        thin = carried.unready(place, {n: d for n, d in carried.lists(place, src).items() if n in ask}) if theirs else {**({} if "--as-written" in argv else enough.of(place, src, ask)), **enough.unknown(src, todo)}       # the run's own second placing: its list was read before the first
        for n, w in thin.items():
            print(f"{n}: not placed, its list is to be mended first\n" + "\n".join(f"  {q}" for q in w), flush=True)
        todo = [n for n in todo if n not in thin]
        if not theirs:
            made_for(src, todo)
    for n in todo:
        for old in ("taken.json", "ops.json", "short.json", "broke.txt"):         # a run that breaks leaves nothing of the last one to be taken for its own
            (base / n / old).unlink(missing_ok=True)

    from tools.places.look.daemon import load_session
    if todo and load_session(place)["strokes"]:         # strokes an old run left open would stand in every room
        _look(place, "reset")

    def keep(row):
        last[row["room"]] = row
        with log.open("a") as h:
            h.write(json.dumps(row) + "\n")

    def say(row):
        print(f"{row['room']}: {row['verdict']}, {row['seconds']} s{', owed ' + ', '.join(row['owed']) if row.get('owed') else ''}" + (f"\n  STOPPED BY {', '.join(row['stops'])}: cure that, and the room is written; what else is told is left out" if row.get("stops") else "") + "".join(f"\n  {i}: {w}" for i, w in (row.get("back") or {}).items())
              + "".join(f"\n  {w}" for w in [*(row.get("walking") or []), *(row.get("goods") or [])]) + (f"\n  {row['said']}" if "said" in row else "")
              + (f"\n  SHORT of Skyrim's rooms of its kind ({row.get('like')}): add {row['short']}, all of it now, in place of what is told above as left out" if row.get("short") else "")
              + (f"\n  BARE, its builder's to furnish further: barer than all but the barest tenth of Skyrim's rooms of its kind ({row.get('like')}): {'; '.join(row['thin'])}" if row.get("thin") else ""), flush=True)
    for n in names:
        if n not in todo and n not in thin and n in last and (last[n].get("verdict") != "clear" or last[n].get("short")):
            print("as it was, its list being the same (`--again` places it whatever its list):", flush=True)
            say(last[n])
    for room, took, said in place_all(place, src, base, todo, seen if "--draw" in argv else set(), draft, int(_of(argv, "--at-once", 1)), theirs):
        out = base / room
        got = json.loads((out / "taken.json").read_text()) if (out / "taken.json").exists() else None
        row = dict(room=room, stamp=seals[room], verdict=got["verdict"] if got else "broke", seconds=round(took, 1), written=False)
        if got is None:
            row["said"] = said or ((out / "broke.txt").read_text()[-600:] if (out / "broke.txt").exists() else "")
        else:
            row.update(short=enough.short(got["much"], got["like"]) if got.get("much") and got.get("like") else "", thin=got.get("thin") or [], under=got.get("under") or [], back=got["back"], stops=got.get("stops") or [], owed=got["owed"], walking=got["walking"], goods=got["goods_said"], counts=got["counts"], fullness=got.get("fullness"), loose=len(got["loose"]))
        keep(row)
        if of:
            out.mkdir(exist_ok=True)
            (out / "laid.json").write_text(json.dumps(roomkey.laid(place, room)))
        say(row)
    clear = [n for n in names if last.get(n, {}).get("verdict") == "clear"]
    poorer: list = []
    owed = [n for n in clear if (only or n not in stood) and not last[n].get("written", True) and (base / n / "ops.json").exists()]
    if why and "--again" not in argv and not edit:
        for n, w in ((n, emptier(place, base, n)) for n in list(owed)):
            if w:
                owed.remove(n)
                poorer.append(n)
                print(f"{n}: not written: {w}; add to its list, or --again to write it so", flush=True)
    for n in list(owed) if why else ():
        from . import meshed
        his = src / n / "furnish.json"
        shut = meshed.opened(place, n, base / n, {r["id"] for r in json.loads(his.read_text())["things"] if r.get("must")} if his.exists() else set())
        for i, w in (shut.get("moved") or {}).items():
            print(f"{n}: {i}: {w}", flush=True)
        if shut["left"]:
            print(f"{n}: " + "\n  ".join(f"{i}: {w}" for i, w in shut["left"].items()), flush=True)
            keep(dict(last[n], back={**last[n]["back"], **shut["left"]}, thinned=True))
        if shut["kept_out"]:
            owed.remove(n)
            clear.remove(n)
            keep(dict(last[n], verdict="to mend", stops=shut["by"]))
            print(f"{n}: not written: {len(shut['kept_out'])} beds or seats no way in reaches: what must stand shuts them off, one of {', '.join(shut['by'])}: give it another wall", flush=True)
    if why and owed:
        with asked.alone(place, owed, owed if draft else (), ids=(lambda: asked.laid(base, owed)) if edit else None):
            got = write(place, base, owed, why)
            for n in owed:
                keep(dict(last[n], written=True))
                if of:
                    (base / n / "laid.json").write_text(json.dumps(roomkey.laid(place, n)))
            from ..stock import fill
            from . import booked, loose
            booked.level(place, owed)        # no board of a book case left bare
            loose.level(place)               # what was laid down and is worth taking has its stock row, or the build takes it away
            fill.level(place, base)          # and each container has in it what its builder said
        for n in (q for q in owed if not last[q].get("thinned")) if not got.get("left_for_owner") else ():       # the figures its run measured stand for exactly these rows: `count` reads no room again
            keep(dict(last[n], rows=roomkey.rows(place, n)))
        print(f"written: {len(owed)} rooms, {got.get('ops', 0)} strokes, {got.get('save')}" + (f"; left for the owner {got['left_for_owner']}" if got.get("left_for_owner") else ""), flush=True)
    short = [n for n in names if n not in clear and "--held" in argv and (base / n / "short.json").exists()]      # drawn as far as it stands, and written nowhere
    drawn = [n for n in names if n in seen and (n in clear or n in short)]
    if drawn:
        opened = not look._alive()
        _look(place, "reset")            # a session with an old run's strokes in it would strip the new one
        for n in drawn:
            t0 = time.time()
            ops = base / n / ("short.json" if n in short else "ops.json")
            if not why and not last[n].get("written", True) and ops.exists():
                _look(place, *(() if draft else ("in", n)), "op", str(ops))
            got = picture_of(place, n, src / n, base / n, draft, int(_of(argv, "--views", 2)), "--held" in argv)
            print(f"{n}: {len(got['stills'])} stills, {time.time() - t0:.1f} s" + "".join(f"\n  no picture: {w}" for w in got["undrawn"]), flush=True)
        if opened:                       # the look this run opened goes with it, its browser too
            look.kill_daemon()
    return 0 if len(clear) == len(names) and not thin and not poorer and (edit or not any(last[n].get("thin") for n in clear)) else 1
