"""`python -m tools.places study <place> in <room> --plan <plan.md> --pieces <pieces.md> [--view NAME ...] [--out DIR]`:
the furnishing study's inputs for one room (place-interiors, The loop, step 4): for each view, the room as built with
nothing of ours in it (its shell, doors and lights; `look ... in <room> view <NAME> --empty --plain`), one image per
view (a many-view sheet comes back inconsistent between panels, so never a sheet), and two prompts beside it, the
whole room and the walls alone, written from the room's plan and its held pieces. The agent sends each image and
prompt to the image model (place-interiors, The loop, step 4) and saves the answer beside them.

A study is a working reference only: generated, kept outside the repo, never committed, never shipped. It is made
once per room and view, keyed on the room's shell and doors, the plan and the pieces: a piece moved in the room does
not remake it (the empty render does not show it). `--view` names a kit room's views (Entry, Hearth, ...) or, in a
carried room, `eye x,y,z:target x,y,z` as `look ... view` takes it. Prints one JSON line per view.
"""
from __future__ import annotations

import argparse
import re
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

OUT = Path.home() / ".argonia" / "studies"

FULL = """Edit this image: it is an empty space of a game, {room_what}. Keep the camera and everything built exactly \
as it is (walls, floor, ceiling, openings, stairs and every fixed fitting); add only what stands, lies and hangs in it.

What this place is and whose: {what}
{happens}
Dress it with ONLY things from this list (nothing else):
{pieces}

The walls matter most: dress them first, then what stands on the floor, then what lies on surfaces. Group things as \
the people who use this place would, each thing by what it belongs with; keep every way through, every opening and \
every stair clear. Same game-render look and light as the image. No people."""

WALLS = """Edit this image: it is an empty space of a game, {room_what}. Keep the camera and everything built exactly \
as it is. Add ONLY what hangs on or stands against its walls, from this list and nothing else:
{pieces}

What this place is and whose: {what}

Grouped as the people who use it would, at the heights they use, nothing in the ways through. Same game-render look \
and light as the image. No people."""


CARRIED = """Edit this image: it is a furnished space of a game, {room_what}. Keep the camera and everything in it \
exactly as it is: every wall, opening, stair and every thing that stands, lies or hangs there now stays where it is. \
Change only this:
{changes}

What this place is and whose: {what}
{happens}
Anything added comes ONLY from this list (nothing else):
{pieces}

Grouped as the people who use this place would; every way through, opening and stair kept clear. Same game-render \
look and light as the image. No people."""


def _section(text: str, *names: str) -> str:
    """The lines under the first heading of the plan that starts with one of names, up to the next heading."""
    out, on = [], False
    for line in text.splitlines():
        if line.startswith("#"):
            on = any(line.lstrip("# ").lower().startswith(n) for n in names)
            continue
        if on and line.strip():
            out.append(line.strip())
    return " ".join(out)


def plain(line: str) -> str:
    """A held-list line in plain words an image model can read: each 'EditorId 0ABC12: what it is, size' part becomes
    'what it is'; editor ids, form ids and sizes go."""
    out = []
    for part in line.lstrip("-|* ").split(";"):
        words = part.split(":", 1)[1] if ":" in part else part
        words = re.sub(r"\b[0-9A-F]{6}\b", "", words)   # form ids
        words = re.sub(r"\b[A-Z][A-Za-z]*[a-z][A-Za-z0-9/]*\b",   # editor ids, split into words
                       lambda m: re.sub(r"(?<=[a-z])(?=[A-Z])|\d+(/\w+)?", " ", m.group()).lower().strip()
                       if re.search(r"[a-z][A-Z]", m.group()) else m.group(), words)
        words = re.sub(r"\s+", " ", words).replace(" ,", ",")
        words = re.sub(r"\b\d+x\d+(x\d+)?\b", "", words)
        words = re.sub(r"\([^)]*\.es[mpl]\)", "", words).strip(" ,")
        if words:
            out.append(words)
    return "- " + "; ".join(out) if out else ""


