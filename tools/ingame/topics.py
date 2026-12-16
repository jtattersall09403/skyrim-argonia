"""A person's whole topic list read in the game, as one act: dialogue opened with the person under the crosshair, the
selection pushed to the top of the list (a still), stepped down one topic at a time (a still at each), pushed to the
bottom (a still), and the dialogue closed. The game's list never wraps and shows only three or four topics either side
of the selection, so a topic is called absent only from this record: its top and bottom stills attached.

    python -m tools.ingame.topics <label> [--steps 14] [--opened]     (or tools/ingame/hand.sh topics <label> ...)
    python -m tools.ingame.topics fill <record> "What have you got for sale?" "This place" ...

The first writes ~/.argonia/state/ingame-check/topics/<label>.json: the person (the crosshair's prompt), the top, step
and bottom stills, and an empty topic list; the walker reads the stills in order and writes every topic, top to bottom,
with `fill`. `faults add` refuses a row that says a topic, a sale or a barter is missing without such a record
(`--topics <record>`)."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
STILLS = Path.home() / ".argonia" / "state" / "ingame-check"
PUSH = 30   # presses that reach either end of any list (it never wraps)


def _hand(label: str, *args: str) -> tuple[str, dict]:
    """One hand call: the still's path and its state."""
    out = subprocess.run([str(REPO / "tools" / "ingame" / "hand.sh"), label, *args], capture_output=True, text=True)
    still = (out.stdout.strip().splitlines() or [""])[-1]
    try:
        st = json.loads(Path(still).with_suffix(".json").read_text()).get("state") or {}
    except (OSError, ValueError):
        st = {}
    return still, st


def dialogue_open(st: dict) -> bool:
    """The dialogue is open. It does not pause the game, so the plugin's `menu` stays false under it: the plugin's
    `dialogue` says so; a plugin too old to have that field shows it by the crosshair's prompt losing its verb (walk 128,
    17793 "Talk\\nOkeeh" before E, 17794 "Okeeh" with the dialogue open)."""
    if st.get("dialogue") or st.get("menu"):
        return True
    if "dialogue" in st:
        return False
    c = st.get("crosshair") or ""
    return bool(c) and "\n" not in c


def read_list(label: str, steps: int = 14, opened: bool = False, hand=_hand, out: Path | None = None) -> dict:
    if not opened:
        _, st = hand(f"{label}-open", "-Keys", "E", "-Wait", "-Settle", "4")
        if not dialogue_open(st):
            raise SystemExit(f"topics: no dialogue opened (nobody to talk to under the crosshair?): {label}-open")
    top, st = hand(f"{label}-top", "-Keys", ",".join(["W"] * PUSH), "-Settle", "1")
    person = st.get("prompt") or st.get("crosshair") or ""
    walked = []
    for i in range(1, steps + 1):
        walked.append(hand(f"{label}-s{i:02d}", "-Keys", "S", "-Settle", "1")[0])
    bottom, _ = hand(f"{label}-bottom", "-Keys", ",".join(["S"] * PUSH), "-Settle", "1")
    _, st = hand(f"{label}-close", "-Keys", "TAB", "-Settle", "1")
    if dialogue_open(st) and "dialogue" in st:   # a subtitle still showing takes a second Tab
        hand(f"{label}-close2", "-Keys", "TAB", "-Settle", "1")
    # every talk of walk 128 left the camera at pitch 90, on the player's own body (17747, 17794): levelled again
    hand(f"{label}-level", "-Console", "player.setangle x 0", "-Settle", "1")
    rec = {"person": person, "top": top, "steps": walked, "bottom": bottom, "topics": [],
           "how": f"opened, W x{PUSH} to the top, S one at a time x{steps}, S x{PUSH} to the bottom"}
    out = out or STILLS / "topics" / f"{label}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rec, indent=1))
    return {**rec, "record": str(out)}


def fill(record: Path, topics: list[str]) -> dict:
    rec = json.loads(record.read_text())
    rec["topics"] = topics
    record.write_text(json.dumps(rec, indent=1))
    return rec


def complete(record: str | None) -> str:
    """'' when the record is a whole list (top and bottom stills held, topics written), else why not."""
    if not record:
        return "no topic record"
    p = Path(record)
    try:
        rec = json.loads(p.read_text())
    except (OSError, ValueError):
        return f"{record} is no topic record"
    for k in ("top", "bottom"):
        if not rec.get(k) or not Path(rec[k]).is_file():
            return f"its {k} still is missing"
    if not rec.get("topics"):
        return "its topics are not written (read the stills top to bottom and run `topics fill`)"
    return ""


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["fill"]:
        ap = argparse.ArgumentParser(prog="topics fill")
        ap.add_argument("record"); ap.add_argument("topics", nargs="+")
        a = ap.parse_args(argv[1:])
        rec = fill(Path(a.record), a.topics)
        print(f"{len(rec['topics'])} topics of {rec['person'] or 'the person'} written")
        return 0
    ap = argparse.ArgumentParser(prog="topics")
    ap.add_argument("label"); ap.add_argument("--steps", type=int, default=14)
    ap.add_argument("--opened", action="store_true", help="the dialogue is already open")
    a = ap.parse_args(argv)
    rec = read_list(a.label, a.steps, a.opened)
    print(f"top {rec['top']}")
    for s in rec["steps"]:
        print(f"step {s}")
    print(f"bottom {rec['bottom']}")
    print(f"record {rec['record']}: read the stills in order and write every topic with "
          f"`python -m tools.ingame.topics fill {rec['record']} \"<topic>\" ...`")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
