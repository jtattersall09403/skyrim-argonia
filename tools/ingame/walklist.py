"""The one list of a session on the play machine, and the session's live record: every card whose fix is in the game
files the play machine holds and which waits for its check, judged one by one, resumable after any crash.

    python3 -m tools.ingame.walklist                  the list: per card, where to stand and what to look for
    python3 -m tools.ingame.walklist session          the session begins: the list frozen into its live record
                                                      (~/.argonia/state/walk-session/record.json), each quest as its
                                                      stages in order; prints the first step
    python3 -m tools.ingame.walklist next             what to do next, from the record alone, in plain words
    python3 -m tools.ingame.walklist resume           after any crash: whatever is down is started (the play machine,
                                                      the game, the film's next part), then the next step
    python3 -m tools.ingame.walklist begin <card> [--stage N]      a step in hand (a chapter of the film)
    python3 -m tools.ingame.walklist seen <card> --still N [--also M ...] [--stage N]
    python3 -m tools.ingame.walklist reopen <card> --still N --what "what the still shows" [--stage N]
    python3 -m tools.ingame.walklist skip <card> --what "why it cannot be judged in this session" [--stage N]
                                                      a step judged: its stills on the build VM, its verdict in its own
                                                      ledger (written once, even when judged again after a crash),
                                                      then the record
    python3 -m tools.ingame.walklist save <name>      a named game save by the console, listed in the record
    python3 -m tools.ingame.walklist end              the walk's last act: refused while a step is todo (each listed); else
                                                      marks the record ended, so no tool reads the walk as live
    python3 -m tools.ingame.walklist asked --words "<his words>"   the owner has asked for a walk session (his words,
                                                      when, which session) in ~/.argonia/state/walk-asked.json;
                                                      `asked` alone shows it, `asked --clear` withdraws it
    python3 -m tools.ingame.walklist wake-check       (the shared test, at its end) the lead is woken once, only while
                                                      the owner's ask for a walk session is recorded, when nothing is
                                                      being fixed and main is ready: "a full update is ready: N cards";
                                                      without his ask nothing wakes the lead to update or walk (owner,
                                                      chat, 2026-12-13); `end` clears the ask

The record is rewritten whole after every step (tools/ingame/walkrecord.py), so a crash of the game, the play machine,
the walker or the build VM loses at most the step in hand: `resume` (or `next`) gives the first step not judged, and
how to reach it by console from a new game; nothing judged is done again, and no run has to go through the whole list
at once. A quest is checked in its stage order: a stage is judged only after the stages before it.

The cards are the board's (tooling/projection.py): work pile cards, the owner's items and fault ledger rows. A card is
on the list when its fix is made and the play machine's game files hold it (its `deployed` step, its cure's commit);
the rest wait for the next full update, which the lead starts only when nothing is being fixed.

The order is a suggestion the walker may change as it goes: first every card that needs a fresh new game, together, in
one new game; then place by place (each place's stands in walking order, its rooms after, its people's talk last);
then each quest whole, from its own console start state. A stand is where to start looking, never a constraint. The
film is the whole session's (`walkfilm start --session`), cut by place and quest afterwards; `begin` marks each step.
People who are always hostile are left out of the talk cards; one hostile by default who turns friendly on joining a
faction (a person row's `friendly_on_join`) is talked to in the friendly state only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PLACES = REPO / "newworld" / "places"
TALK = REPO / "newworld" / "story" / "talk"
PLACE_DB = REPO / "newworld" / "story" / "data" / "db" / "place.jsonl"
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
WAKE = STATE / "walklist-wake.json"          # the ready commit the lead was last woken for
ASKED = STATE / "walk-asked.json"            # the owner's ask for a walk session; absent: no walk, no wake
JUDGED = STATE / "walklist-judged.jsonl"         # owner items judged in a session, for the lead to confirm
STATUS = REPO / "docs" / "work-status.jsonl"     # work_status's marks, read to write a verdict once
FRESH = re.compile(r"\bnew game\b|race menu|name box|character creat|face and body screen|the opening\b", re.I)


def projection():
    sys.path.insert(0, str(REPO / "tooling"))
    import projection as P
    return P


# --- what a card is ------------------------------------------------------------------------------------------------

def place_names(db: Path = PLACE_DB, places: Path = PLACES) -> dict[str, str]:
    """Each drafted place's id by the words that name it: its id and its record's name."""
    out = {}
    rows = [json.loads(x) for x in db.read_text().splitlines() if x.strip()] if db.exists() else []
    for d in sorted(p for p in places.iterdir() if (p / "place.json").exists() and "@" not in p.name) if places.is_dir() else []:
        out[d.name.lower()] = d.name
        name = next((r.get("name") for r in rows if r["id"].rsplit(".", 1)[-1] == d.name), None)
        if name:
            out[name.lower()] = d.name
    return out


def place_in(text: str, names: dict[str, str]) -> str | None:
    low = (text or "").lower()
    hits = [(low.find(k), v) for k, v in names.items() if k and re.search(rf"(?<![\w-]){re.escape(k)}(?![\w-])", low)]
    return min(hits)[1] if hits else None


def always_hostile(person: dict) -> bool:
    """Built to attack on sight and never turned friendly (people.jsonl `aggression` aggressive, no `friendly_on_join`)."""
    return person.get("aggression") == "aggressive" and not person.get("friendly_on_join")


def talkers(place: str, places: Path = PLACES, talk: Path = TALK) -> tuple[list[dict], list[str]]:
    """(the people of a place to talk to, each {name, id, friendly_on_join}; the names left out as always hostile):
    the place's people with lines of their own in its talk store."""
    src = places / place / "people.jsonl"
    rows = [json.loads(x) for x in src.read_text().splitlines() if x.strip()] if src.exists() else []
    have = {f.stem for f in (talk / place).glob("*.tsv")} if (talk / place).is_dir() else set()
    keep, left = [], []
    for p in rows:
        if p["id"] not in have:
            continue
        if always_hostile(p):
            left.append(p["name"])
        else:
            keep.append({"name": p["name"], "id": p["id"], "friendly_on_join": p.get("friendly_on_join")})
    return keep, left


