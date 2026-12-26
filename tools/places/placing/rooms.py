"""Every room a builder handed over, placed, written into the place files, and those a reader looks at drawn:

    python -m tools.places.placing rooms <place> --from <folder of room folders> [--rooms A,B] [--again] [--write "<why>"]
                                         [--draw A,B | all] [--views 2]
                                         [--draft <the city's ProjectDraft>]   the folders are outdoor spaces (open_air.py)
    python -m tools.places.placing carried <place> [--from <folder of lists>] [the same options]     rooms with no builder (carried.py)

The placing pass is one process for the whole city (`batch`), so a model used in forty rooms is read once; every clear room goes
into the place files as one save (`--write`), with no look opened. Drawing is a pass of its own, of the rooms named alone. A
room is placed again only when something it is laid by has changed: its builder's files, its shell, who lives there, what else
stands in it, or the code (roomkey.py). Any other is passed over, whatever the run is asked, and what it came to is said again;
one placed and not yet written is written by the next run as it was placed. `--keep` passes over a room only the code has
changed for; `--again` takes that back. What each came to is a line of `rooms.jsonl` in the run's folder, with the lines for its builder.
"""
from __future__ import annotations

import contextlib
import ctypes
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

from tools.places import look

from . import enough, gives, roomkey

HERE = Path(__file__).parent
GALLERY = Path.home() / ".argonia/state/gallery/furnishing"
READ = ("furnish.json", "room.json", "solids.json")
CODE = ("furnish.py", "gives.py", "hung.py", "hung.json", "shelving.py", "scene.py", "open_air.py", "proposal.py", "space.py", "validate.py", "lay.py", "table.py", "compose.py", "resting.py", "resting.json", "goods.json", "story.json", "palettes.json", "trades.json", "words.json", "words_dressing.json")
SIZE = (1280, 930)       # a still less the strip of text at its foot


def _code(f: Path) -> bytes:
    """A file of the code as the rooms' stamps read it. One changed only in what it costs, which lays every room as it did,
    answers as the version before it (as_before.json: {file: [its git blob now, the blob it lays rooms like]}), so no city
    is placed again for it; the next change to the file ends that."""
    said = f.read_bytes() if f.exists() else b"-"
    now, was = json.loads((HERE / "as_before.json").read_text()).get(f.name, (None, None))
    if now and hashlib.sha1(b"blob %d\0" % len(said) + said).hexdigest() == now:
        got = subprocess.run(["git", "-C", str(HERE), "cat-file", "blob", was], capture_output=True)
        return got.stdout if got.returncode == 0 else said
    return said


def stamp(folder: Path, place: str | None = None) -> str:
    """What the room as placed follows from: its builder's three files and what it gives the player; the code and lists that lay it;
    and, of a room of the place, all else it is laid by (roomkey.round_about)."""
    h, code = hashlib.sha1(), hashlib.sha1()
    for q, of in ((h, [folder / n for n in READ]), (code, [HERE / n for n in CODE])):
        for f in of:
            said = _code(f) if q is code else f.read_bytes() if f.exists() else b"-"
            if f.name == "room.json" and said.startswith(b"{"):         # what the shell cost to make, and what it gives (told by the place's own record), place nothing
                said = json.dumps({k: v for k, v in json.loads(said).items() if k not in ("cost", "gives")}, sort_keys=True).encode()
            q.update(said)
    if place and (own := gives.of(place, folder.name)):
        h.update(json.dumps(own, sort_keys=True).encode())
    return f"{h.hexdigest()[:16]}.{code.hexdigest()[:8]}" + (f".{roomkey.round_about(place, folder)}" if place else "")


def carried_stamp(f: Path) -> str:
    """The same of a room of no builder's: its list, and the code and tables that lay it."""
    code = hashlib.sha1(b"".join(_code(HERE / n) for n in (*CODE, "carried.py", "stands.py")))
    return f"{hashlib.sha1(f.read_bytes()).hexdigest()[:16]}.{code.hexdigest()[:8]}"


def stale(row: dict | None, now: str, keep: bool = False) -> bool:
    """Whether a room is to be placed: never clear, or not from what is there now. `keep`: a change of the code alone is none."""
    was = str((row or {}).get("stamp"))
    return not row or row.get("verdict") != "clear" or (was.split(".")[0] != now.split(".")[0] if keep else was != now)


