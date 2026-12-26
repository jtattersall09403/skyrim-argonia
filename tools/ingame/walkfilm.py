"""A film of an agent's walk: the game's screen recorded on the play machine, cut to the action, captioned in plain
English from the walker's own notes.

    python3 -m tools.ingame.walkfilm start --session                one film for a whole session on the play machine
                                                         (tools/ingame/walklist.py), cut afterwards by place and quest;
                                                         refused without room for 8 hours at the measured rate
    python3 -m tools.ingame.walkfilm start --session --continue     the recorder stopped (`status` says so): its part is
                                                         fetched and the next part starts; the cut joins the parts
    python3 -m tools.ingame.walkfilm mark <place> | --quest <code>   a chapter: the walker enters a place or begins a
                                                         quest (walklist begin marks it by itself from the card)
    python3 -m tools.ingame.walkfilm start <walk-id> [--cards <card> ...]
                                                         start recording the game's screen (720p, 15 fps); the cards
                                                         the turn checks show as "being checked in the game now" on
                                                         the dashboard until stop (default: a quest's card and its
                                                         cured fault rows, or a place's cured rows and its dialogue)
    python3 -m tools.ingame.walkfilm start <id> --showcase    a showcase film for the owner, not a walk: the screen whole
                                                         at 1920x1080, 30 fps, cut at 1080p, kept whole on the build VM
                                                         and put on the page in parts it plays and saves as one film
    python3 -m tools.ingame.walkfilm checking <card> ...  more cards this turn checks (an ask:<slug>, item:118.N ...)
    python3 -m tools.ingame.walkfilm note "<text>"       a caption: what I am checking, what I see, what I conclude
    python3 -m tools.ingame.walkfilm stop                stop, fetch the recording and cut the film (a session's
                                                         cut runs as its own job, film-cut-<session>, and puts its
                                                         films in the page's folder; a session left uncut is cut by
                                                         the next `start --session`)
    python3 -m tools.ingame.walkfilm cut <walk-id>       cut (again) from a fetched recording
    python3 -m tools.ingame.walkfilm index               each place's and quest's latest film
    python3 -m tools.ingame.walkfilm fault "<what>" [--blocking]   a fault met on the walk (the walk goes on)
    python3 -m tools.ingame.walkfilm cut-out start "<why>"   a span the owner need not watch begins (the camera pressed
                                                         against a trunk or a wall, a long console fix); `cut-out end`
                                                         ends it, and the cut leaves it out of the film and its captions,
                                                         the stills staying on disk; a span holding a fault (`fault`, a
                                                         card reopened) is refused: a fault's footage is never cut
    python3 -m tools.ingame.walkfilm forced "<console line>" --why "<the block>" --state "<the state it set>"
                                                         a block passed by console, so the walk goes on from that state
    python3 -m tools.ingame.walkfilm end                 the quest's last stage reached
    python3 -m tools.ingame.walkfilm result <walk-id>    every fault, blocking or not, and every forcing; exit 0
                                                         only when the walk reached its end with nothing forced

A walk id is the place id and a number (jal-veesa-2); `start --place` names the place when it is not. A quest's walk
is started with `start <walk id> --quest <quest code>` (mn01; `--place` says where it starts, else the quest's own
settlement). Each cut replaces its subject's entry in the index (walkfilm/index.json; a subject is a place, or
quest-<code>) and deletes that subject's older film, so the dashboard (tooling/projection.py) and the Atlas
(tools/newworld/map_page.py) show the latest film of each place and each quest.

A session (`start --session`) is recorded whole, from its first move to its last, and cut afterwards into one film per
place and per quest: a chapter starts at each `mark` (the walker entering a place or beginning a quest; `walklist
begin` marks the card's place or quest by itself) and, where nothing was marked, wherever the session's own stills
show the walker at another place; each place's or quest's chapters are cut together in order into its film and filed
under it in the index, replacing its last film, with a chapter of the film and a caption for each card begun in it
(film.json `chapters`). The recording is made in pieces of SEGMENT_SECS, each copied off the play machine as it closes
(`sync`, run after every judged step), so a crash loses at most the open piece. The recording is of the screen, so it runs on through loads and a fresh new game taken from
the game's own menu; a game closed and started again may stop the recorder, and `status` then says so.

A walk paused and resumed is one film: start the resumed part with `--continue`, or give it the first part's id and a
letter (helstrom-3, then helstrom-3b). Each part is cut as it ends and the parts are joined in order into one film.

hand.sh logs each of its moves into the running walk's log by itself. The film lands at
~/.argonia/state/ingame-check/walkfilm/<walk-id>/film.mp4 (never in the repo: decision 0003).

The cut keeps each hand move and each note, drops the time between them, and drops what is left of a move's shot
once its frame stops changing (loading, waiting, console typing). Sound is recorded with the picture when the play
machine offers a capture device that hears the game (STEREO_MIX's names) and cut in step with it; `status` says which.
"""
from __future__ import annotations

import argparse
import functools
import json
import os
import re
import struct
import subprocess
import sys
import time
from bisect import bisect_left
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
STILLS = Path(os.environ.get("ARGONIA_STILLS", Path.home() / ".argonia" / "state" / "ingame-check"))
FILMS = STILLS / "walkfilm"
CURRENT = FILMS / "current"          # holds the running walk's id; hand.sh logs into its log while it exists
RUN = Path(os.environ.get("HAND_RUN", REPO / "infra" / "gpu-box" / "run.sh"))
FF = r"C:\argonia\tools\ffmpeg\bin\ffmpeg.exe"
REMOTE = "C:/argonia/logs/walkfilm"

READ_RATE = 20.0      # characters a second a quick reader reads (the film can be paused)
MIN_CAPTION = 2.5     # seconds, the shortest a caption stays up
MOVE_SHOT = 3.0       # seconds kept from the start of each hand move (the move itself; its settling wait is cut)
LEAD = 1.0            # seconds of footage before a note's moment
SHOT_TAIL = 12.0      # the last note's shot runs this long past it
SHOT_LONG = 60.0      # a shot longer than this is said at the cut (never trimmed by itself)
APPROACH_MOVING_S = 3.0   # an approach shows at least this many seconds of a moving view
CONSOLE_SETTLE = 1.5  # seconds after a console move ends before its frames are the game's again
CLOSE_MOVE = 3.0      # seconds a move that closes the console takes to its still (measured: 2.5 to 3.0 s)
TARGET_MIB = 8.0      # seven places' films in one publish call (64 MiB) with room for the page and its stills
HEIGHT = 540          # reads on a phone; a quarter of 720p's bits per frame saved
MAX_KBPS, MIN_KBPS = 1200, 150   # under 300 the picture drops to SMALL_HEIGHT to stay clean
SMALL_HEIGHT = 432
# the showcase film (start --showcase): the owner's own film to keep, never cut down to fit a page
SHOW_FPS = 30
SHOW_CRF = 18          # x264 slow at crf 18: no loss a viewer sees at 1080p
SHOW_PAGE_AUDIO_KBPS = 96
SHOW_AUDIO_KBPS = 160  # stereo AAC
SHOW_PAGE_MIB = 140    # the page's copy of the film in all: the whole film stays 1080p crf 18, the page gets a 720p fit to this
SHOW_PAGE_HEIGHT = 720
SERVED_MEDIA = {".mp3", ".mp4", ".ogg", ".wav", ".webm"}   # the artifact server, refusing dl-000.bin: "its extension
# is not one this tool can serve" (served media: .mp3 .mp4 .ogg .wav .webm), 2026-12-12
SHOW_PART_MIB = 28     # each part of the page's copy, under the artifact's 32 MiB a file
AUDIO_KBPS = 48       # mono AAC: 48 kbit/s x 60 s / 8 / 1024 = 0.35 MiB a minute of film
FREEZE_NOISE, FREEZE_SECS = 0.02, 0.6   # a stretch this still for this long is idle
KEEP_STILL = 0.4      # seconds of a still stretch kept so the cut does not jump mid-motion
LOOK_LEAVES = 1.0      # seconds: a look note with a console move this soon after it is said as the walker leaves
LOOK_HOLD = 4.0       # seconds a `note --look` keeps its still view past the caption's reading time: a look at the thing
MOVE_SEEN = 2.0       # seconds of each move's shot always kept, still or not: the new view a console move or a turn
                      # lands on is still at once (2026-12-09: freeze detection took MN04's 198 shots down to 27 s)
SHORT_FILM = 20.0     # a new cut this short never replaces a longer film of its subject: it is dropped, said
# dshow capture devices that carry what the machine plays (no driver is installed for this: the recorder looks)
STEREO_MIX = ("Stereo Mix", "What U Hear", "CABLE Output", "virtual-audio-capturer", "Steam Streaming", "Sunshine")


def log_path(walk: str) -> Path:
    return FILMS / walk / "log.jsonl"


def append(walk: str, ev: dict) -> None:
    p = log_path(walk)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write(json.dumps({"t": round(time.time(), 3), **ev}) + "\n")