_RETAKES: dict = {}


def _retakes(place: str, places: Path) -> list[str]:
    """A place's retake lines once per listing, from the ledger as it stands: the listing measures no stand (each stand
    is judged when its row is added, judged or begun, `begin` below), so it never loads a place's game files
    (2026-12-10: every fault card judged every stand of its place twice, loading each place's checks, and the listing
    grew past 12 GB on a 15 GB machine)."""
    from tools.ingame import faults as F
    p = places / place / "walk-faults.jsonl"
    key = (str(places), place, p.stat().st_mtime_ns if p.exists() else 0)
    if key not in _RETAKES:
        _RETAKES[key] = F.retakes(place, places, judge=False)
    return _RETAKES[key]


def fault_stands(place: str, fid: str, places: Path = PLACES) -> list[str]:
    return [ln for ln in _retakes(place, places) if re.search(rf"retake-{re.escape(place)}-{fid}(-[b-z])? ", ln)]


def walk_index(place: str, fid: str, places: Path = PLACES) -> int:
    """Where a row's first stand falls in its place's walking order (the fault ledger's retakes)."""
    lines = _retakes(place, places)
    return next((n for n, ln in enumerate(lines) if re.search(rf"retake-{re.escape(place)}-{fid}(-[b-z])? ", ln)), len(lines))


def fault_card(place: str, fid: str, places: Path = PLACES) -> dict:
    from tools.ingame import faults as F
    row = next((r for r in F.read(place, places) if r["id"] == fid), {})
    cure = next((e.get("note") for e in reversed(row.get("log") or []) if e.get("state") == "cured"), "") or ""
    spot = row.get("spot") or {}
    return {"place": place, "stand": fault_stands(place, fid, places), "walk": walk_index(place, fid, places),
            "look": f"{row.get('what', '').strip()} The cure: {cure.strip()}".strip(),
            "room": None if spot.get("worldspace") else spot.get("cell")}


def quest_code(card: str) -> str | None:
    m = re.fullmatch(r"quest:(\w+)", card)
    return m.group(1).lower() if m else None


def describe(card: dict, steps: list[dict], names: dict[str, str], places: Path = PLACES) -> dict:
    """One card of the list: its kind, place or quest, where to stand, what to look for, whether it needs a fresh new
    game."""
    cid, title = card["id"], card.get("full") or card.get("title") or card["id"]
    out = {"card": cid, "title": card.get("title") or title, "place": None, "quest": None, "stand": [], "look": title}
    if cid.startswith("fault:"):
        _, place, fid = cid.split(":", 2)
        out.update(fault_card(place, fid, places), kind="fault")
    elif cid.startswith("talk:"):
        place = cid.split(":", 1)[1]
        keep, left = talkers(place, places)
        joins = [f"{p['name']} (join {p['friendly_on_join']} first)" for p in keep if p["friendly_on_join"]]
        out.update(kind="talk", place=place, look=(
            f"Talk to each as a player does (E, the greeting, every topic): {', '.join(p['name'] for p in keep) or 'nobody'}."
            + (f" Friendly only once joined: {', '.join(joins)}." if joins else "")
            + (f" Left out, always hostile: {', '.join(left)}." if left else "")))
    elif quest_code(cid):
        code = quest_code(cid)
        from tools.ingame.walkfilm import quest_place
        out.update(kind="quest", quest=code, place=quest_place(code),
                   stand=[f"python3 -m tools.questform.startstate {code}   # its start state, by console, on a new game"],
                   look=f"{title} Walk it whole, start to end, alone from its start state; force past a block by "
                        f"console and write it down (walkfilm forced).")
    else:
        check = next((i for i in reversed(steps) if i.get("check") and not i["id"].endswith(":deployed")), None)
        look = check["what"] if check else title
        out.update(kind="item" if cid.startswith("item:") else "ask", look=look,
                   place=place_in(f"{title} {look} {card.get('where', '')}", names))
    out["fresh"] = bool(FRESH.search(f"{title} {out['look']}"))
    return out


def order(cards: list[dict]) -> list[dict]:
    """The suggested order: fresh new game first, together; then place by place (faults outside, then rooms, then
    asks and items, then talk); then cards with no place; then each quest whole."""
    rank = {"fault": 0, "ask": 1, "item": 1, "talk": 2}
    fresh = [c for c in cards if c["fresh"]]
    rest = [c for c in cards if not c["fresh"]]
    quests = sorted((c for c in rest if c["kind"] == "quest"), key=lambda c: c["quest"])
    placed = [c for c in rest if c["kind"] != "quest" and c["place"]]
    loose = [c for c in rest if c["kind"] != "quest" and not c["place"]]
    by_place: dict[str, list[dict]] = {}
    for c in placed:
        by_place.setdefault(c["place"], []).append(c)
    out = list(fresh)
    for p in sorted(by_place, key=lambda p: (-len(by_place[p]), p)):
        # inside a place the fault ledger's own walking order (outside first, its rooms after)
        out += sorted(by_place[p], key=lambda c: (rank.get(c["kind"], 1), c.get("walk", 0)))
    return out + loose + quests


