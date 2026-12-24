"""Every room of a place furnished in one run: each described from its records, placed, proved, measured and drawn.

    python -m tools.places.placing place <place> [--rooms A,B] [--out DIR] [--workers 2] [--fresh] [--no-sheets]

Each room leaves its own folder (room.json what was asked, solved.json what stands and why not, ops.json the strokes,
sheet.jpg its plan and views) and one row in rooms.jsonl. A room whose description, shell and code are those of its
last row is not done again, so a run that stops goes on from where it got to, and a change to one trade's sets redoes
that trade's rooms. The run ends with the table: each room against the marks of its use and wealth (marks.json), and
the faults of all rooms gathered by class. Only the rooms under a mark need looking at.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import traceback
from collections import Counter, defaultdict
from pathlib import Path

from tools.newworld.codekey import code_digest

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
CODE = ("space", "survey", "solver", "proposal", "relations", "stands", "body", "clash", "lay", "compose", "run", "validate", "scene", "geom")


def rooms_of(place: str) -> list:
    from tools.places import kit_intake
    d = ROOT / "newworld/places" / place / "spaces"
    return [p.name for p in sorted(d.iterdir()) if p.name != "exterior" and kit_intake.room_dir(place, p.name) is not None]


def key(place: str, room: str, said: dict, rd: Path) -> str:
    """What a room's result rests on: its description with the sets and pieces it draws, its shell, and the code."""
    h = hashlib.sha1(json.dumps(said, sort_keys=True).encode())
    sets, pals = (json.loads((HERE / f"{n}.json").read_text()) for n in ("sets", "palettes"))
    for t in said["things"]:
        n = t if isinstance(t, str) else t.get("set")
        h.update(json.dumps(sets.get(n), sort_keys=True).encode())
    more = [said["palette"]]
    while more:
        h.update(json.dumps(pals[more[0]], sort_keys=True).encode())
        more = more[1:] + list(pals[more[0]].get("takes") or [])
    for f in (rd / "room.json", rd / "atlas" / "city.json"):
        h.update(f.read_bytes())
    f = ROOT / "newworld/places" / place / "spaces" / room / "refs.jsonl"
    h.update(f.read_bytes() if f.exists() else b"")
    for c in CODE:   # by its syntax: a comment, a docstring or a message reworded places no room again
        h.update(code_digest((HERE / f"{c}.py").read_bytes(), f"{c}.py"))
    return h.hexdigest()[:16]


def one(place: str, room: str, out: Path, sheets: bool, fresh: bool) -> dict | None:
    from tools.places import kit_intake

    from . import household, marks, run
    t0, c0 = time.time(), time.process_time()
    rd = kit_intake.room_dir(place, room)
    said = household.describe(place, room, json.loads((rd / "room.json").read_text()))
    k, d = key(place, room, said, rd), out / room
    was = d / "row.json"
    if not fresh and was.exists() and json.loads(was.read_text()).get("key") == k:
        return None
    d.mkdir(parents=True, exist_ok=True)
    (d / "room.json").write_text(json.dumps(said, indent=1))
    drawn: dict = {}

    def after(space, refs, boxes, full):
        full["light"] = None
        if sheets:
            from . import picture
            h = said["household"]
            drawn.update(picture.draw(space, refs, boxes, f"{room}: {h['trade'] or h.get('use') or ''}; {h['race']}, wealth {h['wealth']}, "
                                      f"{said['palette']}; {full['verdict']}, {full['counts']}", d / "sheet.jpg"))
    full = run.place_layout(place, room, said, d, after=after)
    row = dict(room=room, key=k, verdict=full["verdict"], counts=full["counts"], household={a: said["household"].get(a) for a in ("trade", "race", "wealth", "use", "builder")},
               palette=said["palette"], walking=full["walking"].get("own") or [], fullness=full["fullness"]["floors"], seen=drawn.get("seen"),
               lit=drawn.get("lit"), left=[dict(id=r["id"], result=r["result"], why=(r["reasons"] or [{}])[0].get("text", "")[:300]) for r in full["things"] if r["result"] != "PLACED"],
               solve=full["seconds"], clock=round(time.time() - t0, 1), cpu=round(time.process_time() - c0, 1), peak_gb=full["peak_gb"])
    row["under"] = marks.under(row)
    return row


def worker(place: str, rooms: list, out: Path, sheets: bool, fresh: bool) -> int:
    """Takes the next room nobody has taken till none is left. A room that breaks is a row with its error."""
    for room in rooms:
        d = out / room
        d.mkdir(parents=True, exist_ok=True)
        lock = open(d / ".taken", "w")
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            continue
        if (d / ".turn").exists() and (d / ".turn").read_text() == os.environ.get("PLACING_TURN", ""):
            continue
        try:
            row = one(place, room, out, sheets, fresh)
        except (Exception, SystemExit) as e:  # noqa: BLE001 - said in its row; the other rooms go on
            row = dict(room=room, verdict="error", why=f"{type(e).__name__}: {e}"[:400], trace=traceback.format_exc()[-1500:], under=["error"])
        (d / ".turn").write_text(os.environ.get("PLACING_TURN", ""))
        if row is not None:
            (d / "row.json").write_text(json.dumps(row, indent=1))
            print(f"{room:<26} {row['verdict']:<8} {row.get('clock', 0):>6} s  under: {', '.join(row['under']) or '-'}", flush=True)
    return 0