def prompts(plan: str, pieces: str, room_what: str, carried: bool = False) -> dict[str, str]:
    """The whole-space and the walls-only prompt for one view, from the plan's own answers (its sections "What it is
    and whose" and "What happens here", as room-programme asks them of any place: a bakery, a wreck's hold, a Xanmeer
    chamber) and its held pieces (one line each; the wall ones under a heading starting "Wall"). Nothing is assumed
    of the place: no household, hearth, bed or table unless the plan says so."""
    first = plan.strip().splitlines()[0].lstrip("# ") if plan.strip() else ""
    what = _section(plan, "what it is", "what is it", "whose", "who") or first
    happens = _section(plan, "what happens", "happens", "use", "activities") or what
    if happens == what:   # the plan has no section of its own for it: never say one thing twice
        happens = ""
    lines, walls = [], []
    on = lacks = False
    for ln in pieces.splitlines():
        if ln.startswith("#"):
            head = ln.lstrip("# ").lower()
            on, lacks = head.startswith("wall"), head.startswith(("lack", "left out", "not held"))
        elif not lacks and ln.strip().startswith(("-", "|", "*")) and plain(ln):
            lines.append(plain(ln))
            if on:
                walls.append(plain(ln))
    happens = f"What happens here: {happens}\n" if happens else ""
    if carried:   # a carried room studied as it stands: the plan's "What changes" is all that may change
        changes = _section(plan, "what changes", "changes") or "nothing is taken away; add only what the plan needs"
        return {"full": CARRIED.format(room_what=room_what, changes=changes, what=what, happens=happens,
                                       pieces="\n".join(lines))}
    return {"full": FULL.format(room_what=room_what, what=what, happens=happens, pieces="\n".join(lines)),
            "walls": WALLS.format(room_what=room_what, what=what, pieces="\n".join(walls or lines))}


def key(place: str, room: str, view: str, plan: str, pieces: str, carried: bool = False) -> str:
    f = Path(__file__).resolve().parents[2] / "newworld" / "places" / place / "spaces" / room / "refs.jsonl"
    rows = [json.loads(ln) for ln in f.read_text().splitlines() if ln.strip()] if f.exists() else []
    shell = sorted(json.dumps([r.get("base"), r.get("pos"), r.get("rot")]) for r in rows if carried or r.get("kit") or r.get("kind") == "door")
    return hashlib.sha256(json.dumps([place, room, view, shell, plan, pieces, carried]).encode()).hexdigest()[:16]


def render(place: str, room: str, view: str, carried: bool = False, lit: bool = True) -> Path:
    """The view drawn with the neutral fill light (`--lit`) so shape and placing can be read; lit=False draws the
    room's own light only."""
    cmd = [sys.executable, "-m", "tools.places", "look", place, "in", room, "view", view, "--plain"] + (["--lit"] if lit else [])
    r = subprocess.run(cmd if carried else cmd + ["--empty"],
                       capture_output=True, text=True, timeout=900)
    try:   # the look prints its answer as one indented JSON object, after any start-up lines
        got = json.loads(r.stdout[r.stdout.index("{"):])
    except ValueError:
        raise SystemExit(f"study: the render of {view} failed: {r.stderr[-800:] or r.stdout[-800:]}") from None
    png = got.get("png") or got.get("path")
    if not got.get("ok", True) or not png:
        raise SystemExit(f"study: the render of {view} failed: {got.get('error') or got}")
    return Path(png)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="tools.places study")
    ap.add_argument("place")
    ap.add_argument("in_", metavar="in")
    ap.add_argument("room")
    ap.add_argument("--plan", required=True, type=Path)
    ap.add_argument("--pieces", required=True, type=Path)
    ap.add_argument("--view", action="append", default=[])
    ap.add_argument("--what", default="", help="the room in a few words (a poor baker's house and bakery)")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--as-carried", action="store_true", help="a carried room as it stands, not emptied; the plan's "
                    "section 'What changes' is all the study may change (one prompt, <view>.full.prompt.txt)")
    a = ap.parse_args(argv)
    from tools.places import kit_intake
    views = a.view or sorted(kit_intake.views(kit_intake.room_dir(a.place, a.room)) if kit_intake.room_dir(a.place, a.room) else [])
    if not views:
        raise SystemExit("study: no views: a carried room names each as --view 'eye x,y,z:target x,y,z'")
    plan, pieces = a.plan.read_text(), a.pieces.read_text()
    out = (a.out or OUT / a.place / a.room)
    out.mkdir(parents=True, exist_ok=True)
    c = a.as_carried
    pr = prompts(plan, pieces, a.what or f"the room {a.room}", c)
    for v in views:
        name = v if ":" not in v else "view" + hashlib.sha256(v.encode()).hexdigest()[:6]
        k = key(a.place, a.room, v, plan, pieces, c)
        img = out / f"{name}.{'carried' if c else 'empty'}.png"
        stamp = out / f"{name}.key"
        made = stamp.exists() and stamp.read_text() == k and img.exists()
        if not made:
            shutil.copyfile(render(a.place, a.room, v, c), img)
            for which, text in pr.items():
                (out / f"{name}.{which}.prompt.txt").write_text(text)
            stamp.write_text(k)
        print(json.dumps({"view": v, "render": str(img), "full_prompt": str(out / f"{name}.full.prompt.txt"),
                          "walls_prompt": str(out / f"{name}.walls.prompt.txt") if "walls" in pr else None,
                          "study_full": str(out / f"{name}.study-full.png"), "study_walls": str(out / f"{name}.study-walls.png"),
                          "remade": not made}))
    return 0