# --- the list -------------------------------------------------------------------------------------------------------

def gather(now: float | None = None, P=None) -> dict:
    """The board's cards split for the session: on the machine (the list, described and ordered), waiting for the
    next update, being fixed."""
    P = P or projection()
    now = now or time.time()
    d = P.state(now)   # the page's one state: the same cards, columns and walk the owner sees
    pile = P.load_pile(P.ROOT)
    steps = P.cards_of(P.pile_items(P.ROOT, pile, now))
    names = place_names()
    col = lambda k: [c for c in d["cards"] if c["column"] == k]   # noqa: E731
    return {"cards": order([describe(c, steps.get(c["id"], []), names) for c in col("checking") + col("on_machine")]),
            "waiting": [c["id"] for c in col("waiting_update")],
            "fixing": [c["id"] for c in col("not_started") + col("fixing")],
            "recording": d["walk"].get("session"), "live": d["walk"]["live"]}


def asked(state: Path | None = None) -> dict | None:
    """The owner's ask for an agent's walk session, or None: without it no tool wakes the lead to update and walk
    (owner, chat, 2026-12-13: "it shouldn't do that unless we're in a planner session where I've asked for it")."""
    try:
        return json.loads(((state or STATE) / ASKED.name).read_text())
    except (OSError, ValueError):
        return None


def ask(words: str, state: Path | None = None) -> dict:
    state = state or STATE
    rec = {"words": words, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "session": os.environ.get("CLAUDE_SESSION_ID") or os.environ.get("CLAUDE_CODE_SESSION_ID") or "unknown"}
    state.mkdir(parents=True, exist_ok=True)
    (state / ASKED.name).write_text(json.dumps(rec, indent=1))
    return rec


def unask(state: Path | None = None) -> bool:
    f = (state or STATE) / ASKED.name
    had = f.exists()
    f.unlink(missing_ok=True)
    return had


def asked_text(state: Path | None = None) -> str:
    a = asked(state)
    return (f"walk asked: yes, by the owner at {a.get('at')}: \"{a.get('words')}\"" if a
            else "walk asked: no (no agent walks the game and nothing wakes the lead to update and walk until he asks)")


def text(g: dict) -> str:
    cards = g["cards"]
    lines = [asked_text(), f"{len(cards)} cards on the play machine wait for their check; {len(g['waiting'])} more are fixed and wait "
             f"for the next full update; {len(g['fixing'])} are still being fixed.",
             "The order below is a suggestion: change it as you go where another order saves a new game or a journey. "
             "A stand is where to start looking; frame each thing as you judge best.",
             "Begin each card with `walklist begin <card>`, judge it with `walklist seen|reopen <card> --still N`.",
             "Film the whole session: `walkfilm start --session` before the first move, `walkfilm stop` after the last; "
             "it is cut afterwards into one film per place and per quest, so begin every card (its caption) and stay in "
             "true first person (`hand.sh first`).",
             "Never close the game inside the session (a fresh new game from the game's own menu); if `walkfilm "
             "status` says the recorder stopped, run `walkfilm start --session --continue` at once.",
             "Start with `walklist session` and the crash drill (agent-walks, \"The crash drill\"); after any crash, "
             "`walklist resume`: the record says what is next, and nothing judged is done again."]
    head = None
    for n, c in enumerate(cards, 1):
        group = "on a fresh new game, together" if c["fresh"] else (f"quest {c['quest'].upper()}, start to end" if c["kind"] == "quest"
                                                                     else c["place"] or "no place named: where its words say")
        if group != head:
            lines += ["", f"== {group}"]
            head = group
        lines.append(f"{n:3}. {c['card']}  {c['title']}")
        lines.append(f"     look for: {c['look'][:400]}")
        for s in c["stand"]:
            lines.append(f"     stand: {s}")
    from tools.ingame import room_entry as R
    for place in sorted({c["place"] for c in cards if c.get("place")}):
        for sp in R.untypeable(place):   # a `coc` of these cannot be typed: the stand goes in by a reference
            try:
                lines.append(f"rooms the console cannot coc: {place}/{sp}: enter by `{R.entry(place, sp)}`")
            except ValueError as e:
                lines.append(f"rooms the console cannot coc: {place}/{sp}: {e}")
    return "\n".join(lines)


# --- judging --------------------------------------------------------------------------------------------------------

def film_event(ev: dict) -> None:
    from tools.ingame import walkfilm as W
    w = W.running()
    if w:
        W.append(w, ev)


def record():
    from tools.ingame import walkrecord as R
    rec = R.read()
    if rec is None:
        raise SystemExit("walklist: no session record: start the session with `python3 -m tools.ingame.walklist session`")
    return R, rec


def end() -> str:
    """The walk's last act: refused while any step is unjudged (each listed); else the record is marked ended, so no
    tool reads the session as live (red-be2414: a walk left with two steps todo blocked every compile nine hours)."""
    R, rec = record()
    open_ = [s for s in rec["steps"] if s.get("state") in R.OPEN]
    if open_:
        raise SystemExit(f"walklist end: refused, {len(open_)} todo: " + "; ".join(
            f"step {s['n']} {s['card']}" + (f" stage {s['stage']}" if s.get("stage") is not None else "") for s in open_)
            + ": judge each (seen, reopen) or skip it with its reason (skip <card> --what '<why>'), then end again")
    rec["ended"] = R.now()
    R.write(rec)
    a = asked()   # the walk he asked for is over; the next needs his ask again, and one he made after this session began is that ask
    if a and not (rec.get("started") and str(a.get("at") or "") > str(rec["started"])):
        unask()
    return f"session {rec['session']} ended: {len(rec['steps'])} steps, 0 todo"


