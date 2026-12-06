"""The state line beside every still of the in-game hand check (tools/ingame/hand.sh), and what refuses a look.

    python3 -m tools.ingame.state <still.jpg> <answer.json> [--plugin H] [--world H]
                                                                write <still>.json and burn the caption into the still

--plugin and --world are the sha256 of the places plugin and the world file the running game holds in its Data,
read by hand.sh at capture time; they are written in the still's json as `stamp` and are the only source of a build
hash (tools/ingame/faults.py proves them against the tree's own build).

The answer is hand.ps1's side file: {"state": <ArgoniaHandState's line, or null>, "wait": "settled|not settled|no"}.
The caption is one strip under the picture: where the player stands, the cell, the facing, the hour, the weather, the
view; a second line of what the eye cannot see (the music playing, the cell's music type, acoustic space and owner, and a
reference chosen with `-Cmd 'ref=selected'` or `ref=<hex id>`: its lock and owner); and a warning in its own colour when the camera is inside something or pressed against the player's body.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def caption(answer: dict) -> str:
    s = answer.get("state")
    if not s:
        return "no state: ArgoniaHandState is not loaded (start the game with tools/ingame/walk_ready.sh)"
    x, y, z = s.get("pos") or [0, 0, 0]
    f = s.get("facing") or {}
    h = float(s.get("hour") or 0)
    parts = [f"at {x:.0f},{y:.0f},{z:.0f}", f"cell {s.get('cell') or '?'}", f"facing {f.get('z', 0):.0f} deg, pitch {f.get('x', 0):.0f}",
             f"hour {int(h):02d}:{int(round((h % 1) * 60)) % 60:02d}", f"weather {s.get('weather') or '?'}",
             "first person" if s.get("first_person") else "third person"]
    if answer.get("wait") == "not settled":
        parts.append("NOT SETTLED")
    return " | ".join(parts)


LOCKS = {-1: "unlocked", 0: "novice", 1: "apprentice", 2: "adept", 3: "expert", 4: "master or needs a key"}


def reads(answer: dict) -> str:
    """The second caption line: what the eye cannot see. The cell's owner, music type and acoustic space, the music
    playing, and the reference chosen with -Cmd 'ref=...': its lock and owner."""
    s = answer.get("state") or {}
    if not s:
        return ""
    parts = [f"music {s.get('music') or '?'}", f"cell music {s.get('cell_music') or 'none'}",
             f"acoustic {s.get('acoustic') or 'none'}", f"cell owner {s.get('cell_owner') or 'none'}"]
    r = s.get("ref")
    if r:
        if not r.get("found"):
            parts.append(f"ref {r.get('id')}: not found")
        else:
            lock = "locked, " + LOCKS.get(r.get("lock_level"), str(r.get("lock_level"))) if r.get("locked") else "unlocked"
            parts.append(f"ref {r.get('id')}: {lock}, owner {r.get('owner') or 'none'}, its cell's owner {r.get('cell_owner') or 'none'}")
    p = s.get("pointer")
    parts.append((f"pointer {p['ref']} ({p['base']})" + (", the console's pick, not the crosshair" if p.get("picked") else ""))
                 if p else "pointer none")
    if "people" in s:
        parts.append(f"people {len(s['people'])}")
    return " | ".join(parts)


def doing(person: dict) -> str:
    """What one person of the people reading is doing, in words: dead, in combat, asleep, sitting, at a furniture, or
    their package."""
    if person.get("dead"):
        return "dead"
    bits = ["hostile to the player"] if person.get("hostile") else []
    if person.get("combat"):
        bits.append("in combat")
    if person.get("sleeping"):
        bits.append("asleep")
    elif person.get("sitting"):
        bits.append("sitting")
    if person.get("furniture"):
        bits.append(f"at {person['furniture']}")
    bits.append(f"package {person.get('package') or 'none'}")
    if person.get("procedure") is not None:  # the package's procedure, by the engine's own name
        bits.append(f"({PROCEDURES.get(person['procedure'], str(person['procedure']))})")
    if person.get("scene"):
        bits.append(f"in scene {person['scene']}")
    if person.get("ai") is False:
        bits.append("AI off")
    return ", ".join(bits)


# the engine's package procedures (PACKAGE_TYPE), as a run-time package of the engine's own is told apart by them
PROCEDURES = {-1: "none", 0: "explore", 1: "follow", 2: "escort", 3: "eat", 4: "sleep", 5: "wander", 6: "travel",
              7: "accompany", 8: "use item at", 9: "ambush", 10: "flee not combat", 11: "cast magic", 12: "sandbox",
              13: "patrol", 14: "guard", 15: "dialogue", 16: "use weapon", 17: "find", 18: "package",
              19: "package template", 20: "activate", 21: "alarm", 22: "flee", 23: "trespass", 24: "spectator",
              25: "react to dead", 26: "get up from furniture", 27: "do nothing", 28: "in-game dialogue",
              29: "surface", 30: "search for attacker", 31: "avoid player", 32: "react to destroyed object",
              33: "react to grenade or mine", 34: "steal warning", 35: "pick pocket warning", 36: "movement blocked",
              37: "vampire feed", 38: "cannibal feed"}


def people(answer: dict) -> list[str]:
    """One line per person of a still's people reading: name, id, cell, position and what they are doing."""
    s = answer.get("state") or {}
    return [f"{p.get('name') or '?'} {p.get('id')} | {p.get('cell')} | "
            f"{','.join(str(round(v)) for v in p.get('pos') or [])} | {doing(p)}" for p in s.get("people") or []]


