"""The state line beside every still of the in-game hand check (tools/ingame/hand.sh), and what refuses a look.

    python3 -m tools.ingame.state <still.jpg> <answer.json>     write <still>.json and burn the caption into the still

The answer is hand.ps1's side file: {"state": <ArgoniaHandState's line, or null>, "wait": "settled|not settled|no"}.
The caption is one strip under the picture: where the player stands, the cell, the facing, the hour, the weather, the
view, and a warning in its own colour when the camera is inside something or pressed against the player's body.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def caption(answer: dict) -> str:
    s = answer.get("state")
    if not s:
        return "no state: ArgoniaHandState is not loaded (hand.ps1 -Install before the game starts)"
    x, y, z = s.get("pos") or [0, 0, 0]
    f = s.get("facing") or {}
    h = float(s.get("hour") or 0)
    parts = [f"at {x:.0f},{y:.0f},{z:.0f}", f"cell {s.get('cell') or '?'}", f"facing {f.get('z', 0):.0f} deg, pitch {f.get('x', 0):.0f}",
             f"hour {int(h):02d}:{int(round((h % 1) * 60)) % 60:02d}", f"weather {s.get('weather') or '?'}",
             "first person" if s.get("first_person") else "third person"]
    if answer.get("wait") == "not settled":
        parts.append("NOT SETTLED")
    return " | ".join(parts)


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
    if s.get("console") or s.get("menu"):
        why.append("a menu or the console was open")
    return "; ".join(why) or None


def burn(still: Path, answer: dict) -> Path:
    """The caption burnt into a strip under the still (the same file), and the answer written beside it as JSON."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(still).convert("RGB")
    text, bad = caption(answer), refusal(answer)
    font = ImageFont.load_default()
    lines = [text] + ([f"REFUSED: {bad}"] if bad else [])
    h = 8 + 16 * len(lines)
    out = Image.new("RGB", (im.width, im.height + h), (0, 0, 0))
    out.paste(im, (0, 0))
    d = ImageDraw.Draw(out)
    for i, ln in enumerate(lines):
        d.text((6, im.height + 4 + 16 * i), ln, fill=(255, 120, 90) if i else (235, 235, 235), font=font)
    out.save(still, quality=90)
    side = still.with_suffix(".json")
    side.write_text(json.dumps({**answer, "caption": text, "refused": bad}, indent=1))
    return side


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[2].strip(), file=sys.stderr)
        return 2
    still, ans = Path(argv[0]), Path(argv[1])
    answer = json.loads(ans.read_text(encoding="utf-8-sig")) if ans.exists() and ans.stat().st_size else {"state": None}
    burn(still, answer)
    bad = refusal(answer)
    print(caption(answer) + (f"\nREFUSED: {bad}" if bad else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