def walk_logs(walk: str) -> list[dict]:
    """The events of a walk and of its resumed parts (<walk>b, <walk>c ...), in order."""
    evs = []
    for d in [FILMS / walk] + sorted(FILMS.glob(f"{walk}[b-z]")):
        p = d / "log.jsonl"
        if p.exists():
            evs += [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
    return evs


def result(events: list[dict]) -> tuple[bool, str]:
    """A walk runs start to end: a fault is listed and the walk goes on; a block is listed and passed by console, the
    forcing written down. The verdict is the walker's, by eye; this only refuses it while the walk did not reach its
    end or forced anything (a forced walk proves nothing it forced past)."""
    faults = [e for e in events if e.get("kind") == "fault"]
    forced = [e for e in events if e.get("kind") == "forced"]
    ended = any(e.get("kind") == "end" for e in events)
    lines = [f"faults {len(faults)} ({sum(1 for f in faults if f.get('blocking'))} blocking):"]
    lines += [f"  {'BLOCK' if f.get('blocking') else 'fault'}  {f['text']}" for f in faults]
    lines += [f"forced {len(forced)}:"] + [f"  {f['line']}  (block: {f['why']}; set: {f['state']})" for f in forced]
    ok = ended and not forced
    why = [] if ended else ["the last stage was not reached"]
    why += [f"{len(forced)} forced"] if forced else []
    lines.append("ENDED, NOTHING FORCED: the walker's verdict by eye stands" if ok else "NOT PASSED: " + "; ".join(why))
    return ok, "\n".join(lines)


def quit_game() -> None:
    """Close the game the walk ran on the play machine (never fails the stop)."""
    subprocess.run([str(RUN), "ps", "Stop-Process -Name SkyrimSE, skse64_loader -Force -EA SilentlyContinue"],
                   capture_output=True)


def turn_cards(place: str | None, quest: str | None, places: Path | None = None) -> list[str]:
    """The cards a walk's turn checks when the walker names none: a quest's card and the cured fault rows its walks
    found; a place's cured fault rows (its retakes) and its people's dialogue."""
    places = places or REPO / "newworld" / "places"
    out = [f"quest:{quest.upper()}"] if quest else ([f"talk:{place}"] if place else [])
    for f in sorted(places.glob("*/walk-faults.jsonl")):
        for ln in f.read_text().splitlines():
            r = json.loads(ln) if ln.strip() else {}
            if r.get("state") != "cured":
                continue
            if (quest and str(r.get("quest", "")).upper() == quest.upper()) or (not quest and f.parent.name == place):
                out.append(f"fault:{f.parent.name}:{r['id']}")
    return out


def board_poke(why: str) -> None:
    """The dashboard's board shows the walk on the play machine: it moves at start, checking and stop."""
    sys.path.insert(0, str(REPO / "tooling"))
    try:
        import board_refresh
        board_refresh.poke_quietly(why)
    except ImportError:
        pass


SESSION_HOURS = 8       # the default length of a session the room is kept for (`start --session --hours N` sets it)
RATE_FLOOR = 8.0        # MB a minute: the most a recording took (outpost-m13-m65-4: 301 MB in 42 minutes, 7.2)


def recording_rate(films: Path | None = None) -> float:
    """MB a minute of the session recordings fetched so far (each raw.mkv by the span of its walk's log), the most of
    them; a recording made at another quality (the showcase's) never counts, for a session records at 720p."""
    best = RATE_FLOOR
    for raw in (films or FILMS).glob("*/raw.mkv"):
        try:
            evs = [json.loads(x) for x in (raw.parent / "log.jsonl").read_text().splitlines() if x.strip()]
            if not any(e.get("kind") == "start" and e.get("session") and not e.get("showcase") for e in evs[:3]):
                continue
            ts = [e.get("t") for e in evs]
            ts = [t for t in ts if t]
            mins = (max(ts) - min(ts)) / 60 if len(ts) > 1 else 0
        except (OSError, ValueError):
            continue
        if mins > 5:
            best = max(best, raw.stat().st_size / 1e6 / mins)
    return round(best, 1)


def disk_room(machine_free_mb: float | None = None, here: Path | None = None,
              hours: float | None = None) -> str | None:
    """Why a session's recording would not fit (the play machine's disk, where it is written, and this machine's, where
    it is fetched and cut), or None: room for `hours` at the measured rate, twice over."""
    import shutil
    hours = SESSION_HOURS if hours is None else hours
    need = recording_rate() * 60 * hours * 2
    if machine_free_mb is None:
        r = subprocess.run([str(RUN), "ps", "[math]::Round((Get-PSDrive C).Free / 1MB)"], capture_output=True, text=True)
        try:
            machine_free_mb = float(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            machine_free_mb = None
    here_free = shutil.disk_usage(here or FILMS.parent).free / 1e6
    short = [f"{name} has {free / 1000:.1f} GB free" for name, free in (("the play machine", machine_free_mb),
                                                                        ("this machine", here_free))
             if free is not None and free < need]
    return (f"walkfilm: no room for the session's film: {', '.join(short)}; {need / 1000:.1f} GB is kept for "
            f"{hours:g} hours at {recording_rate()} MB a minute, twice over; a shorter session asks for less: "
            f"start --session --hours N") if short else None


def latest_session() -> str | None:
    s = sorted((p for p in FILMS.glob("session-*") if p.is_dir() and not p.name[-1].isalpha() and "--" not in p.name),
               key=lambda p: p.stat().st_mtime)
    return s[-1].name if s else None


DEPLOYS = Path(os.environ.get("ARGONIA_PLACES_DEPLOYS", Path.home() / ".argonia" / "state" / "places-deploys.jsonl"))


def current_update() -> str | None:
    """The play machine's last update (the esp hash of the last row of the places deploys ledger), or None."""
    try:
        rows = [json.loads(x) for x in DEPLOYS.read_text().splitlines() if x.strip()]
        return rows[-1].get("esp_sha256") if rows else None
    except (OSError, ValueError):
        return None


def session_update(walk: str) -> str | None:
    """The update a session was started on (its first log row), None for a session started before it was recorded."""
    p = log_path(walk)
    if not p.exists():
        return None
    first = next((json.loads(x) for x in p.read_text().splitlines() if x.strip()), {})
    return first.get("update")


def continues(base: str | None, update: str | None) -> bool:
    """Whether a session may be continued on the play machine's present update: only one started on the same update
    (a walk of a newer update is a film of its own, so two walks never share one)."""
    return bool(base) and (update is None or session_update(base) in (None, update))


def next_part(base: str) -> str:
    have = {p.name for p in FILMS.glob(f"{base}[b-z]")}
    return base + next(c for c in "bcdefghijklmnopqrstuvwxyz" if base + c not in have)


def is_session(walk: str) -> bool:
    """Whether a walk's film is a whole session's, cut by its chapters."""
    p = log_path(walk)
    return p.exists() and any(json.loads(x).get("session") for x in p.read_text().splitlines()[:3] if x.strip())


def running() -> str | None:
    return CURRENT.read_text().strip() or None if CURRENT.exists() else None


# --- the cut -------------------------------------------------------------------------------------------------------

def caption_secs(text: str) -> float:
    return round(max(MIN_CAPTION, len(text) / READ_RATE), 2)


def shots(events: list[dict], t0: float, duration: float) -> list[dict]:
    """The film's shots in order: each note opens a shot that runs, with its caption on screen, until the walker's next
    note (or a new card or chapter; the last runs SHOT_TAIL past its note). What the walker does after a caption, the
    approach on foot, the look round, the act, is in the shot; the console uses, menus and marked spans inside it are cut
    out after (cut_outs, menu_spans), and a second with no caption is never in the film. A shot never reuses footage.
    A note flagged `menu` (`walkfilm note --menu`) keeps the menus its shot opens: a conversation, a trade window."""
    events = after_the_cut(events)
    evs = sorted(events, key=lambda e: e["t"])
    out, end = [], 0.0
    gone = cut_outs(events)
    check, last_note, n = None, None, 0
    for i, e in enumerate(evs):
        if e.get("kind") == "card":   # a check begins (walklist begin): every caption until the next is part of it
            check, n = e.get("title") or e.get("card"), n + 1
        if e.get("kind") == "note" and last_note is not None and any(last_note < a < e["t"] for a, _ in gone):
            n += 1   # a console move or a marked span between two captions: the walker went on to the next check
        if e.get("kind") == "note":
            last_note = e["t"]
        if e.get("kind") != "note" or any(a <= e["t"] < b for a, b in gone):   # said inside a marked span: it goes with it
            continue
        nxt = next((x["t"] for x in evs[i + 1:] if x.get("kind") in ("note", "card", "mark", "end")), None)
        a = max(e["t"] - t0 - (0.0 if "said" in e else LEAD), end, 0.0)   # a moved note's lead is the cut-out itself
        b = min(duration, (nxt - t0 - LEAD) if nxt is not None else e["t"] - t0 + SHOT_TAIL)
        b = max(b, min(duration, a + caption_secs(e["text"])))   # at least its reading time
        if e.get("look") and any(0 <= x - e["t"] <= LOOK_LEAVES for x, _ in gone):
            # a look said as the walker leaves (the console move begins with the note): the caption is for the view
            # just looked at (its last seconds, once the walker has settled), which ends at the note; the footage after it
            # is the next stop's
            arrived = max([y for _, y in gone if y <= e["t"]], default=0.0)
            b = max(e["t"] - t0, 0.0)
            a = max(end, arrived - t0, b - caption_secs(e["text"]) - LOOK_HOLD, 0.0)   # the settled view, last
        if b - a < 0.5:
            continue
        out.append({"a": round(a, 3), "b": round(b, 3), "caption": e["text"], "check": f"{n}" + (f" {check}" if check else ""),
                    **({"menu": True} if e.get("menu") else {}), **({"look": True} if e.get("look") else {}),
                    **({"shows": e["shows"]} if e.get("shows") else {})})
        end = b
    return out


def sidecar_state(label: str, t: float, stills: Path | None = None, within: float = 30.0) -> dict | None:
    """The game state a move's still recorded (its sidecar beside the still: menu, pointer, console), the one taken
    soonest after the move began."""
    import datetime
    best = None
    for f in (stills or STILLS).glob(f"*-{label}.json"):
        try:
            d = json.loads(f.read_text())
            tk = datetime.datetime.strptime(d["taken"][:19], "%Y-%m-%dT%H:%M:%S").replace(
                tzinfo=datetime.timezone.utc).timestamp()
        except (OSError, ValueError, KeyError):
            continue
        if 0 <= tk - t <= within and (best is None or tk < best[0]):
            best = (tk, d.get("state") or {})
    return best[1] if best else None


def menu_spans(events: list[dict], stills: Path | None = None, state_of=None, talk: bool = False) -> list[tuple[float, float]]:
    """The spans a menu or the console (with its mouse pointer) is on screen, read from each move's still: from the first move
    whose still shows one to the end of the last move in a row that still shows one, and a settle after."""
    state_of = state_of or (lambda e: sidecar_state(str(e.get("label", "")), e["t"], stills))
    evs = sorted(events, key=lambda e: e["t"])
    ends = {}
    for e in evs:
        if e.get("kind") == "move-end":
            ends.setdefault(e.get("label"), []).append(e["t"])
    out, a, last = [], None, None
    for e in evs:
        if e.get("kind") != "move":
            continue
        st = state_of(e) or {}
        # the console is cut; a game menu without it (a conversation, a trade window) is talk, kept whole
        shown = bool(st.get("menu") and not st.get("console")) if talk else bool(st.get("console"))
        end = next((t for t in ends.get(e.get("label"), []) if t >= e["t"]), e["t"])
        if shown:
            a = e["t"] if a is None else a
            last = end
        elif a is not None:
            out.append((a, last + CONSOLE_SETTLE))
            a = None
    if a is not None:
        out.append((a, last + CONSOLE_SETTLE))
    return out


APPROACH = re.compile(r"\b(walk|walks|walking|approach|approaches|step|steps|closer|nearer|towards?|go(es)? (in|up)|"
                      r"come[s]? (in|up)|in by|through)\b", re.I)


def shot_report(sh: list[dict], still: list[tuple[float, float]]) -> list[dict]:
    """Per shot: seconds kept, seconds moving (not in a still stretch of the frame), and a failure where the caption
    says an approach and nothing moves; a shot longer than SHOT_LONG is said, never trimmed by itself."""
    rep = []
    for n, s in enumerate(sh, 1):
        length = s["b"] - s["a"]
        frozen = sum(max(0.0, min(s["b"], fb) - max(s["a"], fa)) for fa, fb in still)
        moving = max(0.0, length - frozen)
        says = bool(APPROACH.search(s["caption"] or ""))
        rep.append({"shot": n, "kept_s": round(length, 1), "moving_s": round(moving, 1),
                    "fail": "its caption says an approach and the view barely moves (walk it on foot)" if says and moving < APPROACH_MOVING_S else "",
                    "long": f"runs {length:.0f} s: caption again where the view changes, or cut it out" if length > SHOT_LONG else ""})
    return rep


def freezes(raw: Path) -> list[tuple[float, float]]:
    """The stretches of the recording where the frame barely changes (ffmpeg freezedetect, on a small copy)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw), "-an", "-vf",
                        f"scale=320:-2,freezedetect=n={FREEZE_NOISE}:d={FREEZE_SECS}", "-f", "null", "-"],
                       capture_output=True, text=True)
    return parse_freezes(r.stderr)


def parse_freezes(log: str) -> list[tuple[float, float]]:
    out, a = [], None
    for line in log.splitlines():
        if "freeze_start:" in line:
            a = float(line.split("freeze_start:")[1].split()[0])
        elif "freeze_end:" in line and a is not None:
            out.append((a, float(line.split("freeze_end:")[1].split()[0])))
            a = None
    if a is not None:
        out.append((a, float("inf")))
    return out


def faulted(e: dict) -> bool:
    """A fault met on the walk: its footage is the owner's evidence and is never cut out."""
    return e.get("kind") == "fault" or (e.get("kind") == "judged" and e.get("verdict") == "reopen")


def cut_outs(events: list[dict]) -> list[tuple[float, float]]:
    """The spans left out of the film, in the log's clock: each console use of the walk's tools, from the move that opens
    the console to CONSOLE_SETTLE after it ends (hand.sh logs both, a move's `console` flag and its `move-end`), with no
    mark of the walker's; and the spans the walker marked (`cut-out start` to `cut-out end`), a span voided (a fault met
    inside it) or never ended kept in the film."""
    out = console_spans(events)
    a = None
    for e in sorted(events, key=lambda e: e["t"]):
        if e.get("kind") != "cut-out":
            continue
        if e.get("edge") == "start":
            a = e["t"]
        elif e.get("edge") == "end" and a is not None:
            out.append((a, e["t"]))
            a = None
        elif e.get("edge") == "void":
            a = None
    return out


def console_spans(events: list[dict]) -> list[tuple[float, float]]:
    """Each console move's span: from its start to its end (`move-end` of the same label, else the next event) and the
    settle after it."""
    evs = sorted(events, key=lambda e: e["t"])
    out = []
    for i, e in enumerate(evs):
        # walklist's save at each card's begin types its save in the console (`save-<name>`, closed by
        # `save-<name>-closed`): known as a console use by its label in a log written before hand.sh said so
        lab = str(e.get("label", ""))
        legacy = "console" not in e and lab.startswith("save-")
        if e.get("kind") != "move" or not (e.get("console") or legacy) or (legacy and lab.endswith("-closed")):
            continue
        if legacy:   # to the move that closes it, and the time that move takes
            end = next((x["t"] for x in evs[i + 1:] if x.get("label") == lab + "-closed"), e["t"]) + CLOSE_MOVE + CONSOLE_SETTLE
            out.append((e["t"], end))
            continue
        end = next((x["t"] for x in evs[i + 1:] if x.get("kind") == "move-end" and x.get("label") == lab),
                   None) or next((x["t"] for x in evs[i + 1:]), e["t"])
        out.append((e["t"], end + CONSOLE_SETTLE))
    return out


def after_the_cut(events: list[dict]) -> list[dict]:
    """The events with each note said inside a console use, or its settle, moved to the first frame after it (`said`: when
    it was said): the walker speaks as the move ends, and the caption belongs to the view it landed on."""
    spans = sorted(console_spans(events))
    out = []
    for e in events:
        t = e.get("t")
        if e.get("kind") == "note":
            for a, b in spans:
                if a <= t < b:
                    t = b
        out.append({**e, "t": t, "said": e.get("said", e["t"])} if t != e.get("t") else e)
    return out


def unsaid(events: list[dict], sh: list[dict]) -> list[str]:
    """The notes no shot shows, each with when it was said: all of its picture was cut out, or it was said outside every
    chapter or recording."""
    shown = " ".join(s["caption"] or "" for s in sh)
    return [f"{time.strftime('%H:%M:%S', time.gmtime(e.get('said', e['t'])))}Z {e['text']}"
            for e in sorted((e for e in events if e.get("kind") == "note" and e.get("text")), key=lambda e: e["t"])
            if e["text"] not in shown]


def left_out(events: list[dict], t0: float, sh: list[dict], stills: Path | None = None) -> list[tuple[float, float]]:
    """Every span cut out of the shots, in the recording's seconds: console uses and marked spans, and the console
    the stills show (a game menu without it is talk and stays)."""
    spans = [(a - t0, b - t0) for a, b in cut_outs(events)]
    for a, b in menu_spans(events, stills):
        a, b = a - t0, b - t0
        if not any(s.get("menu") and a < s["b"] and b > s["a"] for s in sh):
            spans.append((a, b))
    return spans


def film_numbers(events: list[dict], t0: float, duration: float, sh: list[dict], pressed: list | None = None) -> dict:
    """What a cut kept and dropped, for its stop line and film.json (the board reads it)."""
    kept = sum(s["b"] - s["a"] for s in sh)
    cons = console_spans(events)
    marks = [x for x in cut_outs(events) if x not in cons]
    return {"recorded_s": round(duration, 1), "kept_s": round(kept, 1), "captions": sum(1 for s in sh if s["caption"]),
            "dropped_uncaptioned_s": round(max(0.0, duration - kept), 1),
            "console_cut_outs": len(cons), "console_s": round(sum(b - a for a, b in cons), 1),
            "marked_cut_outs": len(marks), "pressed_dropped": pressed or []}


def open_cut_out(events: list[dict]) -> dict | None:
    """The cut-out span begun and not yet ended or voided, or None."""
    last = [e for e in events if e.get("kind") == "cut-out"]
    return last[-1] if last and last[-1].get("edge") == "start" else None


def drop_spans(sh: list[dict], spans: list[tuple[float, float]]) -> list[dict]:
    """Shots without the spans marked to leave out (in the recording's seconds): a shot that runs into one keeps what
    lies outside it, with its caption; what is left under half a second goes. The captions are made from these shots,
    so they stay in step with the picture."""
    out = []
    for s in sh:
        pieces = [(s["a"], s["b"])]
        for fa, fb in spans:
            nxt = []
            for a, b in pieces:
                if fb <= a or fa >= b:
                    nxt.append((a, b))
                    continue
                if fa > a:
                    nxt.append((a, fa))
                if fb < b:
                    nxt.append((fb, b))
            pieces = nxt
        out += [{**s, "a": round(a, 3), "b": round(b, 3)} for a, b in pieces if b - a >= 0.5]
    return out


def cut_shots(events: list[dict], t0: float, sh0: list[dict], still: list[tuple[float, float]]) -> list[dict]:
    """The shots as the film shows them: console and marked spans out; talk on screen kept, still or not; every other
    still stretch out past its caption's reading time (and a look's hold)."""
    talk = [(a - t0, b - t0) for a, b in menu_spans(events, talk=True)]
    gone = left_out(events, t0, sh0)
    moved = []
    for s in sh0:   # a caption whose shot opens on a console move is read after the move, on the view it lands on
        a = s["a"]
        for x, y in sorted(gone):
            if s["caption"] and x <= a + caption_secs(s["caption"]) and y > a and y < s["b"]:
                a = y
        moved.append({**s, "a": round(a, 3)} if a < s["b"] else s)
    return drop_spans(drop_still(moved, still, talk), gone)


def drop_still(sh: list[dict], still: list[tuple[float, float]], talk: list | None = None) -> list[dict]:
    """Shots without their dead frames: every still stretch (a view that does not change: staring, waiting, loading)
    leaves all but KEEP_STILL of it; a captioned shot keeps its caption's reading time whole first, frozen or not, and
    the rest of the check as it moves."""
    if talk:   # a still view with words on screen is not dead
        cut_still = []
        for fa, fb in still:
            pieces = [(fa, fb)]
            for ta, tb in talk:
                pieces = [q for a, b in pieces for q in ([(a, b)] if tb <= a or ta >= b else
                          [x for x in ((a, ta), (tb, b)) if x[1] > x[0]])]
            cut_still += pieces
        still = cut_still
    out = []
    for s in sh:
        hold = (caption_secs(s["caption"]) + (LOOK_HOLD if s.get("look") else 0)) if s["caption"] else MOVE_SEEN
        head = min(s["b"], s["a"] + hold)   # kept whole
        pieces = [(head, s["b"])] if s["b"] > head else []
        for fa, fb in still:
            fa += KEEP_STILL
            nxt = []
            for a, b in pieces:
                if fb <= a or fa >= b:
                    nxt.append((a, b))
                    continue
                if fa > a:
                    nxt.append((a, fa))
                if fb < b:
                    nxt.append((fb, b))
            pieces = nxt
        kept = [(s["a"], head)] + [(a, b) for a, b in pieces if b - a >= 0.5]
        if len(kept) > 1 and kept[1][0] <= head + 0.01:   # the head and what follows it straight on are one shot
            kept[:2] = [(s["a"], kept[1][1])]
        out += [{**s, "a": round(a, 3), "b": round(b, 3)} for a, b in kept if b - a >= 0.5]
    return out


def fit(sh: list[dict], target_mib: float = TARGET_MIB, audio_kbps: int = 0) -> tuple[list[dict], int]:
    """Shots that fit the size target, from the first, and the video bitrate (kbit/s) to encode them at; the sound's
    bits come out of the budget first."""
    fit.dropped = []
    total = sum(s["b"] - s["a"] for s in sh)
    budget = target_mib * 8 * 1024 * 0.92 - audio_kbps * total   # kbit, a margin for the container and rate wobble
    if total and budget / total >= MIN_KBPS:
        return sh, int(min(MAX_KBPS, budget / total))
    keep, t, dropped = [], 0.0, []
    groups: dict = {}
    for s in sh:   # whole checks, in their order: a check is never trimmed inside, it is kept whole or left out
        groups.setdefault(s.get("check") or id(s), []).append(s)
    for name, g in groups.items():
        n = sum(s["b"] - s["a"] for s in g)
        if (t + n) * MIN_KBPS > budget:
            dropped.append(g[0].get("caption") or name)   # said by the caption that opened it
            continue
        keep += g
        t += n
    fit.dropped = dropped
    return sorted(keep, key=lambda s: (s.get("part", 0), s["a"])), MIN_KBPS


def frame_times(film: Path) -> tuple[list[float], float]:
    """Each picture's time in a film or recording, in order, and its frames a second."""
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=r_frame_rate:packet=pts_time", "-of", "json", str(film)],
                                  capture_output=True, text=True, check=True).stdout)
    n, d = r["streams"][0]["r_frame_rate"].split("/")
    return sorted(float(p["pts_time"]) for p in r["packets"] if "pts_time" in p), int(n) / int(d)


