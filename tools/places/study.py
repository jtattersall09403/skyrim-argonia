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
as it is ({built}); add only what stands, lies and hangs in it.

{context}

Dress it with ONLY things from this list (nothing else; fire, flame and the light they give are not things and are \
always allowed):
{pieces}

Light: {light}

{order} Group things as \
the people who use this place would, each thing by what it belongs with; keep every way through, every opening and \
every stair clear. Same game-render look as the image, lit by its own fires and lamps, clearly readable. No people."""

WALLS = """Edit this image: it is an empty space of a game, {room_what}. Keep the camera and everything built exactly \
as it is. Add ONLY what hangs on or stands against its walls, from this list and nothing else:
{pieces}

{context}

Light: {light}

Grouped as the people who use it would, at the heights they use, nothing in the ways through. Same game-render look \
as the image, lit by its own fires and lamps, clearly readable. No people."""


CARRIED = """Edit this image: it is a furnished space of a game, {room_what}. Keep the camera and everything in it \
exactly as it is: every wall, opening, stair and every thing that stands, lies or hangs there now stays where it is. \
Change only this:
{changes}

{context}

Anything added comes ONLY from this list (nothing else; fire, flame and their light are always allowed):
{pieces}

Light: {light}

Grouped as the people who use this place would; every way through, opening and stair kept clear. Same game-render \
look as the image, lit by its own fires and lamps, clearly readable. No people."""


def _section(text: str, *names: str) -> str:
    """The lines under the first heading of the plan that starts with one of names (a leading "the" aside), up to the
    next heading; a later heading of the same name (the whole-place plan's, after the space's own) is not read."""
    out, on, done = [], False, False
    for line in text.splitlines():
        if line.startswith("#"):
            if on:
                done = True
            head = re.sub(r"^the\s+", "", line.lstrip("# ").lower())
            on = not done and any(head.startswith(re.sub(r"^the\s+", "", n)) for n in names)
            continue
        if on and line.strip():
            out.append(line.strip())
    return " ".join(out)


# Editor-id words an image model cannot read, put plainly or dropped (a DLC's or a role's name is no part of a thing).
EDID_WORDS = {"sm": "small", "md": "medium", "lg": "large", "med": "medium", "crafting": "", "static": "",
              "hearth": "hearth", "fires": "", "imp": "Imperial", "misc": "", "clutter": "", "furn": "",
              "alpa": "", "dlc2": "", "cc": "", "nohandle": "", "no": "no", "handle": "handle"}


def plain(line: str) -> str:
    """A held-list line in plain words an image model can read: each 'EditorId 0ABC12: what it is, size' part becomes
    'what it is'; editor ids, form ids and sizes go."""
    out = []
    for part in line.lstrip("-|* ").split(";"):
        words = part.split(":", 1)[1] if ":" in part else part
        words = re.sub(r"\([^)]*\.es[mpl][^)]*\)", "", words)   # a plugin named in brackets
        words = re.sub(r"\b[0-9A-F]{6}\b", "", words)   # form ids
        words = re.sub(r"\b[A-Z][A-Za-z]*[a-z][A-Za-z0-9/]*\b",   # editor ids, split into words
                       lambda m: re.sub(r"(?<=[a-z])(?=[A-Z])|\d+(/\w+)?", " ", m.group()).lower().strip()
                       if re.search(r"[a-z][A-Z]", m.group()) else m.group(), words)
        words = re.sub(r"(?<=[a-z])with\b", " with", words)
        words = re.sub(r"[A-Za-z0-9]+", lambda m: EDID_WORDS.get(m.group().lower(), m.group()), words)
        words = re.sub(r"\s+", " ", words).replace(" ,", ",")
        words = re.sub(r"\b\d+x\d+(x\d+)?\b", "", words)
        words = re.sub(r"\([^)]*\.es[mpl]\)", "", words).strip(" ,")
        if words:
            out.append(words)
    return "- " + "; ".join(out) if out else ""


FIRES = ("hearth", "fireplace", "oven", "brazier", "burner", "forge", "fire pit", "campfire", "cook fire")
LAMPS = ("candle", "sconce", "lantern", "lamp", "chandelier", "torch")
DARK = ("dark", "no flame", "nobody tends", "no one tends", "unlit", "no fire")


def notes_out(text: str) -> str:
    """The plan's words with our working notes taken out (rules, sources, file paths, rows, quotes of the lore), its
    editor and form ids put into plain words: the generator gets what the room is, never how we decided it."""
    keep = []
    for sent in re.split(r"(?<=\.)\s+", text):
        if re.search(r"\b(rules?|measured|sources?|row \d+|census|\w+\.(md|py|json|jsonl|esm|esp|esl))\b|\w+:\d+|\"",
                     sent, re.I):
            continue
        keep.append(sent.strip(" -"))
    return prose(" ".join(k for k in keep if k))


def prose(text: str) -> str:
    """A plan's sentences in plain words: form ids and bracketed plugins out, editor ids split into words; never cut at
    a colon or a semicolon, as a held-list line is (plain)."""
    text = re.sub(r"\([^)]*\.es[mpl][^)]*\)", "", text)
    text = re.sub(r"\b[0-9A-F]{6}\b", "", text)
    text = re.sub(r"\b[A-Z][a-z]+[A-Z][A-Za-z0-9]*\b",
                  lambda m: re.sub(r"(?<=[a-z])(?=[A-Z])|\d+", " ", m.group()).lower().strip(), text)
    return re.sub(r"\s+", " ", text).replace(" ,", ",").strip(" -")


LACK_HEADS = ("lack", "left out", "not held")


def without_lacks(plan: str) -> str:
    """The plan without its sections of lacks: a fire or a lamp named there is one the room does not have."""
    out, skip = [], False
    for line in plan.splitlines():
        if line.startswith("#"):
            skip = line.lstrip("# ").lower().startswith(LACK_HEADS)
        if not skip:
            out.append(line)
    return "\n".join(out)


def light_of(plan: str, lines: list[str], fittings: list[str] = ()) -> str:
    """The light section: every fire and lamp a user would have burning, said lit in plain words, from the plan's own
    light section, the held pieces and the room's fittings; or dark, and why, where the plan says nobody tends a
    flame."""
    said = _section(plan, "light")
    # a space is dark only where its light section names nothing burning: "the brazier burns ... the bypass is
    # dark" is a lit space with one dark part, and its own words are the light (2026-12-20: such a cellar's prompt
    # said "dark" and its fires went unasked)
    burning = bool(said) and re.search(r"\b(burns?|burning|lit|alight|aflame)\b", re.sub(r"\bunlit\b", "", said.lower()))
    if said and any(w in said.lower() for w in DARK) and not burning:
        return f"dark: {notes_out(said).rstrip('. ')}. Only what the image's own openings let in."
    if said and burning:
        return (f"{notes_out(said).rstrip('. ')}. Every fire and lamp named burning is lit, with its flame showing. "
                "Wood, pots and tools that belong to a fire stand beside it or hang over it, never in its mouth.")
    words = " ".join([without_lacks(plan).lower(), *(ln.lower() for ln in lines), *(f.lower() for f in fittings)])
    def said(w: str) -> bool:   # a whole word, its plural too: "oven" is not in "woven"
        return re.search(rf"\b{w}e?s?\b", words) is not None
    out = [f"a fire burning in the {f}" for f in FIRES if said(f)]
    out += [f"every {lamp} lit" for lamp in LAMPS if said(lamp)]
    if not out:
        return "lit by daylight through its openings and one lamp where people work."
    return "; ".join(out) + ". Wood, pots and tools that belong to a fire stand beside it or hang over it, never in its mouth."


CONTEXT = [("The whole place, and its state now", ("the whole place", "whole place", "state now")),
           ("This space, whose, and what happens here", ("in plain words",)),
           ("Who comes here today, and who never would", ("who comes", "who uses")),
           ("What has happened here since its makers", ("since its makers", "layers", "what time did")),
           ("The mood a player should feel", ("mood", "vibe"))]
FRESH = ("Every thing shows the life of the people named above: what they use is worn by their use and kept as they keep "
         "it; whatever nobody uses any more is as time and the last users left it. Nothing is new or staged.")


def context_of(plan: str, room_what: str) -> str:
    """What the generator must know of the place, from the plan's own sections in plain words (place-interiors, step
    4): the whole place and its state now, this space, who comes and who never would, what happened since its makers,
    the mood. A section the plan lacks is left out; the space falls back to the room in a few words."""
    out = []
    for label, names in CONTEXT:
        said = notes_out(_section(plan, *names))
        if not said and names == ("in plain words",):
            said = room_what
        if said:
            out.append(f"{label}: {said}")
    return "\n".join(out + [FRESH])


INDOOR = ("walls, floor, ceiling, openings, stairs and every fixed fitting",
          "The walls matter most: dress them first, then what stands on the floor, then what lies on surfaces.")
OUTDOOR = ("buildings, paving, steps, walls, lamps, signs and banners",
           "Dress the ground first: what stands where people work, against the house fronts and walls and by the doors; "
           "then what lies on counters and tables. Nothing new hangs on a house front but a trade's own things at its "
           "stall.")


def prompts(plan: str, pieces: str, room_what: str, carried: bool = False,
            fittings: list[str] = (), outdoor: bool = False, whole: str = "") -> dict[str, str]:
    """The whole-space and the walls-only prompt for one view, from the plan's section "In plain words" (what the
    room is, whose and what happens there, for any place: a bakery, a wreck's hold, a Xanmeer chamber), its light
    (light_of) and its held pieces in plain words (one line each; the wall ones under a heading starting "Wall"; the
    lacks left out). Nothing is assumed of the place: no household, hearth, bed or table unless the plan says so."""
    first = plan.strip().splitlines()[0].lstrip("# ") if plan.strip() else ""
    # the plan's own words for the generator: its section "In plain words" (what the room is, whose, what happens
    # there, two or three sentences, no working notes); without it, only the room in a few words
    what = context_of(plan + ("\n" + whole if whole else ""), room_what or first)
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
    light = light_of(plan, lines, fittings)
    if carried:   # a carried room studied as it stands: the plan's "What changes" is all that may change
        changes = _section(plan, "what changes", "changes") or "nothing is taken away; add only what the plan needs"
        return {"full": CARRIED.format(room_what=room_what, changes=changes, context=what, light=light,
                                       pieces="\n".join(lines))}
    built, order = OUTDOOR if outdoor else INDOOR
    full = FULL.format(room_what=room_what, context=what, light=light, pieces="\n".join(lines), built=built, order=order)
    if outdoor:   # an outdoor space is studied whole; its house fronts are no walls to dress
        return {"full": full}
    return {"full": full,
            "walls": WALLS.format(room_what=room_what, context=what, light=light, pieces="\n".join(walls or lines))}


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


def fittings(place: str, room: str) -> list[str]:
    """The room's light fittings by editor id (`tools.places fittings`), or none where the tool cannot say."""
    r = subprocess.run([sys.executable, "-m", "tools.places", "fittings", place, room], capture_output=True, text=True,
                       timeout=600)
    rows = [json.loads(ln) for ln in r.stdout.splitlines() if ln.startswith("{")]
    return [plain(x["edid"]) for x in rows if x.get("edid")]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="tools.places study")
    ap.add_argument("place")
    ap.add_argument("in_", metavar="in")
    ap.add_argument("room")
    ap.add_argument("--plan", required=True, type=Path)
    ap.add_argument("--pieces", required=True, type=Path)
    ap.add_argument("--whole", type=Path, default=None, help="the whole-place plan: its sections 'The whole place', "
                    "'Who comes', 'Since its makers' and 'Mood' reach every space's prompt unless the space's plan "
                    "says its own")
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
    whole = ""
    if a.whole:   # the space's own sections first: _section takes the first heading that matches
        whole = a.whole.read_text()   # its sections reach the context; its lamps and fires never light this space
    out = (a.out or OUT / a.place / a.room)
    out.mkdir(parents=True, exist_ok=True)
    c = a.as_carried
    first = plan.strip().splitlines()[0].lstrip("# ") if plan.strip() else ""
    pr = prompts(plan, pieces, a.what or first or "a room", c, fittings(a.place, a.room), outdoor=a.room == "exterior",
                 whole=whole)
    for v in views:
        name = v if ":" not in v else "view" + hashlib.sha256(v.encode()).hexdigest()[:6]
        k = key(a.place, a.room, v, plan + whole, pieces, c)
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