def forms_dir() -> Path:
    for root in (REPO, Path(os.environ.get("ARGONIA_MAIN", "/home/ubuntu/skyrim-argonia"))):
        if (root / "out" / "questform-nw").is_dir():
            return root / "out" / "questform-nw"
    return REPO / "out" / "questform-nw"


def join(g: dict | None = None, tries: int = 5) -> list[str]:
    """Every card now on the play machine that the open session's record lacks, added as new steps after the last
    (each quest as its stages), touching no step already there: a card put on the machine after the session began
    (its fix found in the copy later) joins the walk. The walker rewrites the record whole at each step, so the record
    is read again just before the write and the join made again if it moved meanwhile: nothing of either is lost."""
    from tools.ingame import walkrecord as R
    g = g or gather()
    for _ in range(tries):
        rec = R.read()
        if rec is None or not any(x["state"] in R.OPEN for x in rec["steps"]):
            return []
        have = {x["card"] for x in rec["steps"]}
        new = [c for c in g["cards"] if c["card"] not in have]
        if not new:
            return []
        steps = R.steps_of(new, forms_dir())
        n0 = max((x.get("n") or 0 for x in rec["steps"]), default=0)
        for i, x in enumerate(steps, 1):
            x["n"] = n0 + i
        stamp = rec.get("updated")
        rec["steps"] += steps
        rec.setdefault("events", []).append({"at": R.now(), "kind": "joined", "cards": [c["card"] for c in new]})
        if (R.read() or {}).get("updated") != stamp:
            continue   # the walker wrote meanwhile: join again on its record
        R.write(rec)
        return [c["card"] for c in new]
    raise SystemExit("walklist: the record kept moving; run `walklist resume` again in a quiet moment")


def session(name: str | None = None, g: dict | None = None) -> dict:
    """The session's record, frozen from the one list now: every card, each quest as its stages; on an open session,
    the cards on the machine it lacks join it (join) and the record is returned."""
    from tools.ingame import walkrecord as R
    g = g or gather()
    old = R.read()
    if old and any(x["state"] in R.OPEN for x in old["steps"]):
        join(g)
        return R.read()
    P = projection()
    m = P.play_machine()
    return R.new(name or time.strftime("session-%Y%m%d-%H%M", time.gmtime()), g["cards"], forms_dir(),
                 m and m["commit"])


def machine_of_record(P=None) -> tuple[str | None, str | None]:
    """The open session's record set to what the play machine holds now (tooling/projection.py play_machine: the
    update's own record, a still's stamp only for other game files): (was, now); written with an event when it moved."""
    R, rec = record()
    P = P or projection()
    m = P.play_machine()
    now_c, was = m and m["commit"], rec.get("machine")
    if now_c and now_c != was:
        rec["machine"] = now_c
        rec.setdefault("events", []).append({"at": R.now(), "kind": "machine", "was": was, "now": now_c})
        R.write(rec)
    return was, now_c


def begin(card: str, stage: int | None = None) -> dict:
    """A step in hand: recorded, and a chapter of the session's film (a mark of its place or quest when it changes)."""
    R, rec = record()
    s = R.step_of(rec, card, stage)
    if s["state"] in R.DONE:
        raise SystemExit(f"walklist: {card}{'' if stage is None else ' stage ' + str(stage)} is judged already "
                         f"({s['state']}); nothing judged is done again")
    why = R.quest_order_ok(rec, s)
    if why:
        raise SystemExit(f"walklist: {why}")
    from tools.ingame import walkfilm as W
    w = W.running()
    if not w:
        raise SystemExit("walklist: the film is not recording: run `python3 -m tools.ingame.walklist resume`")
    evs = [json.loads(x) for x in W.log_path(w).read_text().splitlines() if x.strip()]
    chs = W.chapters(evs)
    want = f"quest-{s['quest']}" if s.get("quest") else s.get("place")
    if want and want != (chs[-1]["subject"] if chs else None):
        W.append(w, {"kind": "mark", **({"quest": s["quest"]} if s.get("quest") else {"place": s["place"]})})
    if s["state"] == "todo" and (s.get("stage") is None or s["stage"] == min(
            x["stage"] for x in rec["steps"] if x["card"] == card)):
        W.append(w, {"kind": "card", "card": card, "title": s["title"]})
    first_here = not any(x["state"] in R.DONE + ("in hand",) and x is not s and
                         (x.get("place"), x.get("quest")) == (s.get("place"), s.get("quest")) for x in rec["steps"])
    R.mark(rec, s, "in hand")
    poke(f"in hand {card}")   # the board shows the card in hand at once
    m = re.fullmatch(r"fault:([\w-]+):(F\d+)", card)
    if m:   # the card's own stands judged now, its place's checks loaded once for it (never in the listing)
        from tools.ingame import faults as F
        F._say_bad(m.group(1), F.check_stands(m.group(1), m.group(2)))
    if first_here or s.get("stage") is not None:   # a save at each place arrival and each quest stage boundary
        name = f"{rec['session']}_{s['n']:03d}".replace("-", "_")
        try:
            save(name, step=s)
        except SystemExit as e:
            rec = R.read()
            rec.setdefault("save_failures", []).append({"name": name, "why": str(e)[:200], "at": R.now()})
            R.write(rec)
    return s