def on_frames(sh: list[dict], times: list[float], fps: float) -> list[dict]:
    """Shots with their edges midway between two pictures of the recording, and the seconds their pictures play for
    (`secs`): the film is its pictures set back to back, so a caption timed by anything else runs ahead of them, a
    little more at each cut."""
    out = []
    for s in sh:
        i, j = bisect_left(times, s["a"] - 0.5 / fps), bisect_left(times, s["b"] - 0.5 / fps)
        if j > i:
            out.append({**s, "a": round(max(0.0, times[i] - 0.5 / fps), 4), "b": round(times[j - 1] + 0.5 / fps, 4),
                        "secs": (j - i) / fps})
    return out


def srt(sh: list[dict]) -> str:
    def stamp(x: float) -> str:
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    rows, t, n = [], 0.0, 0
    for s in sh:
        d = s.get("secs", s["b"] - s["a"])
        if s["caption"]:
            n += 1
            rows.append(f"{n}\n{stamp(t)} --> {stamp(t + d)}\n{s['caption']}\n")
        t += d
    return "\n".join(rows)


def has_audio(p: Path) -> bool:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of",
                        "csv=p=0", str(p)], capture_output=True, text=True)
    return bool(r.stdout.strip())


def graph(sh: list[dict], audio: bool, height: int = HEIGHT, fps: int = 15) -> str:
    """The filter graph: one pass that keeps the frames inside a shot (its sound by the same times, so it stays in
    step) and restamps them back to back, then scales and captions. One select, never a trim per shot: a trim per
    shot buffers the whole recording once for each shot. A walk with no captioned shot gets no subtitles filter
    (an empty captions file stops ffmpeg)."""
    keep = "+".join(f"between(t,{s['a']},{s['b']})" for s in sh)
    v = f"[0:v]select='{keep}',setpts=N/FRAME_RATE/TB,scale=-2:{height},fps={fps}"
    # captions at the top centre (Alignment=6: the subtitles filter reads the old SSA numbering, where 8 is the middle): the game's subtitles, its dialogue menu and its trade window are at the
    # bottom and the middle, so a caption never covers what is said (owner, 2026-12-11)
    style = "FontName=DejaVu Sans,FontSize=14,BorderStyle=3,Outline=1,Shadow=0,BackColour=&H80000000,Alignment=6,MarginV=12"
    v += (f",subtitles=captions.srt:force_style='{style}'" if any(s["caption"] for s in sh) else "") + "[o]"
    return v + (f";[0:a]aselect='{keep}',asetpts=N/SR/TB[ca]" if audio else "")


def render(raw: Path, sh: list[dict], kbps: int, out: Path) -> None:
    work = out.parent
    sh = on_frames(sh, *frame_times(raw))
    (work / "captions.srt").write_text(srt(sh))
    audio = has_audio(raw)
    sound = ["-map", "[ca]", "-c:a", "aac", "-ac", "1", "-b:a", f"{AUDIO_KBPS}k"] if audio else ["-an"]
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw.resolve()), "-filter_complex",
                    graph(sh, audio, HEIGHT if kbps >= 300 else SMALL_HEIGHT), "-map", "[o]", *sound, "-c:v", "libx264", "-preset", "slow",
                    "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.3)}k", "-bufsize", f"{kbps * 2}k",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out.resolve())], cwd=work, check=True)


def render_showcase(raw: Path, sh: list[dict], out: Path) -> None:
    """The showcase film whole: 1080p, 30 fps, H.264 high profile at constant quality (no size target), stereo sound,
    the walk films' captions (their size is relative to the frame, so they read the same at 1080p); a key frame every
    two seconds, where the page's parts may split."""
    work = out.parent
    sh = on_frames(sh, *frame_times(raw))
    (work / "captions.srt").write_text(srt(sh))
    audio = has_audio(raw)
    sound = ["-map", "[ca]", "-c:a", "aac", "-ac", "2", "-b:a", f"{SHOW_AUDIO_KBPS}k"] if audio else ["-an"]
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw.resolve()), "-filter_complex",
                    graph(sh, audio, 1080, SHOW_FPS), "-map", "[o]", *sound, "-c:v", "libx264", "-preset", "slow",
                    "-crf", str(SHOW_CRF), "-profile:v", "high", "-g", str(SHOW_FPS * 2), "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(out.resolve())], cwd=work, check=True)


def render_page_copy(film: Path, out: Path, target_mib: float = SHOW_PAGE_MIB) -> None:
    """The page's copy of a showcase film: the whole film (captions already burnt in) scaled to 720p and encoded to
    the size target by bitrate (the sound's bits first), so the parts the page plays total under it."""
    secs = probe_secs(film)
    audio = has_audio(film)
    kbps = int(max(150, (target_mib * 8 * 1024 * 0.92 - (SHOW_PAGE_AUDIO_KBPS * secs if audio else 0)) / secs))
    sound = ["-map", "0:a", "-c:a", "aac", "-ac", "2", "-b:a", f"{SHOW_PAGE_AUDIO_KBPS}k"] if audio else ["-an"]
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(film.resolve()), "-map", "0:v",
                    "-vf", f"scale=-2:{SHOW_PAGE_HEIGHT}", *sound, "-c:v", "libx264", "-preset", "slow",
                    "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.3)}k", "-bufsize", f"{kbps * 2}k",
                    "-profile:v", "high", "-g", str(SHOW_FPS * 2), "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    str(out.resolve())], check=True)


def page_copy(walk: str, films: Path | None = None, whole: Path | None = None) -> dict:
    """Make the page's size-fitted copy of an existing showcase film and segment it into showcase/<walk>/, rewriting
    the walk's film.json (parts, secs, mib, codecs) and keeping the rest of it."""
    films = films or FILMS
    d = films / walk
    man_path = films / "showcase" / walk / "film.json"
    man = json.loads(man_path.read_text())
    whole = whole or d / "film.mp4"   # a recut of another folder is named with --film
    small = whole.parent / "film.page.mp4"
    render_page_copy(whole, small)
    man.update(showcase_parts(small, films / "showcase" / walk))
    man_path.write_text(json.dumps(man, indent=1))
    return man


def showcase_parts(film: Path, out: Path, part_mib: float = SHOW_PART_MIB) -> dict:
    """The film as one initialisation file and numbered parts (fragmented MP4, no re-encode), each under the
    artifact's limit, in out/: played in order by the page as one film, and joined end to end (init, then each part)
    they are the film itself as one playable file. {init, parts, secs, mib}."""
    import shutil
    secs = probe_secs(film)
    mib = film.stat().st_size / 2 ** 20
    span = max(2.0, part_mib / max(mib / secs, 1e-6) * 0.9)
    for _ in range(4):
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(film.resolve()), "-c", "copy",
                        "-f", "hls", "-hls_segment_type", "fmp4", "-hls_time", f"{span:.1f}", "-hls_playlist_type", "vod",
                        "-hls_fmp4_init_filename", "init.mp4", "-hls_segment_filename", str(out / "part-%03d.mp4"),
                        str(out / "film.m3u8")], check=True)
        parts = sorted(out.glob("part-*.mp4"))
        if parts and max(q.stat().st_size for q in parts) <= part_mib * 2 ** 20 * 1.12:
            break
        span *= 0.7
    else:
        raise SystemExit(f"walkfilm: the showcase's parts stay over {part_mib} MiB")
    (out / "film.m3u8").unlink()
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=level", "-of",
                        "csv=p=0", str(film)], capture_output=True, text=True)
    level = int((r.stdout.strip() or "40").split(",")[0])
    codecs = f'video/mp4; codecs="avc1.6400{level:02x}' + (',mp4a.40.2"' if has_audio(film) else '"')
    return {"init": "init.mp4", "parts": [q.name for q in parts], "secs": round(secs, 1), "mib": round(mib, 1),
            "codecs": codecs, "download_head": download_head(out, "init.mp4", [q.name for q in parts])}


def mp4_boxes(data: bytes):
    """The top-level boxes of an MP4: (type, offset, size, header size)."""
    i = 0
    while i + 8 <= len(data):
        size, kind = struct.unpack(">I4s", data[i:i + 8])
        head = 8
        if size == 1:
            size, head = struct.unpack(">Q", data[i + 8:i + 16])[0], 16
        elif size == 0:
            size = len(data) - i
        yield kind.decode("latin-1"), i, size, head
        i += size


def mdat_payloads(data: bytes) -> list[bytes]:
    return [data[i + h:i + n] for k, i, n, h in mp4_boxes(data) if k == "mdat"]


def fragment_runs(parts: list[bytes]) -> dict[int, list[int]]:
    """Each track's runs of samples in the parts, as (track: [(offset in the mdat payloads joined, samples), ...])."""
    runs: dict[int, list] = {}
    done = 0
    for data in parts:
        bs = list(mp4_boxes(data))
        for j, (k, i, n, h) in enumerate(bs):
            if k != "moof":
                continue
            mk, mi, mn, mh = next(b for b in bs[j + 1:] if b[0] == "mdat")
            pay = mi + mh   # where this mdat's payload starts in the part
            before = done + sum(b[2] - b[3] for b in bs[:j] if b[0] == "mdat")
            for tk, ti, tn, th in mp4_boxes(data[i + h:i + n]):
                if tk != "traf":
                    continue
                traf = data[i + h + ti + th:i + h + ti + tn]
                kids = {c[0]: traf[c[1]:c[1] + c[2]] for c in mp4_boxes(traf)}
                tf = kids["tfhd"]
                flags, tid = int.from_bytes(tf[9:12], "big"), struct.unpack(">I", tf[12:16])[0]
                base = struct.unpack(">Q", tf[16:24])[0] if flags & 1 else i
                for c in mp4_boxes(traf):
                    if c[0] != "trun":
                        continue
                    tr = traf[c[1]:c[1] + c[2]]
                    tflags, count = int.from_bytes(tr[9:12], "big"), struct.unpack(">I", tr[12:16])[0]
                    if not tflags & 1:
                        raise SystemExit("walkfilm: a part's run carries no data offset")
                    off = base + struct.unpack(">i", tr[16:20])[0]
                    runs.setdefault(tid, []).append((before + off - pay, count))
        done += sum(b[2] - b[3] for b in bs if b[0] == "mdat")
    return runs


def box(kind: str, body: bytes) -> bytes:
    return struct.pack(">I4s", 8 + len(body), kind.encode()) + body


def moov_pointing_at(moov: bytes, runs: dict[int, list], head_len: int) -> bytes:
    """The remux's moov with each track's chunks made its runs in the parts (stsc, co64), each offset head_len on."""
    def walk(kind: str, body: bytes, tid: int | None) -> bytes:
        if kind in ("moov", "trak", "mdia", "minf"):
            kids = [(k, body[i + h:i + n]) for k, i, n, h in mp4_boxes(body)]
            if kind == "trak":
                tk = next(b for k, b in kids if k == "tkhd")
                tid = struct.unpack(">I", tk[12:16] if tk[0] == 0 else tk[20:24])[0]
            return box(kind, b"".join(walk(k, b, tid) for k, b in kids))
        if kind != "stbl":
            return box(kind, body)
        rs = runs[tid]
        out = []
        for k, i, n, h in mp4_boxes(body):
            b = body[i + h:i + n]
            if k == "stsz" and sum(c for _, c in rs) != struct.unpack(">I", b[8:12])[0]:
                raise SystemExit(f"walkfilm: track {tid}'s samples in the parts are not the remux's")
            if k == "stsc":
                ent, last = [], None
                for no, (_, c) in enumerate(rs, 1):
                    if c != last:
                        ent.append(struct.pack(">III", no, c, 1))
                        last = c
                b = bytes(4) + struct.pack(">I", len(ent)) + b"".join(ent)
            if k in ("stco", "co64"):
                k, b = "co64", bytes(4) + struct.pack(">I", len(rs)) + b"".join(struct.pack(">Q", head_len + o)
                                                                                for o, _ in rs)
            out.append(box(k, b))
        return box("stbl", b"".join(out))
    return walk("moov", moov, None)


def download_head(out: Path, init: str, parts: list[str]) -> str:
    """The head of the film the page saves, dl-head.mp4: ftyp, moov (the whole length) and an mdat box header, from a
    plain remux of the parts with its chunk tables pointed at the parts' own sample runs. The page joins it with each
    part's mdat payloads in order, so the samples are stored once and the saved file is an ordinary MP4 a phone reads
    whole (the fragments joined show it only their first index's length)."""
    joined, plain = out / "joined.tmp.mp4", out / "plain.tmp.mp4"
    try:
        joined.write_bytes(b"".join((out / n).read_bytes() for n in [init, *parts]))
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(joined), "-c", "copy",
                        "-movflags", "+faststart", str(plain)], check=True)
        p = plain.read_bytes()
    finally:
        joined.unlink(missing_ok=True)
        plain.unlink(missing_ok=True)
    datas = [(out / n).read_bytes() for n in parts]
    runs = fragment_runs(datas)
    payload = sum(len(m) for d in datas for m in mdat_payloads(d))
    bs = {k: p[i + h:i + n] for k, i, n, h in mp4_boxes(p)}
    ftyp = box("ftyp", bs["ftyp"])
    moov = moov_pointing_at(bs["moov"], runs, 0)
    mdat_head = struct.pack(">I4sQ", 1, b"mdat", 16 + payload)
    head_len = len(ftyp) + len(moov) + len(mdat_head)
    moov = moov_pointing_at(bs["moov"], runs, head_len)
    for q in out.glob("dl-*"):
        q.unlink()
    (out / "dl-head.mp4").write_bytes(ftyp + moov + mdat_head)
    return "dl-head.mp4"