def due(folders: list, last: dict, again: bool = False, place: str | None = None, keep: bool = False, base: Path | None = None, now: dict | None = None) -> list:
    """The rooms to do: never done, changed since, broken off the last time, or no longer standing as they were written. The same
    room laid by the same code comes out the same, sent back or clear, so it is not done again (outdoors, where not all a space
    follows from is told, `again` does it). `keep`: only one whose own files or gifts changed, or that was sent back by the code
    as it was. `now`: the stamps, where they are worked out already."""
    def same(f):
        row = last.get(f.name)
        if row is None or row.get("verdict") == "broke" or base and place and not roomkey.stands(place, f.name, row, base / f.name):
            return False
        a, b = str(row.get("stamp")).split("."), (now or {}).get(f.name, None) or stamp(f, place)
        b = b.split(".")
        if a == b and place:
            return True
        clear = row.get("verdict") == "clear"
        if keep and not (again and place):
            return clear and a[0] == b[0]
        return clear and a == b[:len(a)]        # a stamp from before the rest was told is good for what it says
    return [f for f in folders if again and not place or not same(f)]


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
    admission (heavy) and followed by another when it has read as many models as it may hold."""
    import queue
    import threading
    done: queue.Queue = queue.Queue()
    heavy = Path.home() / ".argonia/bin/heavy"

    def share(left, *words):
        while left:
            went = len(left)
            run = subprocess.Popen([*([str(heavy)] if heavy.exists() else []), sys.executable, "-m", "tools.places.placing", "batch", place, *words, "--from", str(src), "--base", str(base), "--rooms", ",".join(left),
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
    shots = best_of(got["shots"], views)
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
    todo = [n for n in names if "--again" in argv or stale(last.get(n), seals[n], "--keep" in argv)] if theirs else \
        [f.name for f in due([src / n for n in names], last, "--again" in argv, of, "--keep" in argv, base, seals)]
    todo += [n for n in names if n in seen and n not in todo and not has_eyes(n)]
    print(f"{place}: {len(todo)} of {len(names)} rooms to place, {len(seen)} to draw", flush=True)
    thin = {}
    if not draft:           # a list that cannot fill its room is its author's to add to now, not after a run has shown it
        ask = [n for n in todo if not enough.at_mark(base / n)]
        thin = carried.unready(place, {n: d for n, d in carried.lists(place, src).items() if n in ask}) if theirs else {**({} if "--as-written" in argv else enough.of(place, src, ask)), **enough.unknown(src, todo)}       # the run's own second placing: its list was read before the first
        for n, w in thin.items():
            print(f"{n}: not placed, its list is to be mended first\n" + "\n".join(f"  {q}" for q in w), flush=True)
        todo = [n for n in todo if n not in thin]
        if not theirs:
            made_for(src, todo)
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

    def say(row):
        print(f"{row['room']}: {row['verdict']}, {row['seconds']} s{', owed ' + ', '.join(row['owed']) if row.get('owed') else ''}" + (f"\n  STOPPED BY {', '.join(row['stops'])}: cure that, and the room is written; what else is told is left out" if row.get("stops") else "") + "".join(f"\n  {i}: {w}" for i, w in (row.get("back") or {}).items())
              + "".join(f"\n  {w}" for w in [*(row.get("walking") or []), *(row.get("goods") or [])]) + (f"\n  {row['said']}" if "said" in row else "")
              + (f"\n  SHORT of Skyrim's rooms of its kind ({row.get('like')}): add {row['short']}, all of it now, in place of what is told above as left out" if row.get("short") else "")
              + (f"\n  BARE, its builder's to furnish further: barer than all but the barest tenth of Skyrim's rooms of its kind ({row.get('like')}): {'; '.join(row['thin'])}" if row.get("thin") else ""), flush=True)
    for n in names:
        if n not in todo and n not in thin and (last[n].get("verdict") != "clear" or last[n].get("short")):
            print("as it was, nothing it is laid by having changed:", flush=True)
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
    owed = [n for n in clear if not last[n].get("written", True) and (base / n / "ops.json").exists()]
    if why and "--again" not in argv:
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
    drawn = [n for n in clear if n in seen]
    if drawn:
        opened = not look._alive()
        _look(place, "reset")            # a session with an old run's strokes in it would strip the new one
        for n in drawn:
            t0 = time.time()
            if not why and not last[n].get("written", True) and (base / n / "ops.json").exists():
                _look(place, *(() if draft else ("in", n)), "op", str(base / n / "ops.json"))
            got = picture_of(place, n, src / n, base / n, draft, int(_of(argv, "--views", 2)), "--held" in argv)
            print(f"{n}: {len(got['stills'])} stills, {time.time() - t0:.1f} s" + "".join(f"\n  no picture: {w}" for w in got["undrawn"]), flush=True)
        if opened:                       # the look this run opened goes with it, its browser too
            look.kill_daemon()
    return 0 if len(clear) == len(names) and not thin and not poorer and not any(last[n].get("thin") for n in clear) else 1