def fault(text: str) -> str:
    """A fault's class: its words without this room's names and numbers."""
    t = re.sub(r"\([^)]*\)", "", text.split(";")[0].split(", no room")[0].split(", nobody")[0])
    t = re.sub(r"[A-Z][\w.]*[A-Z0-9][\w.]*|\d+(\.\d+)?|\b\S*\d\S*\b", "#", t)
    t = re.sub(r"where \S+ user stands|\b[a-z']+(\.[a-z0-9]+)+\b", "#", t)
    return re.sub(r"\s+", " ", t).strip()[:110]


def table(place: str, rooms: list, out: Path, wall: float, workers: int) -> str:
    rows = [json.loads((out / r / "row.json").read_text()) for r in rooms if (out / r / "row.json").exists()]
    (out / "rooms.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    lines = [f"{'room':<26}{'verdict':<9}{'things':>7}{'out':>5}  {'floor':<12}{'walls':<12}{'cpu s':>6}  under"]
    for r in rows:
        f = r.get("fullness") or []
        c = r.get("counts") or {}
        lines.append(f"{r['room']:<26}{r['verdict']:<9}{c.get('PLACED', 0):>7}{sum(c.values()) - c.get('PLACED', 0):>5}  "
                     f"{' '.join(format(q['floor'], '.0%') for q in f):<12}{' '.join(format(q['walls'], '.0%') for q in f):<12}{r.get('cpu', 0):>6}  "
                     + (", ".join(r["under"]) or "-"))
    kinds: dict = defaultdict(set)
    for r in rows:
        for q in r.get("left") or []:
            kinds[(q["id"].split(".")[0].split("~")[0].rstrip("0123456789"), fault(q["why"]))].add(r["room"])
        for w in r.get("walking") or []:
            kinds[("a way is cut", re.sub(r"\d+", "#", w))].add(r["room"])
        if r["verdict"] == "error":
            kinds[("error", r["why"][:110])].add(r["room"])
    must = {(q["id"].split(".")[0].split("~")[0].rstrip("0123456789"), fault(q["why"])) for r in rows for q in r.get("left") or [] if q["result"] != "OPTIONAL_OMITTED"}
    for k in [k for k in kinds if k not in must and k[0] not in ("a way is cut", "error")]:
        if "was not placed" in k[1] or len(kinds[k]) < 3:       # what went with its set, and what one room did without
            del kinds[k]
    lines += ["", "faults by class (rooms), required things and cut ways first:"] + [f"{len(v):>3}  {a}: {b}  [{', '.join(sorted(v)[:4])}{' ...' if len(v) > 4 else ''}]"
                                                 for (a, b), v in sorted(kinds.items(), key=lambda q: (q[0] not in must and q[0][0] not in ("a way is cut", "error"), -len(q[1])))]
    ok = [r for r in rows if not r["under"]]
    cpu = sum(r.get("cpu", 0) for r in rows)
    lines += ["", f"{place}: {len(rows)} rooms, {sum(r['verdict'] == 'clear' for r in rows)} clear, {len(ok)} pass every mark unseen "
              f"({len(ok) / max(1, len(rows)):.0%}); {sum((r.get('counts') or {}).get('PLACED', 0) for r in rows)} things placed; "
              f"this run {wall / 60:.1f} min on {workers} workers; {cpu / max(1, len(rows)):.0f} s of processor a room; "
              + ", ".join(f"{k} {n}" for k, n in Counter(u for r in rows for u in r["under"]).most_common())]
    (out / "table.txt").write_text("\n".join(lines) + "\n")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    def opt(name, other=None):
        return argv[argv.index(name) + 1] if name in argv else other
    place = argv[0]
    out = Path(opt("--out") or Path.home() / ".argonia/scratch/furnish" / place)
    rooms = opt("--rooms").split(",") if opt("--rooms") else rooms_of(place)
    sheets, fresh, n = "--no-sheets" not in argv, "--fresh" in argv, int(opt("--workers", 2))
    out.mkdir(parents=True, exist_ok=True)
    if "--worker" in argv:
        return worker(place, rooms, out, sheets, fresh)
    if "--table" in argv:
        print(table(place, rooms, out, 0, 0))
        return 0
    t0 = time.time()
    heavy = Path.home() / ".argonia/bin/heavy"
    env = dict(os.environ, PLACING_IN_KIT="1", PLACING_TURN=str(t0))
    cmd = [*([str(heavy)] if heavy.exists() else []), sys.executable, "-m", "tools.places.placing", "place", *argv, "--worker"]
    ps = [subprocess.Popen(cmd, env=env, cwd=ROOT) for _ in range(n)]
    bad = [p.wait() for p in ps]
    print(table(place, rooms, out, time.time() - t0, n))
    return 1 if any(bad) else 0