def rebuild_download(walk: str, films: Path | None = None) -> dict:
    """A showcase's download head made again from its playing parts, without re-encoding; film.json given it."""
    d = (films or FILMS) / "showcase" / walk
    man = json.loads((d / "film.json").read_text())
    man.pop("download", None)
    man["download_head"] = download_head(d, man["init"], man["parts"])
    (d / "film.json").write_text(json.dumps(man, indent=1))
    return man


FRAMECHECK_EVERY = 2.0   # seconds of kept footage between frames the eye-check reads (the recut of showcase-20261211b)
FRAMECHECK_GRID = (4, 6)


def frame_samples(sh: list[dict], every: float = FRAMECHECK_EVERY) -> list[dict]:
    """A frame every `every` seconds of each kept shot, numbered, with its time in the recording: what the eye-check
    reads. No image measure tells a lens pressed on a wall or a body from a close, dark or busy view (on the 70 frames
    of showcase-20261211b the best of edge, flat-colour, block-spread and sharpness measures was right on 71 %, the
    base rate 69 %), so an inspector's eye decides and the cut drops what it marks."""
    out = []
    for i, s in enumerate(sh):
        t = s["a"]
        while t < s["b"]:
            out.append({"id": len(out), "shot": i, "t": round(t, 2)})
            t += every
    return out


def drop_marked(sh: list[dict], samples: list[dict], bad: set[int]) -> tuple[list[dict], list[str]]:
    """The shots without the spans round each frame the eye-check marked (to halfway to its neighbours); a piece left
    under 1.5 s goes. A caption whose every piece went is folded into the next caption kept, so the story still
    follows; the captions folded are returned."""
    by: dict = {}
    for x in samples:
        by.setdefault(x["shot"], []).append(x)
    out, folded, carry = [], [], ""
    for i, s in enumerate(sh):
        xs = by.get(i, [])
        pieces, cur = [], None
        for j, x in enumerate(xs):
            a = s["a"] if j == 0 else (xs[j - 1]["t"] + x["t"]) / 2
            b = s["b"] if j == len(xs) - 1 else (x["t"] + xs[j + 1]["t"]) / 2
            if x["id"] in bad:
                pieces, cur = pieces + ([cur] if cur else []), None
            else:
                cur = [cur[0], b] if cur else [a, b]
        pieces += [cur] if cur else []
        cut_into = any(x["id"] in bad for x in xs)
        pieces = [q for q in pieces if q[1] - q[0] >= (1.5 if cut_into else 0.5)]
        cap = s["caption"]
        if not pieces:
            if cap and not any(o["caption"] == cap or (cap in (o["caption"] or "")) for o in out[-3:]) and cap not in carry:
                carry, folded = (carry + " " + cap).strip(), folded + [cap]
            continue
        if carry and cap and carry not in cap:
            cap = carry + " " + cap
        carry = ""
        out += [{**s, "a": round(a, 3), "b": round(b, 3), "caption": cap} for a, b in pieces]
    return out, folded


