"""`look <place> stills <target> ... [--sheet out.jpg]`: the stills of a place's rooms and stands by name, and one
contact sheet of them (skill place-look, Many stills and one sheet).

A target is one of:
  Room[:View,View]        a kit room's own judging views (room.json `views`; with no view named, its first), or the
                          shots of the placing run by name (taken0, taken1, ...) with --taken <folder of room folders>
  at:<thing>[@x,y,z]      that thing outside, clean, at midday, from the stand x,y,z when given
  <image> | <job log>     a still already taken (a log gives every png it names), put on the sheet as it is
"""
from __future__ import annotations

import json
import re
from pathlib import Path

USAGE = ("look <place> stills <Room[:View,...] | at:<thing>[@x,y,z] | image | log> ... [--sheet out.jpg] [--cols n]"
         " [--rooms <folder of room folders>] [--taken <folder>] [--out <folder>] [--tag <word>]")
FLAGS = ("--sheet", "--cols", "--rooms", "--taken", "--out", "--tag")
IMAGES = (".png", ".jpg", ".jpeg", ".webp")
CELL_W = 800


def parse(argv: list[str]) -> tuple[list[str], dict]:
    targets, opts, it = [], {}, iter(argv)
    for a in it:
        if a in FLAGS:
            opts[a[2:]] = next(it, None)
            if opts[a[2:]] is None:
                raise SystemExit(f"stills: {a} wants a value\n{USAGE}")
        elif a.startswith("--"):
            raise SystemExit(f"stills: unknown flag {a}\n{USAGE}")
        else:
            targets.append(a)
    if not targets:
        raise SystemExit(USAGE)
    return targets, opts


def room_shots(place: str, room: str, names: list[str], rooms_dir: str | None, taken_dir: str | None) -> list[tuple[str, dict]]:
    """(name, {eye, to} in game units) of each view asked of a room; its first view when none is."""
    from tools.places.kit_intake import UNITS, room_dir
    d = Path(rooms_dir) / room if rooms_dir else room_dir(place, room)
    if d is None or not (d / "room.json").exists():
        raise ValueError(f"no room.json for {room}: name the folder of room folders with --rooms")
    views = json.loads((d / "room.json").read_text()).get("views") or {}
    taken = {}
    if taken_dir and (f := Path(taken_dir) / room / "taken.json").exists():
        taken = {f"taken{i}": s for i, s in enumerate(json.loads(f.read_text()).get("shots") or [])}
    out = []
    for v in names or list(views)[:1]:
        if v in taken:
            out.append((v, taken[v]))
        elif v in views:
            out.append((v, {k: [round(q * UNITS, 1) for q in views[v][i]] for i, k in enumerate(("eye", "to"))}))
        else:
            raise ValueError(f"{room} has no view {v}; it has {', '.join([*views, *taken]) or 'none'}")
    if not out:
        raise ValueError(f"{room} has no views")
    return out


def files_of(target: str) -> list[Path] | None:
    """The stills a target that is a file stands for, or None when it is a room or a thing."""
    p = Path(target)
    if p.suffix.lower() in IMAGES:
        if not p.is_file():
            raise ValueError("no such image")
        return [p]
    if p.suffix == ".log" and p.is_file():
        found = [Path(q) for q in re.findall(r'"png": "([^"]+)"', p.read_text())]
        if not found:
            raise ValueError("the log names no png")
        return found
    return None


def take(place: str, target: str, opts: dict, out: Path) -> list[Path]:
    from tools.places.placing import rooms
    if (given := files_of(target)) is not None:
        return given
    if target.startswith("at:"):
        thing, _, stand = target[3:].partition("@")
        said = rooms._look(place, "at", thing, *(["--stand", stand] if stand else []), "--clean", "--noon")
        png = re.search(r'"png": "([^"]+)"', said)
        if not png:
            raise ValueError("no still was made: " + said.strip()[-300:])
        if lost := rooms.not_real(said):
            raise ValueError("not drawn from real models: " + "; ".join(lost))
        return [Path(png.group(1))]
    room, _, names = target.partition(":")
    got = []
    for view, shot in room_shots(place, room, [v for v in names.split(",") if v], opts.get("rooms"), opts.get("taken")):
        to = out / ("-".join(filter(None, (place, room, view, opts.get("tag")))) + ".jpg")
        png, lost = rooms.shoot(place, room, shot, to)
        if png is None:
            raise ValueError(f"{view}: " + "; ".join(lost))
        got.append(png)
    return got


def contact(images: list[Path], to: Path, cols: int | None = None) -> Path:
    """One sheet of the images in the order given, each captioned with its file's name."""
    from PIL import Image, ImageOps

    from tools.places.look import draw
    opened = [Image.open(p).convert("RGB") for p in images]
    cell = (CELL_W, round(CELL_W * opened[0].height / opened[0].width))
    tiles = [ImageOps.pad(im, cell).convert("RGBA") for im in opened]
    cols = cols or (1 if len(tiles) == 1 else 2 if len(tiles) <= 4 else 3)
    to.parent.mkdir(parents=True, exist_ok=True)
    draw.sheet(tiles, cols, [p.stem[-48:] for p in images]).convert("RGB").save(to, quality=86)
    return to


def main(place: str, argv: list[str]) -> int:
    targets, opts = parse(argv)
    out = Path(opts.get("out") or Path("out/places/stills") / place).resolve()
    out.mkdir(parents=True, exist_ok=True)
    stills, failed = [], 0
    for t in targets:
        try:
            got = take(place, t, opts, out)
        except ValueError as e:
            print(f"FAIL {t}: {e}", flush=True)
            failed += 1
            continue
        for p in got:
            print(p, flush=True)
        stills += got
    if opts.get("sheet") and stills:
        print(f"sheet {contact(stills, Path(opts['sheet']).resolve(), int(opts['cols']) if opts.get('cols') else None)}")
    return 1 if failed else 0