def still_here(still: str) -> Path:
    """The still's state file on the build VM (hand.sh brings each still back as it is taken)."""
    from tools.ingame import faults as F
    name, _ = F.still(still)
    return F.STILLS / f"{name}.json"


def pile_check_step(card: str, P=None) -> str | None:
    P = P or projection()
    steps = P.cards_of(P.pile_items(P.ROOT, P.load_pile(P.ROOT), time.time())).get(card, [])
    s = next((i for i in reversed(steps) if i.get("check") and not i["id"].endswith(":deployed")), None)
    return s["id"] if s else None


def marked(item: str, state: str, evidence: str, status: Path | None = None) -> bool:
    """Whether work_status already holds this very mark (a step cut off after its ledger, judged again on resume)."""
    f = status or STATUS
    for ln in f.read_text().splitlines() if f.exists() else []:
        try:
            r = json.loads(ln)
        except ValueError:
            continue
        if r.get("item") == item and r.get("state") == state and r.get("evidence") == evidence:
            return True
    return False


def poke(why: str) -> None:
    """The board made again from the record and the ledgers (tooling/board_refresh.py: never waits, never fails)."""
    subprocess.run([sys.executable, str(REPO / "tooling" / "board_refresh.py"), "poke", why], capture_output=True)


def ledger(card: str, verdict: str, still: str, what: str, also, run=subprocess.run, status: Path | None = None,
           doubt: str = "") -> str:
    """The verdict in the card's own ledger, once: a verdict already there (the same still) is not written again."""
    evidence = f"still {still}" + (f", also {', '.join(map(str, also))}" if also else "")
    doubted = f" (could the look be wrong: {doubt})" if doubt else ""
    if card.startswith("fault:"):
        from tools.ingame import faults as F
        _, place, fid = card.split(":", 2)
        row = next((r for r in F.read(place) if r["id"] == fid), None)
        last = (row or {}).get("log", [{}])[-1]
        if row and row.get("state") == "accepted":   # closed on the owner's word: a session's verdict never reopens it
            return f"{card} accepted on the owner's word (left as it is)"
        if row and last.get("state") == ("seen" if verdict == "seen" else "reopened") and \
                str(last.get("still")) == str(still).split("-")[0].lstrip("0") and \
                (verdict == "seen" or "what" not in last or (last.get("what") or "") == (what or "")):
            return f"{card} {row['state']} (already in its ledger)"
        r = F.move(place, fid, verdict, None, still, what or None, also=also, doubt=doubt)
        return f"{card} {r['state']}"
    if card.startswith("item:"):
        rows = [json.loads(x) for x in JUDGED.read_text().splitlines() if x.strip()] if JUDGED.exists() else []
        if not any(r["card"] == card and r["verdict"] == verdict and r["evidence"] == evidence for r in rows):
            JUDGED.parent.mkdir(parents=True, exist_ok=True)
            with JUDGED.open("a") as h:
                h.write(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "card": card,
                                    "verdict": verdict, "evidence": evidence, "what": what,
                                    **({"doubt": doubt} if doubt else {})}) + "\n")
                h.flush()
                os.fsync(h.fileno())
        return f"{card} {verdict}: recorded for the lead to confirm on issue {card.split(':')[1].split('.')[0]}"
    item = pile_check_step(card)
    if not item:
        raise SystemExit(f"walklist: {card} has no check step in the pile")
    # a reopening opens the card's check step again, its evidence starting "reopened" (the board reads it so)
    state, ev = (("done", f"seen right in the game, {evidence}{doubted}") if verdict == "seen" else
                 ("open", f"reopened: in the game, {evidence}: {what}{doubted}"))
    if marked(item, state, ev, status):
        return f"{card} {verdict} (already in work status)"
    r = run([sys.executable, str(REPO / "tooling" / "work_status.py"), "done" if state == "done" else "open", item,
             "--evidence", ev], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"walklist: work_status refused: {(r.stderr or r.stdout).strip()[-300:]}")
    return f"{card} {verdict}"


PAPYRUS_LOG = r"$env:USERPROFILE\Documents\My Games\Skyrim Special Edition\Logs\Script\Papyrus.0.log"


def papyrus(run=None) -> str:
    """The scripts' backlog now, from the tail of the game's Papyrus log on the play machine: read before judging
    anything a script drives (a quest stage, a scene, a spawner, a service), since a script still waiting has not
    acted yet."""
    from tools.ingame import newgame_proof as NP
    run = run or (lambda cmd: subprocess.run([str(REPO / "infra" / "gpu-box" / "run.sh"), "ps", cmd],
                                             capture_output=True, text=True).stdout)
    text = run(f'Get-Content "{PAPYRUS_LOG}" -Tail 400 -EA SilentlyContinue')
    return NP.papyrus(text).replace("after the new game", "now")


ROOM_ABOVE = 300.0   # a stand on a built floor this far over the room's walking mesh is in the room (a raised floor)
ROOM_HOLE = 200.0    # a hole in the mesh is a stand with the room's floor round it on every side within this


