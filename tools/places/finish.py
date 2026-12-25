"""python -m tools.places finish <place>: a place finished by one command, resumed where it stopped.

The steps, in the order of the skill place-check, each the command an agent would run by hand:

    furnish   python -m tools.places furnish <place> --from <folder> --write "<why>"          (asked for by --rooms-from)
    tables    python -m tools.newworld.refresh        the world tables and the story digest, which the checks read
    draft     python -m tools.places draft check <place>
    build     python -m tools.places build <place>    the game files
    check     python -m tools.places check <place>    the build's checks
    stills    python -m tools.places look <place> stills <target> ... --sheet <jpg>          (asked for by --stills)

    python -m tools.places finish <place> [--rooms-from <folder> --write "<why>" [--rooms A,B]] [--stills <target> ...]
                                          [--from <step> | --only <step>]

A step that passed is kept under the key of what it reads (the functions named *_reads below: the place's files, the rows of
the shared tables that name it, the code's version, and what the step left on disk) and is not run again while that key
stands. A step that fails stops the chain with its last lines; the same call again goes on from that step. A step whose files
a hand changed while it ran is not kept, and the call ends 1. `--from <step>`
runs that step whatever its key says and then goes on as usual; `--only <step>` runs that step alone. Results and each step's
log are in out/places/finish/<place>/, this tree's own.

The machine is asked for room once (heavy_lock), at the first heavy step that has to run, and given back before the stills,
whose look daemon books its own. When every step is kept nothing is asked.
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import functools
import hashlib
import importlib
import json
import os
import signal
import subprocess
import sys
import time
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[2]
HOME = ROOT / "out" / "places" / "finish"
TAIL = 30                  # lines of a failed step said again at the end
BY_HAND = "file "          # how a part of a key is named when a hand may change it: one that moves while its step runs is not judged


@dataclass(frozen=True)
class Step:
    name: str
    cmd: list[str] | None                    # None: not asked for in this call
    reads: Callable[[], dict[str, str]]      # each thing the step stands on, by name, with its content's hash
    heavy: bool = True                       # runs inside the chain's one admission


# ---- the chain ------------------------------------------------------------------------------------------------------

def moved(was: dict[str, str], now: dict[str, str]) -> list[str]:
    return sorted(k for k in was.keys() | now.keys() if was.get(k) != now.get(k))


def _kept(f: Path) -> dict | None:
    try:
        return json.loads(f.read_text())["reads"]
    except (OSError, ValueError, KeyError):
        return None


def _keep(f: Path, reads: dict[str, str]) -> None:
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "reads": reads}, indent=1, sort_keys=True))
    os.replace(tmp, f)


def _reads(s: Step) -> tuple[dict[str, str] | None, str]:
    """(what the step stands on, "") or (None, why it cannot be told): then the step runs and its pass is not kept."""
    try:
        return s.reads(), ""
    except (Exception, SystemExit) as e:   # noqa: BLE001  a missing bundle or model: the step itself says it better
        return None, f"what it reads cannot be told here ({type(e).__name__}: {str(e)[:160]})"


def _run(cmd: list[str], log: Path, held: bool) -> tuple[int, list[str]]:
    """The command with its lines shown as they come and kept in `log`; (its exit code, its last lines)."""
    env = {**os.environ, "PYTHONUNBUFFERED": "1", **({"ARGONIA_HEAVY_HELD": "1"} if held else {})}
    env.pop("ARGONIA_TIMELOG_DEPTH", None)       # each step is a row of the place's time log, as when it is run by hand
    last: list[str] = []
    with open(log, "w") as h:
        p = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        try:
            for ln in p.stdout:
                sys.stdout.write(ln)
                sys.stdout.flush()
                h.write(ln)
                h.flush()
                last.append(ln.rstrip("\n"))
                del last[:-TAIL]
            return p.wait(), last
        finally:
            if p.poll() is None:      # this run is being stopped: its step goes with it
                p.terminate()
                p.wait()


def chain(place: str, steps: list[Step], home: Path, admit, start: str | None = None, only: str | None = None, verb: str = "finish") -> int:
    """The steps in order. `admit(names)` is the context the heavy ones run in, entered once, at the first that runs. `verb`: whose
    chain it is. A step that stops with a last line `NEXT: ...` has that line said again at the very end."""
    home.mkdir(parents=True, exist_ok=True)
    names = [s.name for s in steps]
    first = names.index(only or start) if only or start else 0
    chosen = [s for i, s in enumerate(steps) if i >= first and (not only or s.name == only)]
    asked = [s for s in chosen if s.cmd is not None]
    rows = {s.name: ("not asked for" if s.cmd is None else "not reached" if s in chosen else "left out", None, "") for s in steps}
    room, waited, rc, again = None, 0.0, 0, []
    try:
        for i, s in enumerate(asked):
            if room and not any(x.heavy for x in asked[i:]):
                room.__exit__(None, None, None)
                room = None
            f = home / f"{s.name}.json"
            was, (now, untold) = _kept(f), _reads(s)
            gone = moved(was, now) if was is not None and now is not None else None
            if gone == [] and s.name not in (start, only):
                rows[s.name] = ("kept", 0.0, "nothing it reads has changed")
                print(f"{verb} {place}: {s.name}: kept, nothing it reads has changed", flush=True)
                continue
            why = untold or ("asked for by name" if s.name in (start, only) else "never passed here" if was is None else
                             f"{len(gone)} changed: {', '.join(gone[:4])}{' ...' if len(gone) > 4 else ''}")
            if s.heavy and room is None:
                t, entering = time.time(), admit([x.name for x in asked[i:] if x.heavy])
                entering.__enter__()
                room, waited = entering, waited + time.time() - t
                now = _reads(s)[0]        # as it is now, not as it was before the wait
            print(f"{verb} {place}: {s.name}: runs ({why})", flush=True)
            f.unlink(missing_ok=True)     # an interrupted or failed run leaves no pass standing
            t = time.time()
            rows[s.name] = ("stopped", None, why)
            rc, last = _run(s.cmd, home / f"{s.name}.log", room is not None)
            took = time.time() - t
            if rc:
                rows[s.name] = (f"FAILED ({rc})", took, why)
                print(f"\n{verb} {place}: {s.name} failed (exit {rc}). Its last lines ({home / f'{s.name}.log'}):", flush=True)
                print("\n".join(f"  {ln}" for ln in last if not ln.startswith("heavy: ")), flush=True)
                break
            rows[s.name] = ("ran", took, why)
            after, untold = _reads(s)
            meanwhile = [k for k in moved(now, after) if k.startswith(BY_HAND)] if now is not None and after is not None else []
            if after is not None and now is not None and not meanwhile:
                _keep(f, after)
            else:
                again += [s.name] if meanwhile else []
                rows[s.name] = ("ran, not kept", took, untold or (f"changed while it ran: {', '.join(meanwhile[:4])}" if meanwhile else why))
    finally:
        if room:
            room.__exit__(None, None, None)
        print("\n" + table(place, rows, waited, verb), flush=True)
    if rc:
        todo = next((ln for ln in reversed(last) if ln.startswith("NEXT: ")), None)
        print(f"{verb} {place}: stopped at {s.name}; {todo + '. Then' if todo else 'mend it, then'} the same command goes on from there")
        return rc if 0 < rc < 128 else 1
    if again:
        print(f"{verb} {place}: not finished: files changed under {', '.join(again)} while it ran; give the same command again")
        return 1
    print(f"{verb} {place}: {'every step asked for has passed' if not (start or only) else 'the steps named have passed; the others were not looked at'}")
    return 0


def table(place: str, rows: dict[str, tuple], waited: float, verb: str = "finish") -> str:
    out = [f"{verb} {place}", f"  {'step':<9}{'result':<15}{'seconds':>8}  why"]
    for name, (what, secs, why) in rows.items():
        out.append(f"  {name:<9}{what:<15}{'' if secs is None else f'{secs:.0f}':>8}  {why}".rstrip())
    out.append(f"  {'waited':<24}{waited:>8.0f}  for room on the machine")
    return "\n".join(out)


# ---- what each step reads -------------------------------------------------------------------------------------------

def _tooling(name: str):
    if str(ROOT / "tooling") not in sys.path:
        sys.path.insert(0, str(ROOT / "tooling"))
    return importlib.import_module(name)


def _sha(p: Path) -> str:
    """A file by its content (steps.file_sha: a big one is hashed once while its size and time stand)."""
    return _tooling("steps").file_sha(p)


def _files(paths, root: Path = ROOT) -> dict[str, str]:
    return {f"{BY_HAND}{p.relative_to(root)}": _sha(p) for p in sorted(paths) if p.is_file()}


def place_files(pid: str, places: Path) -> dict[str, str]:
    """Every file of the place's folder but those no check reads (land_gate.UNREAD: the time log, the notes) and its form
    ids, which the build itself gives."""
    from tools.places import formids
    d, unread = places / pid, _tooling("land_gate").UNREAD
    return _files((p for p in d.rglob("*") if not formids.is_part(p.name) and not unread.match(f"newworld/places/{pid}/{p.relative_to(d)}")),
                  places.parents[1])


def named(pid: str, root: Path = ROOT) -> dict[str, str]:
    """What the shared sources say of this place: its own files among them whole, and of each world table and quest record
    only the lines, or the record, that name it. Another place's row or quest never moves this."""
    nw, word, out = root / "newworld", f'"{pid}"', {}
    out.update(_files([nw / "sources/people" / f"{pid}.json", nw / "sources/stock/places" / f"{pid}.json",
                       nw / "sources/programmes" / f"{pid}.json", nw / "story/scenes" / f"{pid}.yaml",
                       nw / "places/rulings.jsonl", nw / "places/nordic_review.jsonl", nw / "places/kits.jsonl",
                       *(nw / "story/talk" / pid).glob("*")], root))
    for f in sorted((nw / "story/data/db").glob("*.jsonl")):
        if mine := [ln for ln in f.read_text().splitlines() if word in ln]:
            out[f"rows of {f.name}"] = hashlib.sha256("\n".join(mine).encode()).hexdigest()[:16]
    quests = [f for f in (nw / "story/quests").rglob("*.yaml") if pid in f.read_text()]
    return {**out, **_files(quests, root)}