def framecheck_sheets(walk: str, sh: list[dict], out: Path | None = None) -> list[Path]:
    """The eye-check's numbered contact sheets of a showcase's planned cut (24 frames a sheet) and samples.json."""
    from PIL import Image, ImageDraw
    out = out or FILMS / walk / "framecheck"
    out.mkdir(parents=True, exist_ok=True)
    samples = frame_samples(sh)
    (out / "samples.json").write_text(json.dumps(samples))
    raw = FILMS / walk / "raw.mkv"
    cols, rows = FRAMECHECK_GRID
    sheets_made = []
    for p in range(0, len(samples), cols * rows):
        sheet = Image.new("RGB", (480 * cols, 270 * rows))
        for k, x in enumerate(samples[p:p + cols * rows]):
            f = out / f"{x['id']:04d}.jpg"
            if not f.exists():
                subprocess.run(["ffmpeg", "-v", "error", "-ss", str(x["t"]), "-i", str(raw), "-frames:v", "1", "-vf",
                                "scale=480:270", "-y", str(f)], check=True)
            im = Image.open(f)
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, 56, 20), fill=(0, 0, 0))
            d.text((4, 4), f"{x['id']:04d}", fill=(255, 255, 0))
            sheet.paste(im, ((k % cols) * 480, (k // cols) * 270))
        sheets_made.append(out / f"sheet-{p // (cols * rows):02d}.jpg")
        sheet.save(sheets_made[-1], quality=78)
    return sheets_made


def read_marks(d: Path) -> tuple[list[dict], set[int]] | None:
    """The eye-check's samples and the numbers it marked (framecheck/bad.txt: '<number> <why>' a line), or None when
    no eye-check was done."""
    if not (d / "samples.json").exists() or not (d / "bad.txt").exists():
        return None
    bad = {int(ln.split()[0]) for ln in (d / "bad.txt").read_text().splitlines() if ln.strip()[:1].isdigit()}
    return json.loads((d / "samples.json").read_text()), bad


def menu_named(events: list[dict], shot: dict, t0: float, state_of=None) -> set[str] | None:
    """The game menus the stills of a shot's moves show open (the hand plugin's `menus`)."""
    state_of = state_of or (lambda e: sidecar_state(str(e.get("label", "")), e["t"]))
    got: set[str] = set()
    read = False
    for e in events:
        if e.get("kind") == "move" and shot["a"] <= e["t"] - t0 <= shot["b"]:
            st = state_of(e) or {}
            read = read or "menus" in st
            got |= set(st.get("menus") or [])
    return got if read else None   # no still reports menus (a hand plugin built before it did): the walker's eye


SHOWS = {"barter": "BarterMenu", "training": "Training Menu", "talk": "Dialogue Menu", "book": "Book Menu",
         "container": "ContainerMenu"}


def film_verdict(sh: list[dict], report: list[dict], marks, events: list[dict], t0: float, state_of=None) -> dict:
    """Whether a showcase is fit to show, and why not: no eye-check read, a shot failing its report, a shot said to
    show a menu (`note --shows barter`) whose stills show another."""
    why = []
    if marks is None:
        why.append("no eye-check: run `walkfilm framecheck <walk>`, have an inspector mark framecheck/bad.txt, cut again")
    why += [f"shot {r['shot']}: {r['fail']}" for r in report if r["fail"]]
    for n, s in enumerate(sh, 1):
        want = SHOWS.get(s.get("shows") or "")
        if want:
            seen = menu_named(events, s, t0, state_of)
            if seen is not None and want not in seen:
                why.append(f"shot {n} says it shows {s['shows']} and its stills show {sorted(seen) or 'no menu'}: retake it")
    return {"fit": not why, "unfit": why}


def is_showcase(events: list[dict]) -> bool:
    return any(e.get("kind") == "start" and e.get("showcase") for e in events)


def cut_showcase(walk: str, events: list[dict], plan_only: bool = False):
    """The showcase film: every shot the walker's moves and notes keep, nothing cut to fit; film.mp4 whole beside the
    recording (the file to send the owner), and its parts for the page under showcase/."""
    d = FILMS / walk
    t0 = next(e["t_video"] for e in reversed(events) if e.get("kind") == "start" and "t_video" in e)
    raw = d / "raw.mkv"
    sh0 = shots(events, t0, probe_secs(raw))
    still = freezes(raw)
    sh = cut_shots(events, t0, sh0, still)
    if not sh:
        raise SystemExit("walkfilm: nothing logged to cut")
    for c in unsaid(events, sh):
        print(f"  WARNING: this caption is not in the film, all of its picture was cut out: {c}")
    if plan_only:
        return framecheck_sheets(walk, sh)
    marks = read_marks(d / "framecheck")
    folded: list[str] = []
    planned = len(sh)
    if marks:
        sh, folded = drop_marked(sh, *marks)
    report = shot_report(sh, still)
    out, part = d / "film.mp4", d / "film.part.mp4"
    render_showcase(raw, sh, part)
    probe_secs(part)
    part.replace(out)
    small = d / "film.page.mp4"
    render_page_copy(out, small)   # the page's copy is fitted to the size target; only film.mp4 is full quality
    man = {"walk": walk, "made": time.strftime("%Y-%m-%d %H:%M", time.gmtime(log_path(walk).stat().st_mtime)),
           "whole": str(out), "sound": has_audio(out), "shots": len(sh),
           **showcase_parts(small, FILMS / "showcase" / walk)}
    kept = sum(s["b"] - s["a"] for s in sh)
    moving = kept - sum(max(0.0, min(s["b"], fb) - max(s["a"], fa)) for s in sh for fa, fb in still)
    man.update({"kept_s": round(kept, 1), "moving_s": round(moving, 1),
                "pieces_planned": planned, "framecheck_marked": len(marks[1]) if marks else None,
                "captions_folded": folded, **film_verdict(sh, report, marks, events, t0)})
    (FILMS / "showcase" / walk / "film.json").write_text(json.dumps(man, indent=1))
    (FILMS / "showcase" / "latest").write_text(walk)
    for w_ in man["unfit"]:
        print(f"NOT FIT: {w_}")
    print(f"{out} {man['mib']} MiB, {man['secs']} s, {len(sh)} shots, 1080p {SHOW_FPS} fps; the page's copy in "
          f"{len(man['parts'])} parts under {FILMS / 'showcase' / walk}")
    return out


def copy_showcase(out: Path, films: Path | None = None) -> dict | None:
    """The latest showcase's init and parts copied to out/showcase/ for the page; its manifest, files relative to out."""
    import shutil
    films = films or FILMS
    latest = films / "showcase" / "latest"
    if not latest.exists():
        return None
    src = films / "showcase" / latest.read_text().strip()
    man = json.loads((src / "film.json").read_text())
    dst = out / "showcase"
    shutil.rmtree(dst, ignore_errors=True)
    dst.mkdir(parents=True)
    head = [man["download_head"]] if man.get("download_head") else []
    for f in [man["init"], *man["parts"], *head]:
        _laid(src / f, dst / f)
    return {**man, "init": f"showcase/{man['init']}", "parts": [f"showcase/{q}" for q in man["parts"]],
            **({"download_head": f"showcase/{head[0]}"} if head else {})}


def probe_secs(p: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=True)
    try:
        return float(r.stdout.strip())
    except ValueError:                           # a recording stopped hard has no duration in its header: its last frame
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time",
                            "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True)
        ts = [float(x) for x in r.stdout.split() if x.replace(".", "", 1).isdigit()]
        if not ts:
            raise SystemExit(f"walkfilm: the recording {p} holds no frames")
        return ts[-1]


def place_of(walk: str, events: list[dict]) -> str:
    named = [e["place"] for e in events if e.get("kind") == "start" and e.get("place")]
    if named:
        return named[-1]
    head, _, tail = walk.rpartition("-")
    return head if head and tail.isdigit() else walk


def known_places() -> set[str]:
    """The drafted places of the new world: each a folder of newworld/places with its place.json."""
    root = REPO / "newworld" / "places"
    return {p.name for p in root.iterdir() if (p / "place.json").exists() and "@" not in p.name} if root.is_dir() else set()


def place_for_start(walk: str, named: str | None) -> str:
    """The place a walk films: --place, else the <place>-<n> walk id. Anything else is refused at start, so no film
    can be filed under a name the Atlas does not know."""
    head, _, tail = walk.rpartition("-")
    place = named or (head if head and tail.isdigit() else None)
    if place not in known_places():
        raise SystemExit(f"walkfilm: {walk} names no known place ({place or 'none'}); start it with --place <place id>, "
                         "as in --place outpost-m13-m65")
    return place


QUESTS = REPO / "story" / "data" / "db" / "quest.jsonl"


NW_QUESTS = REPO / "newworld" / "story" / "quests"


@functools.lru_cache(maxsize=1)      # a hundred records: the work page asked five times, twenty seconds each
def _quest_rows(_stamp: tuple) -> list[dict]:
    """The story database's quests, then the new world's quest records (newworld/story/quests/<line>/<code>.yaml)."""
    try:
        rows = [json.loads(x) for x in QUESTS.read_text().splitlines() if x.strip()]
    except OSError:
        rows = []
    import yaml
    for f in sorted(NW_QUESTS.glob("*/*.yaml")):
        try:
            r = yaml.load(f.read_text(), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
        except (OSError, yaml.YAMLError):
            continue
        if isinstance(r, dict) and r.get("code"):
            rows.append({k: r.get(k) for k in ("id", "code", "title", "settlement")})
    return rows


def quest_rows() -> list[dict]:
    """_quest_rows of the files as they stand."""
    return _quest_rows(tuple((str(f), f.stat().st_mtime_ns) for f in [QUESTS, *sorted(NW_QUESTS.glob("*/*.yaml"))] if f.exists()))


def quest_row(code: str) -> dict | None:
    """A quest's record by its code (mn01, MN01) or its id (quest.mn.mn01)."""
    c = code.lower()
    return next((r for r in quest_rows() if r.get("code", "").lower() == c or r.get("id", "").lower() == c), None)


def quest_title(code: str) -> str:
    r = quest_row(code)
    return (r or {}).get("title") or code


def quest_for_start(named: str) -> str:
    r = quest_row(named)
    if not r:
        raise SystemExit(f"walkfilm: {named} is no quest of the story database (story/data/db/quest.jsonl); "
                         "give its code, as in --quest mn01")
    return r["code"].lower()


def quest_place(code: str) -> str | None:
    """Where a quest starts when --place is not given: its settlement, if a drafted place of that id."""
    r = quest_row(code) or {}
    last = (r.get("settlement") or "").rsplit(".", 1)[-1]
    return last if last in known_places() else None


def subject_of(walk: str, events: list[dict]) -> str:
    """What a film is filed under: quest-<code> for a quest's walk, else its place."""
    q = [e["quest"] for e in events if e.get("kind") == "start" and e.get("quest")]
    return f"quest-{q[-1]}" if q else place_of(walk, events)


def is_part(old: dict | None, walk: str, events: list[dict]) -> bool:
    """Whether this walk continues the subject's film: it says so (--continue), or its id is the first part's id and a
    letter (helstrom-3, helstrom-3b). A walk already among the parts is a re-cut of one."""
    if not old:
        return False
    walks = [p["walk"] for p in parts_of(old)]
    if walk in walks:
        return len(walks) > 1
    first = walks[0]
    return any(e.get("continue") for e in events if e.get("kind") == "start") or (
        walk.startswith(first) and len(walk) == len(first) + 1 and walk[-1].isalpha())


def parts_of(entry: dict) -> list[dict]:
    return entry.get("parts") or [{k: entry.get(k) for k in ("walk", "made", "secs", "shots", "mib", "sound")}]


def load_index(path: Path | None = None) -> dict:
    try:
        return json.loads((path or FILMS / "index.json").read_text())
    except (OSError, ValueError):
        return {}


def record(key: str, walk: str, meta: dict, films: Path | None = None, part: bool = False, **extra) -> dict:
    """File this walk's film under its subject (a place, or quest-<code>). A new walk replaces the subject's film and
    deletes the older one (its folder kept for its log); a part (`part`) is appended after the earlier parts, and
    re-cutting a part replaces just that part. The entry's own numbers are the whole film's."""
    films = films or FILMS
    idx = load_index(films / "index.json")
    old = idx.get(key)
    parts = parts_of(old) if old else []
    one = {"walk": walk, **meta}
    if part and parts:
        parts = [one if p["walk"] == walk else p for p in parts] if walk in [p["walk"] for p in parts] else parts + [one]
    else:
        for p in parts:
            if p["walk"] != walk:
                for f in ("film.mp4", "raw.mkv", "joined.mp4"):
                    (films / p["walk"] / f).unlink(missing_ok=True)
        parts = [one]
    tot = lambda k: round(sum(p.get(k) or 0 for p in parts), 2)
    idx[key] = {"walk": walk, "file": f"{parts[0]['walk']}/joined.mp4" if len(parts) > 1 else f"{walk}/film.mp4",
                "made": parts[-1].get("made"), "secs": round(tot("secs"), 1), "shots": int(tot("shots")),
                "mib": tot("mib"), "sound": all(p.get("sound") for p in parts), "parts": parts, **extra}
    tmp = films / "index.json.tmp"
    tmp.write_text(json.dumps(idx, indent=1, sort_keys=True) + "\n")
    tmp.replace(films / "index.json")
    return idx


def join(films: Path, entry: dict) -> Path:
    """The subject's parts joined in order into one film (the part films re-encoded to one size; sound only if every
    part has it). Written whole under another name, then renamed."""
    walks = [p["walk"] for p in parts_of(entry)]
    srcs = [films / w / "film.mp4" for w in walks]
    audio = all(has_audio(s) for s in srcs)
    ins = [x for s in srcs for x in ("-i", str(s.resolve()))]
    n = len(srcs)
    vs = "".join(f"[{i}:v]scale=-2:{HEIGHT},setsar=1,fps=15,format=yuv420p[v{i}];" for i in range(n))
    cat = "".join(f"[v{i}]" + (f"[{i}:a]" if audio else "") for i in range(n))
    g = vs + f"{cat}concat=n={n}:v=1:a={1 if audio else 0}[o]" + ("[oa]" if audio else "")
    sound = ["-map", "[oa]", "-c:a", "aac", "-ac", "1", "-b:a", f"{AUDIO_KBPS}k"] if audio else ["-an"]
    out = films / walks[0] / "joined.mp4"
    part = films / walks[0] / "joined.part.mp4"
    kbps = max(MIN_KBPS, min(MAX_KBPS, int(entry.get("mib", 1) * 8 * 1024 * 0.9 / max(entry.get("secs") or 1, 1))))
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *ins, "-filter_complex", g, "-map", "[o]", *sound,
                    "-c:v", "libx264", "-preset", "slow", "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.3)}k",
                    "-bufsize", f"{kbps * 2}k", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-f", "mp4", str(part)],
                   check=True)
    probe_secs(part)
    part.replace(out)
    return out


def cut(walk: str, target_mib: float = TARGET_MIB) -> Path:
    d = FILMS / walk
    events = [json.loads(x) for x in log_path(walk).read_text().splitlines() if x.strip()]
    if is_showcase(events):
        return cut_showcase(walk, events)
    t0 = next(e["t_video"] for e in reversed(events) if e.get("kind") == "start" and "t_video" in e)
    raw = d / "raw.mkv"
    dur = probe_secs(raw)
    still = freezes(raw)
    sh0 = shots(events, t0, dur)
    sh = cut_shots(events, t0, sh0, still)
    lost = unsaid(events, sh)
    sound = has_audio(raw)
    sh, kbps = fit(sh, target_mib, AUDIO_KBPS if sound else 0)
    nums = film_numbers(events, t0, dur, sh)
    nums["checks_dropped"] = list(fit.dropped)
    nums["captions_lost"] = lost
    for c in lost:
        print(f"  WARNING: this caption is not in the film, all of its picture was cut out: {c}")
    for c in nums["checks_dropped"]:
        print(f"  check left out whole (the film is at its size): {c[:100]}")
    nums["shots"] = shot_report(sh, still)
    for r in nums["shots"]:
        print(f"  shot {r['shot']}: kept {r['kept_s']} s, moving {r['moving_s']} s"
              + (f"; FAIL: {r['fail']}" if r["fail"] else "") + (f"; LONG: {r['long']}" if r["long"] else ""))
    if not sh:
        raise SystemExit("walkfilm: nothing logged to cut")
    out, part = d / "film.mp4", d / "film.part.mp4"   # written whole under another name, then renamed
    for _ in range(3):
        render(raw, sh, kbps, part)
        mib = part.stat().st_size / 2 ** 20
        if mib <= target_mib:
            break
        kbps = int(kbps * target_mib / mib * 0.9)
    probe_secs(part)                                  # reads whole before it replaces the film
    part.replace(out)
    made = time.strftime("%Y-%m-%d %H:%M", time.gmtime(log_path(walk).stat().st_mtime))
    secs = round(sum(s["b"] - s["a"] for s in sh), 1)
    (d / "film.json").write_text(json.dumps({"walk": walk, "made": made, "kbps": kbps, "secs": secs, "sound": sound,
                                             "numbers": nums, "shots": sh}, indent=1))
    print(f"walkfilm: kept {nums['kept_s']} s of {nums['recorded_s']} s in {nums['captions']} captions; dropped "
          f"{nums['dropped_uncaptioned_s']} s with no caption; {nums['console_cut_outs']} console uses cut out "
          f"({nums['console_s']} s), {nums['marked_cut_outs']} marked spans")
    mib = round(out.stat().st_size / 2 ** 20, 2)
    key = subject_of(walk, events)
    named = [e["place"] for e in events if e.get("kind") == "start" and e.get("place")]
    extra = {"quest": key[6:], **({"place": named[-1]} if named else {})} if key.startswith("quest-") else {}
    idx = record(key, walk, {"made": made, "secs": secs, "shots": len(sh), "mib": mib, "sound": sound}, FILMS,
                 is_part(load_index(FILMS / "index.json").get(key), walk, events), **extra)
    if len(parts_of(idx[key])) > 1:
        j = join(FILMS, idx[key])
        idx[key]["mib"] = round(j.stat().st_size / 2 ** 20, 2)
        record_mib(FILMS, key, idx[key]["mib"])
    print(f"{out} {mib} MiB, {secs} s, {len(sh)} shots, {'with' if sound else 'without'} sound; "
          f"now the latest film of {key}" + (f" ({len(parts_of(idx[key]))} parts joined)" if len(parts_of(idx[key])) > 1 else ""))
    return out


REACH = 20000.0   # units: a still within this of a place's arrival is at that place (the nearest two places lie 23,000 apart)


def place_spots(places: Path | None = None) -> dict[str, tuple[float, float]]:
    """Each drafted place's arrival (newworld/places/<place>/arrival.json), where its films begin."""
    root = places or REPO / "newworld" / "places"
    out = {}
    for f in sorted(root.glob("*/arrival.json")) if root.is_dir() else ():
        if "@" in f.parent.name:
            continue
        try:
            d = json.loads(f.read_text())
            out[f.parent.name] = (float(d["x"]), float(d["y"]))
        except (OSError, ValueError, KeyError):
            continue
    return out


def _room_key(name: str) -> str:
    import re
    return re.sub(r"[^0-9a-z]", "", name.lower().removeprefix("anp_"))


def place_rooms(places: Path | None = None) -> dict[str, str]:
    """Each room of the drafted places by its cell's name as the game shows it (ANP_<space>), to its place."""
    root = places or REPO / "newworld" / "places"
    return {_room_key(d.name): d.parent.parent.name for d in root.glob("*/spaces/*")
            if d.is_dir() and "@" not in d.parent.parent.name and d.name != "exterior"} if root.is_dir() else {}


def place_at(state: dict, spots: dict[str, tuple[float, float]], rooms: dict[str, str] | None = None) -> str | None:
    """The place a still was taken at: outside, the place whose arrival is nearest within REACH; in a room, the place
    whose room it is (else None: the place the walker went in from)."""
    pos = state.get("pos") or []
    if not state.get("worldspace"):
        return (rooms or {}).get(_room_key(str(state.get("cell") or "").split()[0])) if state.get("cell") else None
    if len(pos) < 2:
        return None
    best = min(spots.items(), key=lambda kv: (kv[1][0] - pos[0]) ** 2 + (kv[1][1] - pos[1]) ** 2, default=None)
    if best and ((best[1][0] - pos[0]) ** 2 + (best[1][1] - pos[1]) ** 2) ** 0.5 <= REACH:
        return best[0]
    return None


def still_states(stills: Path, t0: float, t1: float) -> list[tuple[float, str, dict]]:
    """(time taken, label, the game's state) of every still taken between t0 and t1 (hand.sh's sidecars)."""
    import datetime as _dt
    out = []
    for f in stills.glob("*.json") if stills.is_dir() else ():
        if not f.name[:1].isdigit() or not t0 - 60 <= f.stat().st_mtime <= t1 + 600:
            continue
        try:
            d = json.loads(f.read_text())
            t = _dt.datetime.fromisoformat(str(d["taken"]).rstrip("Z")[:26]).replace(tzinfo=_dt.timezone.utc).timestamp()
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if t0 <= t <= t1 and d.get("state"):
            out.append((t, f.stem.split("-", 1)[-1], d["state"]))
    return sorted(out, key=lambda x: x[0])


def auto_marks(events: list[dict], states: list[tuple[float, str, dict]], spots, rooms=None) -> list[dict]:
    """Where the walker was, from the session's own stills: a mark each time a still is at another place than the
    last (outside by its position, in a room by the room's place). The walker's marks stand over these (chapters)."""
    out, cur = [], None
    for t, _label, st in states:
        p = place_at(st, spots, rooms)
        if p and p != cur:
            out.append({"t": t, "kind": "mark", "place": p, "auto": True})
            cur = p
    return out


def chapters(events: list[dict]) -> list[dict]:
    """The session's chapters in order: each `mark` (or a start naming a place or quest) opens one, filed under its
    subject (a place, or quest-<code>), running to the next mark or the recording's end. Consecutive marks of one
    subject are one chapter. A mark found from the stills (`auto`) never ends a chapter the walker opened: a quest is
    filmed whole, wherever it goes, and a place's far edge can lie nearer another place's arrival than its own."""
    out: list[dict] = []
    for e in sorted((e for e in events if "t" in e), key=lambda e: e["t"]):
        if e.get("kind") not in ("mark", "start") or not (e.get("place") or e.get("quest")):
            continue
        if e.get("auto") and out and out[-1]["hand"]:
            continue
        key = f"quest-{e['quest']}" if e.get("quest") else e["place"]
        if out and out[-1]["subject"] == key:
            out[-1]["hand"] = out[-1]["hand"] or not e.get("auto")
            continue
        if out:
            out[-1]["b"] = e["t"]
        out.append({"subject": key, "a": e["t"], "b": float("inf"), "hand": not e.get("auto"),
                    **({"quest": e["quest"]} if e.get("quest") else {}),
                    **({"place": e["place"]} if e.get("place") else {})})
    return out


def filed_as_marked(events: list[dict], chs: list[dict]) -> dict[str, list[str]]:
    """Each place the session's stills lie nearest to while the walker's own mark said another: {place: the chapters
    that hold them}. The mark stands; this is said at the cut, for a walker who went on and marked nothing."""
    out: dict[str, list[str]] = {}
    for e in events:
        c = next((c for c in chs if e.get("auto") and c["hand"] and c["a"] <= e["t"] < c["b"]), None)
        if c and e["place"] not in (c["subject"], c.get("place")) and c["subject"] not in out.setdefault(e["place"], []):
            out[e["place"]].append(c["subject"])
    return out


def subject_events(events: list[dict], chs: list[dict], subject: str) -> list[dict]:
    """The events inside a subject's chapters (its notes, moves and cards), each chapter's mark among them."""
    spans = [(c["a"], c["b"]) for c in chs if c["subject"] == subject]
    return [e for e in events if "t" in e and any(a <= e["t"] < b for a, b in spans)]


def clip_to_chapters(sh: list[dict], chs: list[dict], subject: str, t0: float) -> list[dict]:
    """Shots cut to the subject's own chapters (the recording's seconds): a shot runs to the next event of the subject
    alone, which may lie past other subjects' chapters (the camp's last note before the walker went to Helstrom ran
    on to the camp's next note, 30 minutes of other places' footage under its caption)."""
    spans = [(c["a"] - t0, c["b"] - t0) for c in chs if c["subject"] == subject]
    out = []
    for x in sh:
        for a, b in spans:
            lo, hi = max(x["a"], a), min(x["b"], b)
            if hi - lo >= 0.5:
                out.append({**x, "a": round(lo, 3), "b": round(hi, 3)})
    return out


def cut_time(sh: list[dict], x: float) -> float | None:
    """Where the recording's second x falls in the cut film: the seconds of the shots before it, and into its shot;
    a moment between shots falls at the next shot's start; None after the last."""
    t = 0.0
    for s in sh:
        if x < s["b"]:
            return round(t + max(0.0, x - s["a"]), 2)
        t += s["b"] - s["a"]
    return None


PAGE = Path(os.environ.get("ARGONIA_PROJECTION_OUT", Path.home() / ".argonia" / "projection"))   # the dashboard's folder
CUT_DONE = "cut.done"   # in a session's first part's folder: its films are cut and on the page


def cut_job(walk: str, run=subprocess.run) -> str:
    """A session's cut started as a job of its own, in the background, under the machine's memory admission: the
    films (one per place and per quest, every part joined) are cut and copied into the page's film folder, and the
    board is told which films changed. Nothing is left for the walker to run. Returns the job's name."""
    name = f"film-cut-{walk}"
    py = Path.home() / ".argonia" / "venv" / "bin" / "python"
    py = str(py) if py.exists() else sys.executable
    run([str(REPO / "tooling" / "job_guard.sh"), "run", name, "--", py, "-m", "tools.places.heavy_lock", "run",
         "--kind", "film cut", "--world", "none", "--", py, "-m", "tools.ingame.walkfilm", "cut", walk,
         "--publish"], cwd=str(REPO), capture_output=True, text=True)
    # waited for: job_guard returns once the job's own unit runs; a child left running dies with the caller's unit
    # when the stop itself ran as a job (2026-12-09: the 17:32 session's cut never started)
    return name


def uncut_sessions(films: Path | None = None) -> list[str]:
    """Sessions recorded and fetched (every part stopped) whose films were never cut: each is cut by its own job."""
    films = films or FILMS
    cur = CURRENT.read_text().strip() if CURRENT.exists() else ""
    out = []
    for d in sorted(films.glob("session-*")):
        if not d.is_dir() or d.name[-1].isalpha() or "--" in d.name or (d / CUT_DONE).exists():
            continue
        parts = [d.name] + sorted(p.name for p in films.glob(f"{d.name}[b-z]") if p.is_dir())
        if cur and cur.rstrip("bcdefghijklmnopqrstuvwxyz") == d.name:
            continue   # still recording: cut when it stops
        if any((films / w / "raw.mkv").exists() or (films / w / "seg").is_dir() for w in parts):
            out.append(d.name)
    return out


def publish(walk: str, outs: list[Path], page: Path | None = None, wake=None) -> list[str]:
    """The cut films copied into the page's film folder with the page's list of them (tooling/projection.py), and the
    board and the lead told which films changed (the lead publishes the page). Returns the page's changed files."""
    page = page or PAGE
    subjects = [o.parent.name.split("--", 1)[1] for o in outs]
    r = subprocess.run([sys.executable, str(REPO / "tooling" / "projection.py"), "--out", str(page), "--no-history"],
                       cwd=str(REPO), capture_output=True, text=True)
    files = [str(page / "film" / f"{k}.mp4") for k in subjects]
    made = []
    for o in outs:   # the backstop of the walker's own reading: every frame of the film read by an inspector
        try:
            made += [x["sheet"] for x in sheets(o)]
        except (subprocess.CalledProcessError, OSError):
            pass
    line = (f"films of {walk} cut and on the page's folder ({', '.join(subjects) or 'none'}): {' '.join(files)}"
            + ("" if r.returncode == 0 else f"; the page was not remade ({(r.stderr or r.stdout).strip()[-160:]})")
            + (f"; contact sheets for an inspector each (no brief but the kind of place; its findings go onto the "
               f"cards they belong to): {' '.join(sorted({str(Path(m).parent) for m in made}))}" if made else "")
            + f"; once they are read, `python -m tools.ingame.walkfilm inspected {walk}` deletes the raw recording")
    print(line)
    (wake or _wake)(line)
    board_poke(f"films changed: {', '.join(subjects)}")
    (FILMS / walk / CUT_DONE).write_text(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n")
    return files


def restore(key: str, walk: str, src: Path, films: Path | None = None) -> dict:
    """A subject's earlier film put back as its latest (a copy of it, from the page): laid in its walk's folder, its
    entry made again from that walk's own film.json (its date, length and shots), the newer film it replaces dropped."""
    import shutil
    films = films or FILMS
    meta = json.loads((films / walk / "film.json").read_text())
    shutil.copy2(src, films / walk / "film.mp4")
    extra = {"quest": key[6:]} if key.startswith("quest-") else {}
    return record(key, walk, {"made": meta.get("made"), "secs": meta.get("secs"), "shots": len(meta.get("shots") or []),
                              "mib": round((films / walk / "film.mp4").stat().st_size / 2 ** 20, 2),
                              "sound": meta.get("sound", False)}, films, **extra)[key]


SHEET_EVERY, SHEET_GRID = 4.0, (3, 3)   # a frame every 4 s of the film; nine 640-wide frames a sheet, each readable


def sheets(film: Path, out: Path | None = None, every: float = SHEET_EVERY, run=subprocess.run) -> list[dict]:
    """A film's contact sheets: one frame every `every` seconds, nine to a sheet (3 by 3, 640 wide each), for an
    inspector to read the whole frame of everything the walk showed, not only the row it was checking. Each sheet
    with the film time of each of its frames, written to sheets.json beside them."""
    out = out or film.parent / "sheets"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("sheet-*.jpg"):
        old.unlink()
    cols, rows = SHEET_GRID
    # the pictures are chosen here by number, so each cell's time is its own picture's
    pts, fps = frame_times(film)
    picks = [bisect_left(pts, k * every - 0.5 / fps) for k in range(int(pts[-1] // every) + 1)]
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(film), "-vf",
         f"select='{'+'.join(f'eq(n,{i})' for i in picks)}',scale=640:-2,tile={cols}x{rows}:padding=4:color=white",
         "-fps_mode", "vfr", "-q:v", "3", str(out / "sheet-%02d.jpg")], check=True)
    got = []
    for n, f in enumerate(sorted(out.glob("sheet-*.jpg"))):
        got.append({"sheet": str(f), "frames": "left to right, top to bottom",
                    "times_s": [round(pts[i], 1) for i in picks[n * cols * rows:(n + 1) * cols * rows]]})
    (out / "sheets.json").write_text(json.dumps(got, indent=1))
    return got


WALK_LOGS = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state")) / "walk-logs"
GAME_LOGS = r"$env:USERPROFILE\Documents\My Games\Skyrim Special Edition"


def repeats(text: str, top: int = 10) -> list[tuple[int, str]]:
    """A log's most repeated lines, numbers and hex ids made alike so one error at many forms counts as one."""
    import collections
    import re
    c = collections.Counter(re.sub(r"0x[0-9A-Fa-f]+|\b[0-9A-F]{6,8}\b|\d+", "#", ln.strip())[:200]
                            for ln in text.splitlines() if ln.strip())
    return [(n, ln) for ln, n in c.most_common(top) if n > 1]


def keep_logs(session: str, run=None, get=None) -> dict:
    """The session's game logs kept off the play machine when its walk stops: the Papyrus log, the SKSE log and
    every plugin's log, copied under ~/.argonia/state/walk-logs/<session>/ (the files, never in the repository), with
    summary.json beside them: each log's size and its most repeated lines, the evidence for the game's memory."""
    import shutil
    run = run or (lambda cmd: subprocess.run([str(RUN), "ps", cmd], capture_output=True, text=True).stdout)
    get = get or (lambda src, dst: subprocess.run([str(RUN), "get", src, str(dst)], capture_output=True).returncode)
    d = WALK_LOGS / session
    d.mkdir(parents=True, exist_ok=True)
    run(f'$z="C:\\argonia\\logs\\walk-logs.zip"; Remove-Item $z -EA SilentlyContinue; '
        f'Compress-Archive -Force -DestinationPath $z -Path "{GAME_LOGS}\\Logs\\Script\\Papyrus.*.log",'
        f'"{GAME_LOGS}\\SKSE\\*.log" -EA SilentlyContinue')
    z = d / "walk-logs.zip"
    if get("C:/argonia/logs/walk-logs.zip", z) != 0 or not z.exists():
        return {"kept": False, "why": "the logs could not be fetched from the play machine"}
    shutil.unpack_archive(str(z), str(d))
    z.unlink()
    summary = {}
    for f in sorted(p for p in d.rglob("*.log")):
        t = f.read_text(errors="replace")
        summary[f.name] = {"bytes": f.stat().st_size, "lines": t.count("\n"), "repeats": repeats(t)}
    (d / "summary.json").write_text(json.dumps(summary, indent=1))
    return {"kept": True, "dir": str(d), "logs": len(summary)}


def _wake(line: str) -> None:
    w = Path.home() / ".argonia" / "state" / "agent-wake-pending"
    w.parent.mkdir(parents=True, exist_ok=True)
    with w.open("a") as h:
        h.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} job film-cut: {line}\n")


def session_parts(walk: str) -> list[str]:
    """A session's recordings in order: the first, then each part started again after the recorder stopped
    (<walk>b, <walk>c ...)."""
    return [walk] + sorted(p.name for p in FILMS.glob(f"{walk}[b-z]") if p.is_dir())


def concat(parts: list[Path], out: Path) -> None:
    """Films rendered with the same settings joined in order without encoding them again."""
    if len(parts) == 1:
        parts[0].replace(out)
        return
    lst = out.with_suffix(".txt")
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    lst.unlink()
    for p in parts:
        p.unlink(missing_ok=True)


def cut_session(walk: str, target_mib: float = TARGET_MIB, render_fn=None, concat_fn=None,
                stills: Path | None = None, spots=None, only: list[str] | None = None) -> list[Path]:
    """A session's recording (every part of it) cut by its chapters: one film per place and per quest, filed under its
    subject and replacing its last film, each card begun in it a chapter of the film with its caption. Where the walker
    marked nothing, the place is found from the session's own stills (auto_marks)."""
    parts = []
    for w in session_parts(walk):
        evs = [json.loads(x) for x in log_path(w).read_text().splitlines() if x.strip()] if log_path(w).exists() else []
        t0 = next((e["t_video"] for e in reversed(evs) if e.get("kind") == "start" and "t_video" in e), None)
        if t0 is None and (FILMS / w / "t0").exists():   # a part cut off by a crash before its stop: its start time
            t0 = float((FILMS / w / "t0").read_text().strip().lstrip("\ufeff"))
        raw = FILMS / w / "raw.mkv"
        if not raw.exists() and (FILMS / w / "seg").is_dir():   # its pieces copied off as they closed, joined now
            raw = assemble(FILMS / w)
        if t0 is None or not raw.exists():
            continue
        secs = probe_secs(raw)
        parts.append({"walk": w, "events": evs, "t0": t0, "raw": raw, "secs": secs, "still": freezes(raw),
                      "sound": has_audio(raw)})
    if not parts:
        raise SystemExit(f"walkfilm: {walk} has no fetched recording to cut")
    events = [e for p in parts for e in p["events"]]
    span = (parts[0]["t0"], parts[-1]["t0"] + parts[-1]["secs"])
    events += auto_marks(events, still_states(stills or STILLS, *span), spots if spots is not None else place_spots(),
                         place_rooms() if spots is None else {})
    chs = chapters(events)
    if not chs:
        raise SystemExit(f"walkfilm: {walk} has no chapter (no place entered, no quest begun, no still at a place): "
                         f"mark one with `walkfilm mark <place>` and cut again")
    from tools.ingame import walkrecord
    seen = {c["subject"] for c in chs}
    near = filed_as_marked(events, chs)
    for p, held in near.items():
        print(f"walkfilm: stills nearest {p} are filed under {', '.join(held)}, as marked")
    for p, cards in unmarked(chs, span, walkrecord.read()).items():
        how = (f"it was walked through: `walkfilm cut {walk} --only {p}` keeps its film" if p in seen
               else f"its footage is in the film of {', '.join(near[p])}, the last mark before it" if p in near
               else "no still of this session is there")
        print(f"walkfilm: WARNING: {p} has cards in this walk ({', '.join(cards[:4])}) and no chapter begun or marked; {how}")
    d = FILMS / walk
    (d / "chapters.json").write_text(json.dumps(chs, indent=1, default=str))
    sound = all(p["sound"] for p in parts)
    outs = []
    shown: list[dict] = []
    for key in dict.fromkeys(c["subject"] for c in chs):
        if only and key not in only:
            continue
        tagged = []
        for n, p in enumerate(parts):
            evs = subject_events(p["events"] + [e for e in events if e.get("auto")], chs, key)
            sh0 = clip_to_chapters(shots(evs, p["t0"], p["secs"]), chs, key, p["t0"])
            tagged += [{**x, "part": n} for x in cut_shots(p["events"], p["t0"], sh0, p["still"])]
        shown += tagged
        # the newest part's checks (the walk of the latest update) fill the budget first, whole, in walk order; an older
        # part's are in only where room is left
        sh, kbps = fit(sorted(tagged, key=lambda x: -x["part"]), target_mib, AUDIO_KBPS if sound else 0)
        for c in fit.dropped:
            print(f"  {key}: check left out whole (the film is at its size): {c[:100]}")
        if not sh:
            continue
        sub = FILMS / f"{walk}--{key}"
        sub.mkdir(parents=True, exist_ok=True)
        out = sub / "film.mp4"
        for _ in range(3):
            pieces = []
            for n, p in enumerate(parts):
                mine = [x for x in sh if x["part"] == n]
                if mine:
                    pieces.append(sub / f"part-{n}.mp4")
                    (render_fn or render)(p["raw"], mine, kbps, pieces[-1])
            joined = sub / "film.part.mp4"
            (concat_fn or concat)(pieces, joined)
            mib = joined.stat().st_size / 2 ** 20
            if mib <= target_mib:
                break
            kbps = int(kbps * target_mib / mib * 0.9)
        joined.replace(out)
        made = time.strftime("%Y-%m-%d %H:%M", time.gmtime(log_path(parts[-1]["walk"]).stat().st_mtime))
        length = round(sum(x["b"] - x["a"] for x in sh), 1)
        cards, before = [], 0.0
        for n, p in enumerate(parts):
            mine = [x for x in sh if x["part"] == n]
            for e in p["events"]:
                if e.get("kind") == "card" and any(c["subject"] == key and c["a"] <= e["t"] < c["b"] for c in chs):
                    at = cut_time(mine, e["t"] - p["t0"])
                    cards.append({"card": e["card"], "title": e.get("title") or e["card"],
                                  "at": None if at is None else round(before + at, 2)})
            before += sum(x["b"] - x["a"] for x in mine)
        (sub / "film.json").write_text(json.dumps({"walk": walk, "subject": key, "made": made, "kbps": kbps,
                                                   "secs": length, "sound": sound, "shots": sh, "chapters": cards},
                                                  indent=1))
        prev = load_index(FILMS / "index.json").get(key) or {}
        # filmed on purpose (a walker's mark or start, or a card begun): always its latest film. Only a pass through
        # found from the stills alone never replaces a film (the 2026-12-09 cut's 60 s pass through outpost m13)
        if prev and not filmed(chs, key, cards) and key not in (only or ()):
            print(f"walkfilm: {walk}'s cut of {key} is a pass through found from the stills ({length} s): dropped; "
                  f"its film of {prev.get('made')} stays")
            import shutil
            shutil.rmtree(sub, ignore_errors=True)
            continue
        ch = next(c for c in chs if c["subject"] == key)
        extra = {"quest": key[6:], **({"place": ch["place"]} if ch.get("place") else {})} if key.startswith("quest-") else {}
        record(key, f"{walk}--{key}", {"made": made, "secs": length, "shots": len(sh),
                                       "mib": round(out.stat().st_size / 2 ** 20, 2), "sound": sound}, FILMS, **extra)
        print(f"{out} {length} s, {len(sh)} shots, {len(cards)} cards; now the latest film of {key}")
        outs.append(out)
    for c in unsaid(events if not only else [e for k in only for e in subject_events(events, chs, k)], shown):
        print(f"walkfilm: WARNING: this caption is in no film, all of its picture was cut out or it was said before any mark: {c}")
    return outs


def filmed(chs: list[dict], key: str, cards: list | None = None) -> bool:
    """A subject the walker filmed on purpose: a chapter of it opened by hand (`walkfilm mark`, a start, `walklist
    begin`), or a card of it begun. Its cut is its film, however short."""
    return bool(cards) or any(c["subject"] == key and c.get("hand", True) for c in chs)


def unmarked(chs: list[dict], span: tuple[float, float], rec: dict | None) -> dict[str, list[str]]:
    """The places with a card in this session's walk record that no chapter opened by hand holds: {place: its cards}.
    Its film would be dropped as a pass through (Castle Giovesse, 2026-12-23: walked with no card begun, no mark)."""
    import calendar
    if not rec or not rec.get("started"):
        return {}
    at = lambda s: calendar.timegm(time.strptime(s[:19], "%Y-%m-%dT%H:%M:%S"))
    if at(rec["started"]) > span[1] or (rec.get("ended") and at(rec["ended"]) < span[0]):   # another walk's record
        return {}
    hand = {c.get("place") or c["subject"] for c in chs if c.get("hand", True)}
    out: dict[str, list[str]] = {}
    for x in rec.get("steps") or []:
        p = x.get("place")
        if p and p not in hand and not x.get("quest") and x["card"] not in out.get(p, []):
            out.setdefault(p, []).append(x["card"])
    return out


def discarded(walk: str, films: Path | None = None) -> str | None:
    """The reason a session's owed films were discarded (its log's `discard` event), or None."""
    lp = (films or FILMS) / walk / "log.jsonl"
    why = None
    if lp.exists():
        for ln in lp.read_text().splitlines():
            try:
                e = json.loads(ln)
            except ValueError:
                continue
            if e.get("kind") == "discard" and str(e.get("why", "")).strip():
                why = e["why"].strip()
    return why


def owed(walk: str | None = None, films: Path | None = None) -> list[str]:
    """The places and quests a cut session filmed on purpose whose latest film is not from that session."""
    films = films or FILMS
    walk = walk or latest_session()
    if not walk:
        return []
    if discarded(walk, films):   # the owner's rule: a film that can never be cut is not owed; the reason is in the log
        return []
    f = films / walk / "chapters.json"
    if not f.exists():   # cut with no chapter written (nothing filmed on purpose), or not cut yet
        return [] if (films / walk / CUT_DONE).exists() else [f"{walk} (not cut yet)"]
    chs = json.loads(f.read_text())
    idx = load_index(films / "index.json")
    keys = dict.fromkeys(c["subject"] for c in chs if c.get("hand", True))
    return [k for k in keys if not str((idx.get(k) or {}).get("walk", "")).startswith(f"{walk}--")]


def record_mib(films: Path, key: str, mib: float) -> None:
    idx = load_index(films / "index.json")
    idx[key]["mib"] = mib
    tmp = films / "index.json.tmp"
    tmp.write_text(json.dumps(idx, indent=1, sort_keys=True) + "\n")
    tmp.replace(films / "index.json")


# --- the pages' copies ----------------------------------------------------------------------------------------------

def whole(p: Path) -> bool:
    """Whether a film reads to its end (ffprobe finds its duration): a film still being written does not."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    try:
        return r.returncode == 0 and float(r.stdout.strip()) > 0
    except ValueError:
        return False


def _laid(src: Path, dst: Path) -> None:
    """A film beside the page as a second name of the same file: a copy was 205 MB at every build of the page."""
    import shutil
    dst.unlink(missing_ok=True)
    try:
        os.link(src, dst)
    except OSError:      # another disk
        shutil.copy2(src, dst)


def copy_latest(out: Path, films: Path | None = None, say=print) -> dict[str, dict]:
    """Each subject's (place's or quest's) latest film copied to out/<key>.mp4, only once it reads whole; a film that does not keeps the
    copy already there (said). {place: {file, made, secs, shots, mib, sound}}, file relative to out."""
    films = films or FILMS
    got = {}
    for place, e in sorted(load_index(films / "index.json").items()):
        src, dst = films / e["file"], out / f"{place}.mp4"
        if src.exists() and whole(src):
            out.mkdir(parents=True, exist_ok=True)
            tmp = dst.with_suffix(".part")
            _laid(src, tmp)
            os.replace(tmp, dst) if not (dst.exists() and dst.samefile(tmp)) else tmp.unlink()
        elif dst.exists():
            say(f"walkfilm: {src} does not read whole; the page keeps its last copy of {place}'s film")
        else:
            say(f"walkfilm: {src} does not read whole; {place} has no film on the page")
            continue
        got[place] = {"file": f"{place}.mp4", "parts": len(parts_of(e)), "quest": e.get("quest"), "starts_in": e.get("place"),
                      **{k: e.get(k) for k in ("made", "secs", "shots", "mib", "sound")}}
    for old in out.glob("*.mp4") if out.exists() else ():
        if old.stem not in got:
            old.unlink()
    return got


def key(films: Path | None = None) -> str:
    """What the pages show of the films (each place's latest walk and its date), for the Atlas's state hash."""
    return json.dumps({p: [[x["walk"] for x in parts_of(e)], e["made"]] for p, e in load_index((films or FILMS) / "index.json").items()}, sort_keys=True)


# --- the recording on the play machine ----------------------------------------------------------------------------

def remote_start(walk: str, showcase: bool = False) -> None:
    # ddagrab of the game's screen, scaled to 720p at 15 fps, written as Matroska so a hard stop still leaves a
    # playable file; NVENC where a one-frame test encode works (the listed
    # encoder can still refuse an old driver), else x264 at its lightest so the game keeps its frame rate
    ps = (f"New-Item -ItemType Directory -Force {REMOTE} | Out-Null; $ff='{FF}'; "
          f"& $ff -hide_banner -loglevel quiet -f lavfi -i nullsrc=s=256x256 -frames:v 1 -c:v h264_nvenc -f null - 2>$null; "
          + ("$enc = if ($LASTEXITCODE -eq 0) { '-c:v h264_nvenc -preset p4 -rc vbr -cq 19 -b:v 0 -maxrate 40M -bufsize 80M' } "
             "else { '-c:v libx264 -preset ultrafast -crf 18' }; " if showcase else
             "$enc = if ($LASTEXITCODE -eq 0) { '-c:v h264_nvenc -preset p1 -b:v 6M' } "
             "else { '-c:v libx264 -preset ultrafast -crf 26' }; ") +
          # the sound: the first dshow audio device that hears what the machine plays, else none (said in .audio)
          f"$devs = & $ff -hide_banner -list_devices true -f dshow -i dummy 2>&1 | Select-String '\"(.+)\" \\(audio\\)' | "
          "ForEach-Object { $_.Matches[0].Groups[1].Value }; "
          f"$mix = $devs | Where-Object {{ $d = $_; @({', '.join(repr(n) for n in STEREO_MIX)}) | Where-Object {{ $d -like \"*$_*\" }} }} | Select-Object -First 1; "
          f"$snd = if ($mix) {{ \"-f dshow -i audio=`\"$mix`\" \" }} else {{ '' }}; "
          f"$sc = if ($mix) {{ '-c:a aac -b:a {SHOW_AUDIO_KBPS if showcase else 96}k' }} else {{ '' }}; "
          f"$(if ($mix) {{ \"sound: $mix\" }} else {{ \"silent: no capture device hears the game (devices: $($devs -join ', '))\" }}) | Set-Content {REMOTE}/{walk}.audio; "
          f"$a = \"-hide_banner -loglevel error -y -f lavfi -i ddagrab=output_idx=0:draw_mouse=0:framerate={SHOW_FPS if showcase else 15},hwdownload,format=bgra "
          f"$snd-map 0:v $(if ($mix) {{ '-map 1:a' }}) -vf {'format=yuv420p' if showcase else 'scale=-2:720,format=yuv420p'} $enc -g {GOP * 2 if showcase else GOP} $sc "
          # short segments, each closed in turn and listed in the csv as it closes: a crash loses only the open one
          f"-f segment -segment_time {SEGMENT_SECS} -segment_format matroska -reset_timestamps 1 "
          f"-segment_list {REMOTE}/{walk}.csv -segment_list_type csv -segment_list_flags +live {REMOTE}/{walk}_%04d.mkv\"; "
          f"[math]::Round(((Get-Date).ToUniversalTime() - [datetime]'1970-01-01').TotalSeconds, 3) | Set-Content {REMOTE}/{walk}.t0; "
          f"(Start-Process $ff -ArgumentList $a -WindowStyle Hidden -RedirectStandardError {REMOTE}/{walk}.err -PassThru).Id | Set-Content {REMOTE}/{walk}.pid")
    subprocess.run([str(RUN), "desktop", ps], env={**os.environ, "DESKTOP_JOB": "walkfilm"}, check=True)


SEGMENT_SECS = 180   # the recording is closed and copied off in pieces this long: a crash loses at most one
GOP = 150            # a key frame every 10 s at 15 fps, so each piece starts near its time


def to_fetch(listing: str, have: set[str], closing: bool = False) -> list[str]:
    """The pieces to copy off: each the recorder's list names as closed (`name,start,end` rows), and at a stop or after a
    crash every piece the machine holds (the last one too, cut short), that this machine does not have yet."""
    names = []
    for ln in listing.splitlines():
        n = ln.strip().split(",")[0].strip().lstrip("\ufeff")
        if n.endswith(".mkv") and n not in names:
            names.append(n.rsplit("/", 1)[-1].rsplit("\\", 1)[-1])
    return [n for n in (sorted(names) if closing else names) if n not in have]


def sync(walk: str, closing: bool = False) -> list[str]:
    """Copy the recording's closed pieces off the play machine (all of them when closing), into <walk>/seg/, and the
    start time; run after every judged step, so the film on the build VM is never more than one piece behind."""
    d = FILMS / walk / "seg"
    d.mkdir(parents=True, exist_ok=True)
    cmd = (f"Get-ChildItem {REMOTE}/{walk}_*.mkv -EA SilentlyContinue | % {{ $_.Name }}" if closing else
           f"Get-Content {REMOTE}/{walk}.csv -EA SilentlyContinue")
    listing = subprocess.run([str(RUN), "ps", cmd], capture_output=True, text=True).stdout
    got = []
    for n in to_fetch(listing, {p.name for p in d.glob("*.mkv")}, closing):
        part = d / (n + ".part")
        if subprocess.run([str(RUN), "get", f"{REMOTE}/{n}", str(part)]).returncode == 0 and part.exists():
            part.replace(d / n)
            got.append(n)
    if not (FILMS / walk / "t0").exists():
        subprocess.run([str(RUN), "get", f"{REMOTE}/{walk}.t0", str(FILMS / walk / "t0")])
    return got


def assemble(d: Path) -> Path:
    """The pieces copied off joined in order into raw.mkv, without encoding them again."""
    segs = sorted((d / "seg").glob("*.mkv"))
    raw = d / "raw.mkv"
    if not segs:
        return raw
    lst = d / "seg" / "list.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in segs))
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", str(raw)], check=True)
    drop_pieces(d)
    return raw


def drop_pieces(d: Path) -> bool:
    """The copied-off pieces deleted once raw.mkv holds them (the same film twice otherwise: 13 GB on 2026-12-10);
    kept when raw.mkv is missing or smaller than nine tenths of them."""
    import shutil
    segs = sorted((d / "seg").glob("*.mkv"))
    raw = d / "raw.mkv"
    if not segs or not raw.exists() or raw.stat().st_size < 0.9 * sum(p.stat().st_size for p in segs):
        return False
    if CURRENT.exists() and CURRENT.read_text().strip() == d.name:   # still recording: its pieces say what is fetched
        return False
    shutil.rmtree(d / "seg", ignore_errors=True)
    return True


INSPECTED = "inspected.done"   # in a session's first part's folder: every film's contact sheets read by an inspector


def log_chapters(walk: str, films: Path | None = None, stills: Path | None = None, spots=None) -> list[str]:
    """What an uncut session filmed (each place and quest), from the logs of its parts and the stills taken in its time."""
    films = films or FILMS
    evs = [json.loads(x) for w in [walk] + sorted(p.name for p in films.glob(f"{walk}[b-z]") if p.is_dir())
           if (films / w / "log.jsonl").exists() for x in (films / w / "log.jsonl").read_text().splitlines() if x.strip()]
    ts = [e["t"] for e in evs if "t" in e]
    if ts:
        evs += auto_marks(evs, still_states(stills or STILLS, min(ts), max(ts)), spots if spots is not None else place_spots(),
                          place_rooms() if spots is None else {})
    return list(dict.fromkeys(c["subject"] for c in chapters(evs)))


def inspected(walk: str, films: Path | None = None, discard: str | None = None) -> list[Path]:
    """A cut session whose films the inspectors have read: its raw recordings deleted (a re-cut needs them, and after
    the read none is owed). Refused while a place or quest it filmed has no film from it (`owed`), unless `discard`
    gives the reason, written to the session's log. Returns what was deleted."""
    import shutil
    films = films or FILMS
    if not (films / walk / CUT_DONE).exists():
        if not (discard or "").strip():
            raise SystemExit(f"walkfilm: {walk} is not cut yet; its raw recording stays until it is")
        there = log_chapters(walk, films)   # none in a session that crashed at the menu: the cut can make nothing of it
        if there:
            raise SystemExit(f"walkfilm: {walk} is not cut yet and was at {', '.join(there)}: cut it first")
    missing = owed(walk, films)
    if missing and not (discard or "").strip():
        raise SystemExit(f"walkfilm: {walk} filmed {', '.join(missing)} but none has a film from it: cut it again "
                         f"(`walkfilm cut {walk}`), or `inspected {walk} --discard \"<why>\"`; the raw recording stays")
    if missing:
        append(walk, {"kind": "discard", "why": discard.strip(), "owed": missing, "t": time.time()})
    gone = []
    cur = (films / "current").read_text().strip() if (films / "current").exists() else ""
    for w in [walk] + sorted(p.name for p in films.glob(f"{walk}[b-z]") if p.is_dir()):
        if w == cur:   # the part recording now: its pieces are still being copied off, and no cut holds them yet
            continue
        for f in (films / w / "raw.mkv", films / w / "seg"):
            if f.exists():
                shutil.rmtree(f) if f.is_dir() else f.unlink()
                gone.append(f)
    (films / walk / INSPECTED).write_text(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n")
    return gone


def remote_stop(walk: str, d: Path) -> float:
    subprocess.run([str(RUN), "ps", f"Stop-Process -Id (Get-Content {REMOTE}/{walk}.pid) -Force -EA SilentlyContinue; "
                    "Start-Sleep 2"], check=True)
    sync(walk, closing=True)
    if not (d / "t0").exists():
        subprocess.run([str(RUN), "get", f"{REMOTE}/{walk}.t0", str(d / "t0")], check=True)
    raw = assemble(d)
    if raw.exists() and raw.stat().st_size >= 10_000:
        subprocess.run([str(RUN), "ps", f"Remove-Item {REMOTE}/{walk}.*, {REMOTE}/{walk}_*.mkv -EA SilentlyContinue"],
                       check=False)
    if not raw.exists() or raw.stat().st_size < 10_000:
        log = subprocess.run([str(RUN), "ps", f"Get-Content {REMOTE}/{walk}.err -Tail 5 -EA SilentlyContinue"],
                             capture_output=True, text=True).stdout.strip()
        raise SystemExit(f"walkfilm: the play machine recorded nothing for {walk} (the recording came back empty); "
                         f"its recorder's last words: {log or 'none'}")
    return float((d / "t0").read_text().strip().lstrip("\ufeff"))


def remote_status(walk: str) -> str:
    """The recording's size and length on the play machine, read in one call: size from the file, length from the
    start time it wrote (a Matroska still being written has no duration in its header), and whether its recorder runs."""
    ps = (f"$f = [pscustomobject]@{{Length = (Get-ChildItem {REMOTE}/{walk}_*.mkv -EA SilentlyContinue | Measure-Object Length -Sum).Sum}}; "
          f"if (-not $f.Length) {{ $f = $null }}; $t0 = [double](Get-Content {REMOTE}/{walk}.t0 -EA SilentlyContinue); "
          f"$now = ((Get-Date).ToUniversalTime() - [datetime]'1970-01-01').TotalSeconds; "
          f"$up = [bool](Get-Process -Id (Get-Content {REMOTE}/{walk}.pid -EA SilentlyContinue) -EA SilentlyContinue); "
          "'{0} {1} {2}' -f $(if ($f) { $f.Length } else { -1 }), $(if ($t0) { [math]::Round($now - $t0) } else { -1 }), $up; "
          f"Get-Content {REMOTE}/{walk}.audio -EA SilentlyContinue")
    r = subprocess.run([str(RUN), "ps", ps], capture_output=True, text=True, check=True)
    return status_line(walk, r.stdout)


def status_line(walk: str, out: str) -> str:
    lines = [x.strip() for x in out.strip().splitlines() if x.strip()]
    nums = next((x for x in reversed(lines) if len(x.split()) == 3 and x.split()[0].lstrip("-").isdigit()), "-1 -1 False")
    size, secs, up = nums.split()
    if int(size) < 0:
        return f"walkfilm: {walk} has no recording on the play machine"
    snd = next((x for x in lines if x.startswith(("sound:", "silent:"))), "sound: unknown (the recorder wrote no word)")
    return (f"walkfilm: {walk} {int(size) / 2 ** 20:.1f} MiB, {int(secs) // 60}m{int(secs) % 60:02d}s, "
            f"recorder {'running' if up == 'True' else 'stopped'}\nwalkfilm: {snd}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("start")
    st.add_argument("walk", nargs="?", help="the walk's id; a session's is made from the time when left out")
    st.add_argument("--session", action="store_true", help="one film for the whole session, cut by its chapters")
    st.add_argument("--hours", type=float, default=None, help="the session's length in hours the disk room is kept for (default 8)")
    st.add_argument("--showcase", action="store_true", help="the owner's showcase film: 1080p, 30 fps, kept whole")
    mk = sub.add_parser("mark")
    mk.add_argument("place", nargs="?"); mk.add_argument("--quest")
    st.add_argument("--place", help="the place filmed, when the walk id is not <place>-<n>; for a quest, where it starts")
    st.add_argument("--quest", help="the quest walked (its code, as mn01): the film is filed as the quest's walk")
    st.add_argument("--continue", dest="resume", action="store_true",
                    help="this walk continues the subject's film (a walk paused and resumed): its parts are joined")
    st.add_argument("--cards", nargs="+", help="the board's cards this turn checks (ask:<slug>, quest:MN04, item:118.N, "
                    "fault:<place>:<Fid>, talk:<place>); default: the quest's or the place's, from the ledgers")
    sub.add_parser("checking").add_argument("cards", nargs="+")
    sub.add_parser("index")
    nt = sub.add_parser("note")
    nt.add_argument("text")
    nt.add_argument("--menu", action="store_true", help="the shot keeps the menus it opens (a conversation, a trade)")
    nt.add_argument("--shows", choices=sorted(SHOWS), help="the shot shows this menu: the cut checks its stills do")
    nt.add_argument("--look", action="store_true", help="a still view on the thing under check: held LOOK_HOLD s past reading")
    sub.add_parser("move").add_argument("label")       # hand.sh's own log line
    sub.add_parser("stop")
    sub.add_parser("status")
    co = sub.add_parser("cut-out")
    co.add_argument("edge", choices=("start", "end")); co.add_argument("why", nargs="?", default="")
    fa = sub.add_parser("fault")
    fa.add_argument("text"); fa.add_argument("--blocking", action="store_true")
    fo = sub.add_parser("forced")
    fo.add_argument("line"); fo.add_argument("--why", required=True); fo.add_argument("--state", required=True)
    sub.add_parser("end")
    rs = sub.add_parser("result")
    rs.add_argument("walk")
    c = sub.add_parser("cut")
    c.add_argument("walk")
    c.add_argument("--target-mib", type=float, default=TARGET_MIB)
    c.add_argument("--publish", action="store_true", help="a session: copy its films into the page's folder after")
    c.add_argument("--only", nargs="*", help="a session: cut these subjects alone (tribal-camp-m2-m68 quest-mn04)")
    sub.add_parser("framecheck", help="a showcase's planned cut as numbered sheets for the eye-check").add_argument("walk")
    sh = sub.add_parser("sheets", help="a film's contact sheets (a frame every 4 s, nine a sheet) for an inspector")
    sh.add_argument("film")
    ins = sub.add_parser("inspected", help="a cut session's films read by the inspectors: its raw recordings deleted")
    ins.add_argument("walk")
    ins.add_argument("--discard", help="delete though a place or quest it filmed has no film from it: the reason")
    sub.add_parser("owed", help="the places and quests a session filmed with no film from it; exit 1 while any").add_argument(
        "walk", nargs="?")
    sub.add_parser("page-copy", help="a showcase film's page copy: 720p fitted to the size target, in parts").add_argument("walk")
    sub.add_parser("download-head", help="a showcase's download head again from its parts, no re-encode").add_argument("walk")
    sub.choices["page-copy"].add_argument("--film", help="the whole film to fit, when it is not <walk>/film.mp4")
    rs = sub.add_parser("restore", help="put a subject's earlier film back as its latest, from a copy of it")
    rs.add_argument("key"); rs.add_argument("walk"); rs.add_argument("file")
    a = ap.parse_args(argv)
    if a.cmd == "start":
        if a.session and a.resume:
            # the recorder stopped mid-session (`status` says so): the part it made is fetched, the next part starts
            base = (running() or "").rstrip("bcdefghijklmnopqrstuvwxyz") if running() else latest_session()
            if not base:
                raise SystemExit("walkfilm: no session to continue")
            if not continues(base, current_update()):   # started before the last update of the play machine: a new walk
                print(f"walkfilm: {base} was started on an earlier update of the play machine: a new session starts")
                a.resume, base = False, None
            if running():
                w = running()
                append(w, {"kind": "start", "t_video": remote_stop(w, FILMS / w)})
                CURRENT.unlink()
            if base:
                a.walk = next_part(base)
        elif running():
            raise SystemExit(f"walkfilm: {running()} is still recording; stop it first")
        if a.session and not a.walk:
            a.walk = time.strftime("session-%Y%m%d-%H%M", time.gmtime())
        if not a.walk or not all(ch.isalnum() or ch in "-_" for ch in a.walk):
            raise SystemExit("walkfilm: a walk id is letters, digits, - and _ (or start --session)")
        if a.session:
            for old in uncut_sessions():   # a session that ended without its cut (a crash, a stop cut off): cut now
                print(f"walkfilm: {old} was never cut: the job {cut_job(old)} cuts it")
            room = disk_room(hours=a.hours)
            if room:
                raise SystemExit(room)
            append(a.walk, {"kind": "start", "session": True, "cards": a.cards or [],
                            **({"update": current_update()} if current_update() else {})})
            remote_start(a.walk)
            CURRENT.write_text(a.walk)
            from tools.ingame import walkrecord as R
            rec = R.read()
            if rec is not None and any(x["state"] in R.OPEN for x in rec["steps"]):   # the record names the film's part
                rec["film"] = {"part": a.walk, "pieces": []}
                R.write(rec)
            board_poke(f"session {a.walk} started")
            print(f"walkfilm: recording the session {a.walk}; begin each card with tools/ingame/walklist.py begin")
            return 0
        if a.showcase:
            append(a.walk, {"kind": "start", "showcase": True, "cards": a.cards or []})
            remote_start(a.walk, showcase=True)
            CURRENT.write_text(a.walk)
            board_poke(f"showcase {a.walk} started")
            print(f"walkfilm: recording the showcase {a.walk} at 1920x1080, {SHOW_FPS} fps; `walkfilm note` and "
                  "`cut-out` as on a walk, `walkfilm stop` at the end")
            return 0
        if a.quest:
            quest = quest_for_start(a.quest)
            place = place_for_start(a.walk, a.place) if a.place else quest_place(quest)
        else:
            quest, place = None, place_for_start(a.walk, a.place)
        cards = a.cards or turn_cards(place, quest)
        append(a.walk, {"kind": "start", **({"place": place} if place else {}), **({"quest": quest} if quest else {}),
                        **({"continue": True} if a.resume else {}), "cards": cards})
        remote_start(a.walk)
        CURRENT.write_text(a.walk)
        board_poke(f"walk {a.walk} started")
        print(f"walkfilm: recording {a.walk}; checking now: {', '.join(cards) or 'no card'}")
    elif a.cmd == "mark":
        w = running()
        if not w:
            raise SystemExit("walkfilm: no walk is recording")
        if bool(a.place) == bool(a.quest):
            raise SystemExit("walkfilm: mark <place> or mark --quest <code>")
        if a.place and a.place not in known_places():
            raise SystemExit(f"walkfilm: {a.place} is no drafted place (give its id, as jal-veesa)")
        append(w, {"kind": "mark", **({"place": a.place} if a.place else {"quest": quest_for_start(a.quest)})})
        board_poke(f"walk {w} mark")
    elif a.cmd == "checking":
        w = running()
        if not w:
            raise SystemExit("walkfilm: no walk is recording")
        append(w, {"kind": "checking", "cards": a.cards})
        board_poke(f"walk {w} checking")
    elif a.cmd in ("note", "move"):
        if a.cmd == "note":
            from tools.game_units import refuse
            refuse(a.text, "walkfilm note")   # a caption the owner reads: every distance with its unit and metres
        w = running()
        if not w:
            if a.cmd == "move":
                return 0
            raise SystemExit("walkfilm: no walk is recording")
        append(w, {"kind": "note", "text": a.text.strip(), **({"menu": True} if getattr(a, "menu", False) else {}),
                   **({"shows": a.shows, "menu": True} if getattr(a, "shows", None) else {}),
                   **({"look": True} if getattr(a, "look", False) else {})}
               if a.cmd == "note" else {"kind": "move", "label": a.label})
    elif a.cmd == "cut-out":
        w = running()
        if not w:
            raise SystemExit("walkfilm: no walk is recording")
        evs = walk_logs(w)
        here = open_cut_out(evs)
        if a.edge == "start":
            if here:
                raise SystemExit("walkfilm: a cut-out span is already open: `walkfilm cut-out end` first")
            if not a.why.strip():
                raise SystemExit('walkfilm: say why the span is left out: walkfilm cut-out start "<why>"')
            append(w, {"kind": "cut-out", "edge": "start", "why": a.why.strip()})
        else:
            if not here:
                raise SystemExit("walkfilm: no cut-out span is open")
            hit = [e for e in evs if e["t"] >= here["t"] and faulted(e)]
            if hit:
                append(w, {"kind": "cut-out", "edge": "void", "why": "a fault was met inside it"})
                raise SystemExit("walkfilm: refused: the span holds a fault's footage, which is never cut "
                                 f"({hit[0].get('text') or hit[0].get('card')}); it stays in the film")
            append(w, {"kind": "cut-out", "edge": "end"})
    elif a.cmd in ("fault", "forced", "end"):
        if a.cmd == "fault":
            from tools.game_units import refuse
            refuse(a.text, "walkfilm fault")
        w = running()
        if not w:
            raise SystemExit("walkfilm: no walk is recording")
        ev = ({"kind": "fault", "text": a.text.strip(), "blocking": a.blocking} if a.cmd == "fault" else
              {"kind": "forced", "line": a.line.strip(), "why": a.why.strip(), "state": a.state.strip()}
              if a.cmd == "forced" else {"kind": "end"})
        append(w, ev)
        if a.cmd != "end":
            append(w, {"kind": "note", "text": (("Blocking fault: " if a.blocking else "Fault: ") + a.text.strip())
                       if a.cmd == "fault" else f"Forced past a block ({a.why.strip()}): {a.state.strip()}"})
    elif a.cmd == "result":
        ok, text = result(walk_logs(a.walk))
        print(text)
        return 0 if ok else 1
    elif a.cmd == "stop":
        w = running()
        if not w:
            raise SystemExit("walkfilm: no walk is recording")
        CURRENT.unlink()
        board_poke(f"walk {w} stopped")
        t_video = remote_stop(w, FILMS / w)
        append(w, {"kind": "start", "t_video": t_video})
        quit_game()   # the walk's game is closed with its film: a deploy after it finds Data free
        if is_session(w):   # the game's logs kept with the session: the evidence for what grew while it played
            k = keep_logs(w.rstrip("bcdefghijklmnopqrstuvwxyz"))
            print(f"walkfilm: the session's game logs {'kept in ' + k['dir'] if k['kept'] else 'not kept: ' + k['why']}")
        if is_session(w):   # the whole session's cut is a job of its own: the films reach the page by themselves
            base = w.rstrip("bcdefghijklmnopqrstuvwxyz")
            print(f"walkfilm: {w} fetched; its films are cut by the job {cut_job(base)} and go onto the page's folder")
            return 0
        try:
            cut(w)
        except subprocess.CalledProcessError as e:
            raise SystemExit(f"walkfilm: the recording of {w} was fetched but could not be cut ({e.cmd[0]} failed); "
                             f"run `walkfilm cut {w}` to try again")
    elif a.cmd == "index":
        for place, e in sorted(load_index().items()):
            print(f"{place}: {e['walk']}{' (%d parts)' % len(parts_of(e)) if len(parts_of(e)) > 1 else ''} {e['made']} {e['secs']} s {e['shots']} shots {e['mib']} MiB"
                  f"{'' if e.get('sound') else ' silent'}")
    elif a.cmd == "framecheck":
        evs = walk_logs(a.walk)
        for p in cut_showcase(a.walk, evs, plan_only=True):
            print(p)
        print(f"mark each number whose lens is on a wall, a body or the ground, one '<number> <why>' a line, in "
              f"{FILMS / a.walk / 'framecheck' / 'bad.txt'}; then `walkfilm cut {a.walk}`")
    elif a.cmd == "sheets":
        for x in sheets(Path(a.film)):
            print(x["sheet"], f"{x['times_s'][0]}-{x['times_s'][-1]} s")
    elif a.cmd == "inspected":
        gone = inspected(a.walk, discard=a.discard)
        print(f"{a.walk}: inspected; {len(gone)} raw recording(s) deleted")
    elif a.cmd == "owed":
        miss = owed(a.walk)
        why = discarded(a.walk or latest_session() or "")
        if why:
            print(f"films discarded for {a.walk or latest_session()}: {why}")
        print(f"films owed: {', '.join(miss)}" if miss else "films owed: none")
        return 1 if miss else 0
    elif a.cmd == "page-copy":
        m = page_copy(a.walk, whole=Path(a.film) if a.film else None)
        print(f"{a.walk}: page copy {m['mib']} MiB, {m['secs']} s, {len(m['parts'])} parts")
    elif a.cmd == "download-head":
        m = rebuild_download(a.walk)
        print(f"{a.walk}: {m['download_head']}")
    elif a.cmd == "restore":
        e = restore(a.key, a.walk, Path(a.file))
        print(f"{a.key}: {e['walk']} of {e['made']}, {e['secs']} s, back as its latest film")
    elif a.cmd == "status":
        w = running()
        if not w:
            raise SystemExit("walkfilm: no walk is recording")
        print(remote_status(w))
    else:
        if is_session(a.walk):
            outs = cut_session(a.walk, a.target_mib, only=a.only)
            if a.publish:
                publish(a.walk, outs)
        else:
            cut(a.walk, a.target_mib)
    return 0


if __name__ == "__main__":
    sys.exit(main())