def inside_room(mesh, x: float, y: float, z: float) -> bool:
    """A stand in the room though on no triangle at its height: over the room's walking mesh within ROOM_ABOVE below
    it (a floor the mesh lies under: the Xanmeer's Runners' Room stands 148 over its mesh), or in a hole of the mesh
    (cut round a table) with the floor's triangles round it on all four sides within ROOM_HOLE. A console move onto a
    door lands beyond the walls: mesh on one side of it only."""
    import numpy as np
    if not hasattr(mesh, "C"):
        return False
    under = [h for h in (mesh.tri_at(x, y, z - d)[1] for d in (0.0, ROOM_ABOVE / 2, ROOM_ABOVE)) if h is not None]
    if any(z - ROOM_ABOVE - 1 <= h <= z + 48 for h in under):
        return True
    C = mesh.C[np.abs(mesh.C[:, 2] - z) <= 96]
    if not len(C):
        return False
    dx, dy = C[:, 0] - x, C[:, 1] - y
    near = np.hypot(dx, dy) <= ROOM_HOLE
    return all(bool((near & m).any()) for m in (dx > 0, dx < 0, dy > 0, dy < 0))


def outside_room(state: dict, name: str, place_of=None, mesh_of=None) -> str | None:
    """Why a still taken in one of our rooms cannot judge it: its stand is on no floor of the room (the room's built
    walking mesh, from the place files), so it was taken outside the room's walls, as a console move onto a door
    lands; None when it stands on the floor, or the room's mesh is not built here to tell."""
    if state.get("worldspace") or not state.get("cell") or len(state.get("pos") or []) < 3:
        return None
    from tools.ingame import walkfilm as W
    cell = str(state["cell"]).split()[0]
    if not cell.startswith("ANP_"):
        return None
    space = cell[len("ANP_"):]
    place = (place_of or (lambda c: W.place_rooms().get(W._room_key(c))))(cell)
    if not place:
        return None
    mesh = (mesh_of or _room_mesh)(place, space)
    if mesh is None:
        return None
    x, y, z = state["pos"][:3]
    if mesh.tri_at(x, y, z)[0] >= 0 or inside_room(mesh, x, y, z):
        return None
    return (f"still {name} stands outside the walls of {space} (on none of its floor at {round(x)},{round(y)},"
            f"{round(z)}): a console move onto a door ref lands there. Enter the room by its door "
            f"(`look {place} in {space} stand <thing>`) and take the still again")


def _room_mesh(place: str, space: str):
    from tools.places import build as B
    from tools.places.look import mesh as M
    path, _ = M.find(place, B.OUT)
    return M.load(path, space) if path else None


def judge(card: str, verdict: str, still: str, what: str = "", also: list | None = None, stage: int | None = None,
          run=subprocess.run, doubt: str | None = None) -> str:
    """One step judged: its still on the build VM, its verdict in its ledger, then the record. A quest is judged stage
    by stage in order; its card's verdict goes to its ledger with its last stage."""
    from tools.ingame import walkrecord as R
    if verdict not in ("seen", "reopen", "skip"):
        raise SystemExit("walklist: a step is judged seen, reopen or skip (not judgeable here, with --what why)")
    if verdict != "seen" and not what:
        raise SystemExit(f"walklist: {verdict} needs --what (what the still shows, or why it cannot be judged)")
    from tools.game_units import refuse
    refuse(f"{what} {doubt or ''}", "walklist")   # every distance with its unit, metres matching (tools/game_units.py)
    if verdict in ("seen", "reopen"):   # the walker's doubt of its own look, worked through (place-walk, "Before a verdict")
        from tools.ingame import faults as F
        doubt = F.doubt_needed(doubt, verdict)
    R_, rec = record()
    s = R.step_of(rec, card, stage)
    state = {"seen": "seen", "reopen": "reopened", "skip": "not judgeable"}[verdict]
    if s["state"] in R.DONE:
        # the same verdict on the same still again is a resume after a crash: nothing is done twice; any other verdict
        # replaces the earlier one (a reopening withdrawn, a fuller reopening, a blocked card judged once unblocked),
        # the earlier kept in the step's history
        num = lambda x: str(x).split("-")[0].lstrip("0")   # noqa: E731
        first = (s.get("stills") or [None])[0]
        if s["state"] == state and (not still or (first and num(first) == num(still))) and \
                (state != "reopened" or (what or "") == (s.get("words") or "")):
            return f"{card} already judged ({s['state']}): nothing judged is done again"
        s.setdefault("history", []).append({k: s.get(k) for k in ("state", "at", "stills", "words", "blocked_by")})
        s["stills"] = []
    why = R.quest_order_ok(rec, s)
    if why:
        raise SystemExit(f"walklist: {why}")
    stills = [still, *(also or [])] if still else []
    sides = [still_here(x) for x in stills]          # refused here when a still is not on the build VM
    if verdict != "skip":
        for sd in sides:
            why = outside_room(json.loads(sd.read_text()).get("state") or {}, sd.stem)
            if why:
                raise SystemExit(f"walklist: {why}")
    said = f"{card} not judgeable here: {what}"
    if verdict != "skip":
        if s.get("stage") is None:
            said = ledger(card, verdict, still, what, also, run, doubt=doubt or "")
        elif s.get("last_stage"):
            stages = [x for x in rec["steps"] if x["card"] == card and x is not s]
            bad = [x for x in stages if x["state"] != "seen"] + ([s] if verdict == "reopen" else [])
            said = (ledger(card, "seen", still, "", also, run, doubt=doubt or "") if not bad else
                    ledger(card, "reopen", still, "; ".join(f"stage {x['stage']}: {x.get('words') or what}"
                                                             for x in bad), also, run, doubt=doubt or ""))
        else:
            said = f"{card} stage {s['stage']} {verdict}"
    R.crash("after-ledger")
    where = {}
    if sides:
        st = (json.loads(sides[0].read_text()).get("state") or {})
        from tools.ingame import walkfilm as W
        where = {"place": W.place_at(st, W.place_spots(), W.place_rooms()) or s.get("place"), "cell": st.get("cell"),
                 "pos": st.get("pos"), "still": sides[0].stem}
    rec["where"] = {**where, "at": R.now()} if where else rec.get("where", {})
    R.mark(rec, s, state, stills=[p.stem for p in sides], words=what,
           blocked_by=(what[len("blocked by "):].split()[0].rstrip(":,;") if verdict == "skip" and what.startswith("blocked by ")
                       else None))
    poke(f"judged {card}")   # the board reads the record: the verdict shows at once
    film_event({"kind": "judged", "card": card, "stage": stage, "verdict": verdict, "still": still})
    film_sync()
    return said