STILL_MATCH = 2.0   # hand.ps1 -StillMatch: the percent of a shrunk grey copy's pixels changed by more than 24 levels
#                     under which two stills match (weather moves every pixel a little and stays under it)


def refusal(answer: dict) -> str | None:
    """Why this still cannot be trusted as a look, in plain words; None when it can."""
    s = answer.get("state")
    if not s:
        return "the game's state could not be read (ArgoniaHandState not loaded), so the still's camera is unproven"
    why = []
    if s.get("inside"):
        why.append(f"the camera is inside something ({s.get('why') or 'walled in'})")
    if s.get("pressed"):
        why.append("the camera is pressed against the player's own body, which the game fades out")
    if s.get("loading") or not s.get("cells_attached", True):
        why.append("the world was still loading")
    if answer.get("wait") == "not settled":
        why.append("the game did not settle after the move")
    if answer.get("stable") is not None and answer["stable"] > STILL_MATCH:
        why.append(f"the scene was still changing (two stills two seconds apart differ in {answer['stable']}% of the view, things "
                   f"fading in after the move)")
    if s.get("console") or s.get("menu"):
        why.append("a menu or the console was open")
    return "; ".join(why) or None


def burn(still: Path, answer: dict, stamp: dict | None = None) -> Path:
    """The caption burnt into a strip under the still (the same file), and the answer written beside it as JSON."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(still).convert("RGB")
    text, bad = caption(answer), refusal(answer)
    font = ImageFont.load_default()
    more = reads(answer)
    lines = [text] + ([more] if more else []) + ([f"REFUSED: {bad}"] if bad else [])
    h = 8 + 16 * len(lines)
    out = Image.new("RGB", (im.width, im.height + h), (0, 0, 0))
    out.paste(im, (0, 0))
    d = ImageDraw.Draw(out)
    for i, ln in enumerate(lines):
        d.text((6, im.height + 4 + 16 * i), ln, fill=(255, 120, 90) if ln.startswith("REFUSED") else (235, 235, 235), font=font)
    out.save(still, quality=90)
    side = still.with_suffix(".json")
    side.write_text(json.dumps({**answer, "caption": text, "reads": more, "refused": bad,
                                  "stamp": {"plugin": (stamp or {}).get("plugin"), "world": (stamp or {}).get("world"),
                                            "proof": (stamp or {}).get("proof")}}, indent=1))
    return side


def main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="tools.ingame.state")
    ap.add_argument("still"); ap.add_argument("answer"); ap.add_argument("--plugin", default=""); ap.add_argument("--world", default="")
    ap.add_argument("--proof", default="")
    o = ap.parse_args(argv)
    still, ans = Path(o.still), Path(o.answer)
    stamp = {"plugin": o.plugin.lower() or None, "world": o.world.lower() or None, "proof": o.proof.lower() or None}
    answer = json.loads(ans.read_text(encoding="utf-8-sig")) if ans.exists() and ans.stat().st_size else {"state": None}
    burn(still, answer, stamp)
    bad = refusal(answer)
    more = reads(answer)
    print(caption(answer) + (f"\n{more}" if more else "") + (f"\nREFUSED: {bad}" if bad else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