def code(module: str, home: Path = HOME) -> str:
    """The code a module runs, by its syntax (codekey: a comment, a docstring or a message is none of it). Its closure takes
    seconds to work out, so the answer is kept by the bytes of tools/."""
    from tools.newworld import codekey
    h = hashlib.sha256()
    for f in sorted((ROOT / "tools").rglob("*.py")):
        h.update(str(f.relative_to(ROOT)).encode() + b"\0" + f.read_bytes())
    f, now = home / "code.json", h.hexdigest()
    try:
        held = json.loads(f.read_text())
    except (OSError, ValueError):
        held = {}
    if held.get("tools") != now:
        held = {"tools": now}
    if module not in held:
        held[module] = codekey.files_digest(codekey.closure(module))
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(held))
        os.replace(tmp, f)
    return held[module]


def furnish_reads(pid: str, src: Path, rooms: list[str]) -> dict[str, str]:
    """The rooms as their builder handed them over and the code that lays them (rooms.stamp), never the place's own files: a
    piece moved by hand after the run is not placed again."""
    from tools.places.placing import rooms as R
    return {f"{BY_HAND}room {n}": R.stamp(src / n, pid) for n in rooms}


def tables_reads() -> dict[str, str]:
    from tools.newworld import refresh as T
    return {"sources and tables": T.tables_key(ROOT), "code": code("tools.newworld.refresh"),
            "story digest": T._digest(sorted((ROOT / "story/design/world").rglob("*.md")), ROOT)}