def film_sync() -> None:
    """The film's closed pieces copied off the play machine after each step, and listed in the record; a failure here
    loses nothing judged (the pieces stay on the machine for the next sync, or the stop)."""
    from tools.ingame import walkfilm as W
    from tools.ingame import walkrecord as R
    w = W.running()
    if not w:
        return
    try:
        W.sync(w)
    except (OSError, subprocess.SubprocessError):
        return
    rec = R.read()
    if rec is not None:
        rec["film"] = {"part": w, "pieces": sorted(p.name for p in (W.FILMS / w / "seg").glob("*.mkv"))}
        R.write(rec)


def save(name: str, run=None, step: dict | None = None) -> str:
    """A named game save by the console, its still showing the console's answer, listed in the record."""
    run = run or subprocess.run
    from tools.ingame import walkrecord as R
    R_, rec = record()
    if not name.replace("_", "").isalnum():
        raise SystemExit("walklist: a save's name is letters, digits and _")
    r = run(["bash", str(REPO / "tools" / "ingame" / "hand.sh"), f"save-{name}", "-Console", f"save {name}",
             "-KeepConsole"], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"walklist: the save was not made: {(r.stderr or r.stdout).strip()[-300:]}")
    run(["bash", str(REPO / "tools" / "ingame" / "hand.sh"), f"save-{name}-closed", "-Keys", "TILDE"],
        capture_output=True, text=True)
    last = step or max((x for x in rec["steps"] if x["state"] in R.DONE + ("in hand",)), key=lambda x: x["at"] or "",
                       default=None)
    R.saved(rec, name, last)
    return f"save {name} listed (its still: {r.stdout.strip().splitlines()[-1] if r.stdout.strip() else 'none'}); read the console's answer in it"


GAME_START_S = 900   # the one start routine (walk_ready.sh), measured 5 to 9 minutes from a stopped machine


def _act(cmd: list, timeout: float | None = None) -> int:
    try:
        return subprocess.run(cmd, cwd=REPO, timeout=timeout).returncode
    except subprocess.TimeoutExpired:
        return 124


def resume(probe=None, act=None) -> list[str]:
    """Whatever is down is started (the play machine, the game, the film), then the record says what is next. The game,
    when down, is started by the one start routine (walk_ready.sh, never --keep: there is no game to keep), within
    GAME_START_S; past it, or failed, resume stops with one plain line (2026-12-10 22:19: with the game down it hung 13
    minutes, the first-person step nesting itself)."""
    joined = join()
    R_, rec = record()
    probe = probe or machine_probe
    act = act or _act
    done = [f"joined the session: {', '.join(joined)}"] if joined else []
    state = probe()
    if state["machine"] != "up":
        done.append("the play machine started")
        act([str(REPO / "infra" / "gpu-box" / "run.sh"), "up"])
    if not state["game"]:
        rc = act(["bash", str(REPO / "tools" / "ingame" / "walk_ready.sh")], timeout=GAME_START_S)
        if rc:
            raise SystemExit(f"walklist resume: the game did not start (walk_ready.sh {'ran past ' + str(GAME_START_S // 60) + ' minutes' if rc == 124 else 'failed, exit ' + str(rc)}, its lines above); "
                             "start it by hand with tools/ingame/walk_ready.sh, then run walklist resume again")
        done.append("the game started (it was down: the one start routine, into the world)")
    if not state["recording"]:
        done.append("the film's next part started")
        act([sys.executable, "-m", "tools.ingame.walkfilm", "start", "--session", "--continue"])
    rec = R_.read()
    return done + [R_.next_text(rec)]


def machine_probe() -> dict:
    from tools.ingame import walkfilm as W
    run = str(REPO / "infra" / "gpu-box" / "run.sh")
    st = subprocess.run([run, "streaming"], capture_output=True, text=True).stdout.strip()
    if st in ("stopped", "unknown", ""):
        return {"machine": "down", "game": False, "recording": False}
    game = "yes" in subprocess.run([run, "ps", 'if (Get-Process SkyrimSE -EA SilentlyContinue) { "yes" }'],
                                   capture_output=True, text=True).stdout
    w = W.running()
    rec = bool(w) and "recorder running" in W.remote_status(w)
    return {"machine": "up", "game": game, "recording": rec}


# --- the wake -------------------------------------------------------------------------------------------------------

def ready_commit(state: Path = STATE) -> str | None:
    try:
        return json.loads((state / "ready.json").read_text())["commit"]
    except (OSError, ValueError, KeyError):
        return None


