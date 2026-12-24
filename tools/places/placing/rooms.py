"""Every room a builder handed over, taken in, drawn with its real pieces and put where the owner sees furnished rooms:

    python -m tools.places.placing rooms <place> --from <folder of room folders> [--rooms A,B] [--views 2] [--again]
                                         [--draft <the city's ProjectDraft>]   the folders are outdoor spaces (open_air.py)

One room after the other: furnish (furnish.py), into the look session, stills from the views that show the most of it (picture.shots). A room whose files,
pieces and code are as they were at its last clear run is passed over. What each room came to is one line of `rooms.jsonl`
in the run's folder, with the lines for its builder; the pictures go to the gallery with a caption.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

from tools.places import look

HERE = Path(__file__).parent
GALLERY = Path.home() / ".argonia/state/gallery/furnishing"
READ = ("furnish.json", "room.json", "solids.json")
CODE = ("furnish.py", "scene.py", "open_air.py", "proposal.py", "space.py", "validate.py", "lay.py", "table.py", "compose.py", "resting.py", "resting.json", "goods.json", "story.json", "palettes.json", "trades.json", "words.json")
LITTLE = 3        # a space whose own furniture stands in the city's refs is seen from its builder's eyes, not from about the one jar we added
SIZE = (1280, 930)       # a still less the strip of text at its foot


def stamp(folder: Path) -> str:
    """What the room's pictures follow from: its three files and the code and lists that lay it."""
    h = hashlib.sha1()
    for f in [*(folder / n for n in READ), *(HERE / n for n in CODE)]:
        h.update(f.read_bytes() if f.exists() else b"-")
    return h.hexdigest()[:16]


def due(folders: list, last: dict, again: bool = False) -> list:
    """The rooms to do: never done, changed since, or not clear the last time."""
    return [f for f in folders if again or last.get(f.name, {}).get("stamp") != stamp(f) or last[f.name].get("verdict") != "clear"]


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


def main(argv: list) -> int:
    def opt(name, other=None):
        return argv[argv.index(name) + 1] if name in argv else other
    place, src = argv[0], Path(opt("--from"))
    only, draft = opt("--rooms"), opt("--draft")
    base = Path.home() / ".argonia/scratch/furnish" / place / ("outdoors" if draft else "")
    base.mkdir(parents=True, exist_ok=True)
    log = base / "rooms.jsonl"
    last = {r["room"]: r for r in map(json.loads, log.read_text().splitlines())} if log.exists() else {}
    names = only.split(",") if only else sorted(p.name for p in src.iterdir() if (p / "furnish.json").exists())
    todo = due([src / n for n in names], last, "--again" in argv)
    print(f"{place}: {len(todo)} of {len(names)} rooms to do")
    bad, opened = 0, not look._alive()
    if todo:
        _look(place, "reset")            # a session with an old run's removals in it would strip the new one
    for f in todo:
        t0, room, out = time.time(), f.name, base / f.name
        seal = stamp(f)
        for old in ("taken.json", "ops.json"):         # a run that breaks leaves nothing of the last one to be taken for its own
            (out / old).unlink(missing_ok=True)
        r = subprocess.run([sys.executable, "-m", "tools.places.placing", *(("space", place, room, "--draft", draft) if draft else ("furnish", place, room)),
                            "--from", str(f), "--out", str(out)], capture_output=True, text=True)
        got = json.loads((out / "taken.json").read_text()) if r.returncode in (0, 1) and (out / "taken.json").exists() else None
        row = dict(room=room, stamp=seal, verdict=got["verdict"] if got else "broke")
        if got is None:
            row["said"] = (r.stdout + r.stderr)[-600:]
        else:
            row.update(back=got["back"], walking=got["walking"], goods=got["goods_said"], counts=got["counts"], fullness=got.get("fullness"), placing_s=got["seconds"])
        if got and (draft or (out / "ops.json").exists()):
            if (out / "ops.json").exists():
                _look(place, *(() if draft else ("in", room)), "op", str(out / "ops.json"))
            record = json.loads((f / "room.json").read_text())
            shots = [*(q for q in got["shots"] if not draft or len(q["shown"]) >= LITTLE), *(dict(q, shown=[]) for q in got.get("eyes") or [])]
            shots = list({(*q["eye"], *q["to"]): q for q in reversed(shots)}.values())[::-1][:int(opt("--views", 2))]      # two eyes in one place are one view
            shot = [shoot(place, None if draft else room, s, out / f"view{k + 1}.jpg") for k, s in enumerate(shots)]
            stills, undrawn = [p for p, _ in shot], sorted({w for _, lost in shot for w in lost})
            seen = [counted(s, got["loose"]) for s in shots]
            row.update(stills=[str(p) for p in stills if p], undrawn=undrawn, loose=len(got["loose"]), shown=seen)
            if stills and all(stills):
                show(f"{place}-{room}", *caption(place, record, room, seen), stills)
            elif undrawn:            # not done: the next run draws it again
                row["verdict"] = "not drawn"
        row["seconds"] = round(time.time() - t0, 1)
        with log.open("a") as h:
            h.write(json.dumps(row) + "\n")
        bad += row["verdict"] != "clear"
        print(f"{room}: {row['verdict']}, {row['seconds']} s; {len(row.get('stills', []))} stills" + "".join(f"\n  {i}: {w}" for i, w in (row.get("back") or {}).items())
              + "".join(f"\n  {w}" for w in [*(row.get("walking") or []), *(row.get("goods") or []), *(f"no picture: {w}" for w in row.get("undrawn") or [])]) + (f"\n  {row['said']}" if "said" in row else ""), flush=True)
    if todo and (why := opt("--write")):       # what the session holds now goes into the place files, one save for the whole run
        print(_look(place, "commit", "-m", why)[-600:])
    if todo and opened:            # the look this run opened goes with it, its browser too
        look.kill_daemon()
    return 1 if bad else 0