def _plan_parts(pid: str, shard: Path) -> dict[str, str]:
    """The key of the place's plan as the build makes it (build.place_key), with its parts beside it to say which moved."""
    from tools.places import build as B
    pdir = B.PLACES / pid
    try:
        world = B.world_stamp(pid, json.loads((shard / "world.json").read_text())["cells"])["key"]
    except (OSError, ValueError, KeyError):
        world = "no plan yet"
    return {"plan": B.place_key(pdir, world) + B.key_suffix(pid, B.PLACES, False),
            **{f"plan: {k}": str(v) for k, v in B.key_parts(pdir, world).items()}}


def draft_reads(pid: str) -> dict[str, str]:
    from tools.places import build as B
    from tools.places import check as C
    from tools.places import ground_check, variant, worldparts
    from tools.places.bundle import BUNDLES
    from tools.places.draft import walk
    st = worldparts.ground_stamp(pid)
    src = json.loads((B.PLACES / pid / "place.json").read_text()).get("source_id")
    return {**place_files(pid, B.PLACES), **named(pid), **_plan_parts(pid, walk.check_out(pid) / "shards" / pid),
            "ground bundle": _sha(BUNDLES / variant.ground(pid) / "bundle.json"), "source bundle": _sha(BUNDLES / f"src.{src}" / "bundle.json"),
            "world under the ground bundle": str(worldparts.changed(st, ground_check.ESM)) if st and ground_check.ESM.exists() else "not told",
            "code": code("tools.places.draft.check"), "versions": json.dumps(C.check_codes(), sort_keys=True)}