def main_ready(ready: str | None, repo: Path = REPO) -> bool:
    """Main is ready when the shared test's last green run judged a commit with no change to game files after it."""
    if not ready:
        return False
    head = subprocess.run(["git", "-C", str(repo), "rev-parse", "origin/main"], capture_output=True, text=True).stdout.strip()
    if not head:
        return False
    if subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", ready, head], capture_output=True).returncode:
        return False
    later = subprocess.run(["git", "-C", str(repo), "log", "--format=%h", f"{ready}..{head}", "--",
                            "newworld", "plugin", "papyrus", "tools", "mods", "infra", "skse"],
                           capture_output=True, text=True).stdout.split()
    return not later


def wake_line(g: dict, ready: str | None, ready_ok: bool, last: dict) -> str | None:
    """The one wake of a loop's turn: when nothing is being fixed, main is ready and cards wait for the update, once
    per ready commit; None otherwise."""
    if g.get("live") or g["fixing"] or not ready_ok or not g["waiting"] or last.get("ready") == ready:
        return None   # the update waits until the walk has ended and every fix is in
    n = len(g["waiting"]) + len(g["cards"])
    return (f"a full update is ready: {n} cards (main at {ready[:9]}); start the play machine, update it "
            f"(tooling/update_play_machine.sh) and walk the one list (python3 -m tools.ingame.walklist)")


def wake_check(g: dict | None = None, state: Path = STATE) -> str | None:
    from tools.ingame import walkrecord as R
    g = g or gather()
    g = {**g, "live": g.get("live", R.live(R.read()))}
    if asked(state) is None:
        return None   # no walk asked by the owner: no wake, nothing appended
    ready = ready_commit(state)
    wf = state / WAKE.name
    last = json.loads(wf.read_text()) if wf.exists() else {}
    line = wake_line(g, ready, main_ready(ready), last)
    if line:
        with (state / "agent-wake-pending").open("a") as h:
            h.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} job walklist: {line}\n")
        wf.write_text(json.dumps({"ready": ready, "at": time.time()}))
    return line


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.ingame.walklist", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("verb", nargs="?", default="list",
                    choices=("list", "json", "session", "next", "resume", "begin", "seen", "reopen", "skip", "save",
                             "wake-check", "papyrus", "machine", "end", "asked"))
    ap.add_argument("--words", help="asked: the owner's own words asking for a walk session")
    ap.add_argument("--clear", action="store_true", help="asked: withdraw the recorded ask")
    ap.add_argument("card", nargs="?")
    ap.add_argument("--still"); ap.add_argument("--what", default=""); ap.add_argument("--also", action="append")
    ap.add_argument("--stage", type=int, help="a quest's stage (its steps are its stages, in order)")
    ap.add_argument("--doubt", default=None, help="seen or reopen: the ways this look could be wrong (that would reverse "
                    "the verdict) and the check done for each, or 'none: <why>'")
    ap.add_argument("--blocked-by", help="skip: the card whose fault stops this one being judged; judge it later")
    a = ap.parse_args(argv)
    # the play machine is on the meter while a walk runs: every heavy job a step starts on the build VM (a place's world
    # build for a still) takes the admission's top class, as the update does, unless its caller set one (the shared test's
    # wake-check keeps its background class; 2026-12-10 20:06: the walk's first step waited ten minutes behind lane work)
    os.environ.setdefault("ARGONIA_HEAVY_PRIORITY", "1")
    if a.verb == "list":
        print(text(gather()))
    elif a.verb == "json":
        print(json.dumps(gather(), indent=1))
    elif a.verb == "session":
        rec = session(a.card)
        print(f"session {rec['session']}: {len(rec['steps'])} steps recorded in {Path(os.environ.get('WALK_SESSION_DIR', STATE / 'walk-session')) / 'record.json'}")
        from tools.ingame import walkrecord as R
        print(R.next_text(rec))
    elif a.verb == "next":
        R, rec = record()
        print(R.next_text(rec))
    elif a.verb == "resume":
        machine_of_record()
        print("\n".join(resume()))
    elif a.verb == "machine":
        was, now_c = machine_of_record()
        print(f"walk record: machine {str(now_c)[:9]}" + (f" (was {str(was)[:9]})" if was != now_c else " (unchanged)"))
    elif a.verb == "begin":
        if not a.card:
            ap.error("begin <card> [--stage N]")
        s = begin(a.card, a.stage)
        print(f"in hand: step {s['n']} {s['card']}" + (f" stage {s['stage']}" if s.get("stage") is not None else ""))
    elif a.verb in ("seen", "reopen", "skip"):
        if not a.card or (a.verb != "skip" and not a.still):
            ap.error(f"{a.verb} <card> --still N [--stage N]")
        what = f"blocked by {a.blocked_by}" + (f": {a.what}" if a.what else "") if a.blocked_by else a.what
        print(judge(a.card, a.verb, a.still, what, a.also, a.stage, doubt=a.doubt))
        R, rec = record()
        print(R.next_text(rec))
    elif a.verb == "papyrus":
        print(papyrus())
    elif a.verb == "end":
        print(end())
    elif a.verb == "asked":
        if a.clear:
            print("walk ask cleared" if unask() else "no walk ask was recorded")
        elif a.words:
            ask(a.words)
        print(asked_text())
    elif a.verb == "save":
        if not a.card:
            ap.error("save <name>")
        print(save(a.card))
    else:
        if asked() is None:
            print("no wake: an update is ready to copy, and no walk session is asked by the owner")
            return 0
        line = wake_check()
        print(line or "no wake: something is still being fixed, main is not ready, nothing waits, or already woken")
    return 0


if __name__ == "__main__":
    sys.exit(main())
