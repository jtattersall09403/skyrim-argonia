"""The state line beside every still of the in-game hand check (tools/ingame/hand.sh), and what refuses a look.

    python3 -m tools.ingame.state <still.jpg> <answer.json> [--plugin H] [--world H]
                                                                write <still>.json and burn the caption into the still

--plugin and --world are the sha256 of the places plugin and the world file the running game holds in its Data,
read by hand.sh at capture time; they are written in the still's json as `stamp` and are the only source of a build
hash (tools/ingame/faults.py proves them against the tree's own build).

The answer is hand.ps1's side file: {"state": <ArgoniaHandState's line, or null>, "wait": "settled|not settled|no"}.
The caption is one strip under the picture: where the player stands, the cell, the facing, the hour, the weather, the
view; a second line of what the eye cannot see (the music playing, the cell's music type, acoustic space and owner, and a
reference chosen with `-Cmd 'ref=selected'` or `ref=<hex id>`: its lock and owner; the prompt, or "prompt unreadable"
where the still shows the HUD hidden); and a warning in its own colour when the camera is inside something or pressed against the player's body.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


EYE = 4.4        # camera_to_head below which the camera is half inside the head: true first person reads 4.8 standing
#                  still (8,909 stills), 4.5 to 4.7 clean; the stills with the head in view read 1.5 to 4.3 (the owner's
#                  10744, 10769, 10772: 1.6, 3.1, 3.8; 4230 and 4240: 4.2 and 4.3, horns at the top of the view)
OVER_FEET = 0.3  # ... with the camera straight over the feet (a step or a combat stance moves it 0.4 to 4 and shows no head)


def view(s: dict) -> str:
    """The camera as a player sees it: "first" (true first person), "head" (the game says first person, but the camera
    sits inside the player's own head, which fills part of the view: the state a view=first sent before a new game's
    name box closed leaves) or "third"."""
    if not s.get("first_person"):
        return "third"
    pos, cam, c2h = s.get("pos") or [], s.get("camera") or [], s.get("camera_to_head") or 0.0
    over = ((cam[0] - pos[0]) ** 2 + (cam[1] - pos[1]) ** 2) ** 0.5 if len(pos) >= 2 and len(cam) >= 2 else 99.0
    return "head" if 0 < c2h < EYE and over < OVER_FEET else "first"


VIEW_WORDS = {"first": "first person", "head": "first person, HEAD IN VIEW", "third": "third person"}


def caption(answer: dict) -> str:
    s = answer.get("state")
    if not s:
        return "no state: ArgoniaHandState is not loaded (start the game with tools/ingame/walk_ready.sh)"
    x, y, z = s.get("pos") or [0, 0, 0]
    f = s.get("facing") or {}
    h = float(s.get("hour") or 0)
    parts = [f"at {x:.0f},{y:.0f},{z:.0f}", f"cell {s.get('cell') or '?'}", f"facing {f.get('z', 0):.0f} deg, pitch {f.get('x', 0):.0f}",
             f"hour {int(h):02d}:{int(round((h % 1) * 60)) % 60:02d}", f"weather {s.get('weather') or '?'}",
             VIEW_WORDS[view(s)]]
    if answer.get("wait") == "not settled":
        parts.append("NOT SETTLED")
    return " | ".join(parts)


HUD_GONE = ("the HUD is hidden (no compass, no crosshair, no menu open): the game shows no prompt and takes no E "
            "anywhere in this state, so no door, person or thing is judged by its prompt here; `coc` or a load brings "
            "the HUD back")


HUD_OR_TALK = ("the HUD is hidden or a dialogue is open (no compass, no crosshair; this state line cannot tell a "
               "dialogue from no menu): look at the still, and where no dialogue shows, the game shows no prompt and "
               "takes no E anywhere in this state; `coc` or a load brings the HUD back")


def hud_shown(im) -> bool:
    """Whether the game drew its HUD in this still: the compass rim's gold on one row of the bottom right (1115-1155 at
    620 in a 1280 by 720 view, scaled to the still). The HUD is up in every still of walks 4 to 7 that shows a prompt;
    a console move can leave a game with the HUD gone, where no prompt shows and E does nothing until a `coc` (F134:
    16665 and 16689, one stand on the Boatmen's Lodge's door, gone and up)."""
    w, h = im.size
    y = min(h - 1, round(620 * h / 720))
    gold = 0
    for x in range(round(1115 * w / 1280), round(1155 * w / 1280)):
        r, g, b = im.getpixel((x, y))[:3]
        gold += r > 120 and r - b > 40
    return gold > 5


LOCKS = {-1: "unlocked", 0: "novice", 1: "apprentice", 2: "adept", 3: "expert", 4: "master or needs a key"}


def reads(answer: dict) -> str:
    """The second caption line: what the eye cannot see. The cell's owner, music type and acoustic space, the music
    playing, and the reference chosen with -Cmd 'ref=...': its lock and owner."""
    s = answer.get("state") or {}
    if not s:
        return ""
    parts = [f"music {s.get('music') or '?'}", f"track {s.get('music_track') or '?'}",
             f"tracks that can play {s.get('music_can') or '?'}", f"cell music {s.get('cell_music') or 'none'}",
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
    if "crosshair" in s:   # the prompt the crosshair shows, as the game words it
        if not s["crosshair"] and answer.get("hud") is False and not (s.get("menu") or s.get("console")
                                                                      or s.get("dialogue") or s.get("map")):
            # the game hides the compass in its Dialogue Menu by design, and a state line without the plugin's
            # "dialogue" field (before hand-mouse-skse.patch) reads "menu": false there (19445, Sesk's talk)
            parts.append(f"prompt unreadable: {HUD_GONE if 'dialogue' in s else HUD_OR_TALK}")
        else:
            parts.append("prompt " + (" / ".join(str(s["crosshair"]).splitlines()) if s["crosshair"] else "none"))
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


FIRST = "run `tools/ingame/hand.sh first`, which sets first person until the game shows it"


def refusal(answer: dict, walk: bool = False, third_asked: bool = False) -> str | None:
    """Why this still cannot be trusted as a look, in plain words; None when it can. In a walk (`walk`) a still is
    taken in true first person, or in third person only after the walker asked for it (view=third, `third_asked`)."""
    s = answer.get("state")
    if not s:
        return "the game's state could not be read (ArgoniaHandState not loaded), so the still's camera is unproven"
    if s.get("race_menu"):
        # the race menu shows the player in the game's own third-person preview, paused: that is the look itself
        return None if not s.get("console") else "the console was open"
    why = []
    v = view(s)
    if v == "head":
        why.append(f"the game is not in true first person: the camera sits inside the player's own head, which fills "
                   f"part of the view (camera to head {s.get('camera_to_head')}, true first person reads 4.8); {FIRST}")
    elif v == "third" and walk and not third_asked:
        why.append(f"the game is in third person, which a walk uses only when the walker asks for it (view=third); {FIRST}")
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


def burn(still: Path, answer: dict, stamp: dict | None = None, walk: bool = False, third_asked: bool = False) -> Path:
    """The caption burnt into a strip under the still (the same file), and the answer written beside it as JSON."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(still).convert("RGB")
    answer["hud"] = hud_shown(im)
    text, bad = caption(answer), refusal(answer, walk, third_asked)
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
                                  "view": view(answer["state"]) if answer.get("state") else None,
                                  "view_refused": next((w for w in (bad or "").split("; ") if "first person" in w), None),
                                  "stamp": {"plugin": (stamp or {}).get("plugin"), "world": (stamp or {}).get("world"),
                                            "proof": (stamp or {}).get("proof")}}, indent=1))
    return side


def main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="tools.ingame.state")
    ap.add_argument("still"); ap.add_argument("answer"); ap.add_argument("--plugin", default=""); ap.add_argument("--world", default="")
    ap.add_argument("--proof", default="")
    ap.add_argument("--walk", action="store_true", help="a walk is being filmed: a still must be in true first person")
    ap.add_argument("--third-asked", action="store_true", help="the walker's last view command was view=third")
    o = ap.parse_args(argv)
    still, ans = Path(o.still), Path(o.answer)
    stamp = {"plugin": o.plugin.lower() or None, "world": o.world.lower() or None, "proof": o.proof.lower() or None}
    answer = json.loads(ans.read_text(encoding="utf-8-sig")) if ans.exists() and ans.stat().st_size else {"state": None}
    burn(still, answer, stamp, o.walk, o.third_asked)
    bad = refusal(answer, o.walk, o.third_asked)
    more = reads(answer)
    print(caption(answer) + (f"\n{more}" if more else "") + (f"\nREFUSED: {bad}" if bad else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