def build_reads(pid: str) -> dict[str, str]:
    """The plan's own key, the writer's version, and the game files as they stand: a plugin written since by another build is
    asked of the build again, which answers in seconds when nothing of it is stale."""
    from tools import output_versions
    from tools.places import build as B
    from tools.places import check as C
    shard = B.OUT / "shards" / pid
    return {**{f"{BY_HAND}{k}": v for k, v in B.built_files(B.PLACES / pid).items()}, **_plan_parts(pid, shard),
            "form ids": B.ids_digest(B.PLACES / pid), "writer": output_versions.version("places-write"), "world file": _sha(B.WORLD_ESM),
            "the plan made": str(C.plan_sha(shard)), "the plugin written": _sha(B.OUT / "plugin" / B.PLUGIN)}


def check_reads(pid: str) -> dict[str, str]:
    """What the built check's own stamp holds (check.check_stamp), whether that check still stands (handover's rule), and what
    the shared sources say of the place."""
    from tools.places import build as B
    from tools.places import check as C
    from tools.places import handover
    shard = B.OUT / "shards" / pid
    return {**{f"{BY_HAND}{k}": v for k, v in B.checked_files(B.PLACES / pid).items()}, **named(pid),
            "versions": json.dumps(C.check_codes(), sort_keys=True), "the plan checked": str(C.plan_sha(shard)),
            "the built check": "stands" if (shard / "check.json").exists() and handover.built_check_current(B.ROOT, B.ROOT / "out", pid)[0]
            else "does not stand"}


def stills_reads(pid: str, cmd: list[str], sheet: Path, src: Path | None) -> dict[str, str]:
    from tools.places import build as B
    from tools.places import draft_bundle
    js = sorted((ROOT / "tools/places/studio/web/js").rglob("*.js"))
    rooms = {t.partition(":")[0] for t in cmd}
    return {"asked": json.dumps(cmd), **place_files(pid, B.PLACES), "bundle": draft_bundle.key(pid),
            **({f"{BY_HAND}views of {r}": _sha(src / r / "room.json") for r in sorted(rooms) if (src / r / "room.json").exists()} if src else {}),
            "code": code("tools.places.look.stills") + code("tools.places.look.daemon"),
            "page": hashlib.sha256(b"".join(f.read_bytes() for f in js)).hexdigest()[:16], "the sheet": _sha(sheet)}


# ---- the command ----------------------------------------------------------------------------------------------------

STEPS = ("furnish", "tables", "draft", "build", "check", "stills")


def asked_apart(argv: list[str], name: str) -> dict[str, str]:
    """A step's reads worked out by a process of their own: the tools keep what they read for their process's life, and the
    steps change those very files between two askings."""
    r = subprocess.run([sys.executable, "-m", "tools.places.finish", *argv, "--reads", name], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError((r.stderr.strip().splitlines() or ["no word"])[-1])
    return json.loads(r.stdout.splitlines()[-1])


def steps_of(a) -> list[Step]:
    pid, py = a.place_id, [sys.executable, "-m"]
    verb = [*py, "tools.places"]
    src = Path(a.rooms_from).resolve() if a.rooms_from else None
    rooms = a.rooms.split(",") if a.rooms else sorted(p.name for p in src.iterdir() if (p / "furnish.json").exists()) if src else []
    sheet = ROOT / "out/places/stills" / pid / "finish.jpg"
    look = [*a.stills, "--sheet", str(sheet), *(["--rooms", str(src)] if src else [])]
    return [
        Step("furnish", [*verb, "furnish", pid, "--from", str(src), "--write", a.write,
                         *(["--rooms", a.rooms] if a.rooms else [])] if src else None, lambda: furnish_reads(pid, src, rooms), heavy=False),
        Step("tables", [*py, "tools.newworld.refresh"], tables_reads, heavy=False),
        Step("draft", [*verb, "draft", "check", pid], lambda: draft_reads(pid)),
        Step("build", [*verb, "build", pid], lambda: build_reads(pid)),
        Step("check", [*verb, "check", pid], lambda: check_reads(pid)),
        Step("stills", [*verb, "look", pid, "stills", *look] if a.stills else None, lambda: stills_reads(pid, look, sheet, src), heavy=False),
    ]


@contextlib.contextmanager
def admission(place: str, names: list[str]):
    """The chain's one admission: its kind says which steps it is for, so a resumed run is never charged as a whole one."""
    from tools.places.heavy_lock import heavy_lock
    with heavy_lock(f"places finish {place} only={','.join(names)}"):
        yield


@contextlib.contextmanager
def alone(home: Path):
    """One finish of a place at a time in this tree."""
    home.mkdir(parents=True, exist_ok=True)
    with open(home / "lock", "w") as h:
        try:
            fcntl.flock(h, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(f"finish: another finish of this place is at work in this tree ({home})") from None
        yield


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places finish", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("place_id")
    ap.add_argument("--rooms-from", metavar="FOLDER", help="the folder of room folders a builder handed over, placed first")
    ap.add_argument("--rooms", metavar="A,B", help="those rooms of it alone")
    ap.add_argument("--write", metavar="WHY", help="the reason kept with what the placing writes")
    ap.add_argument("--reads", choices=STEPS, help=argparse.SUPPRESS)     # what this step stands on, as one JSON line (asked_apart)
    ap.add_argument("--stills", nargs="+", default=[], metavar="TARGET", help="what `look <place> stills` is to take, last")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--from", dest="start", choices=STEPS, help="run this step whatever is kept, then go on")
    g.add_argument("--only", choices=STEPS, help="run this step alone, whatever is kept")
    a = ap.parse_args(argv)
    if bool(a.rooms_from) != bool(a.write) or (a.rooms and not a.rooms_from):
        ap.error("--rooms-from and --write go together (and --rooms with them)")
    if a.rooms_from and not Path(a.rooms_from).is_dir():
        ap.error(f"no folder {a.rooms_from}")
    from tools.places import build as B
    if not (B.PLACES / a.place_id / "place.json").exists():
        ap.error(f"no place {a.place_id}")
    steps = steps_of(a)
    if a.reads:
        print(json.dumps(next(s for s in steps if s.name == a.reads).reads()))
        return 0
    steps = [replace(s, reads=functools.partial(asked_apart, argv, s.name)) for s in steps]
    named_step = a.start or a.only
    if named_step and next(s for s in steps if s.name == named_step).cmd is None:
        ap.error(f"{named_step} needs {'--rooms-from and --write' if named_step == 'furnish' else '--stills'}")
    home = HOME / a.place_id
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))      # stopped: the step at work and the admission go with it
    with alone(home):
        return chain(a.place_id, steps, home, lambda names: admission(a.place_id, names), a.start, a.only)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
