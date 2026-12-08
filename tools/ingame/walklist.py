"""The one list of a session on the play machine: every card whose fix is in the game files the play machine holds and
which waits for its check, in one session, judged one by one.

    python3 -m tools.ingame.walklist                  the list: per card, where to stand and what to look for
    python3 -m tools.ingame.walklist begin <card>     the walker starts a card: a chapter of the film (and a mark of the
                                                      card's place or quest when it changes)
    python3 -m tools.ingame.walklist seen <card> --still N [--also M ...]
    python3 -m tools.ingame.walklist reopen <card> --still N --what "what the still shows"
                                                      the card judged: a fault row by the fault ledger, a pile card by
                                                      its check step (tooling/work_status.py), an owner item recorded
                                                      for the lead to confirm on its issue
    python3 -m tools.ingame.walklist wake-check       (the shared test, at its end) the lead is woken once, when nothing
                                                      is being fixed and main is ready: "a full update is ready: N cards"

The cards are the board's (tooling/projection.py): work pile cards, the owner's items and fault ledger rows. A card is
on the list when its fix is made and the play machine's game files hold it (its `deployed` step, its cure's commit);
the rest wait for the next full update, which the lead starts only when nothing is being fixed (the owner, chat
2026-12-07: fix everything, put all of it on the play machine, walk all of it, then repeat, the machine off between).

The order is a suggestion the walker may change as it goes: first every card that needs a fresh new game, together, in
one new game; then place by place (each place's stands in walking order, its rooms after, its people's talk last);
then each quest whole, start to end, from its own console start state. A stand is where to start looking, never a
constraint: the walker frames each thing as it judges best (place-walk, "The stills"). The film is one recording of
the whole session (`walkfilm start --session`), cut by place and quest afterwards; `begin` marks each card's chapter.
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
JUDGED = STATE / "walklist-judged.jsonl"      # owner items judged in a session, for the lead to confirm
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


def fault_stands(place: str, fid: str, places: Path = PLACES) -> list[str]:
    from tools.ingame import faults as F
    return [ln for ln in F.retakes(place, places) if re.search(rf"retake-{re.escape(place)}-{fid}(-[b-z])? ", ln)]


def walk_index(place: str, fid: str, places: Path = PLACES) -> int:
    """Where a row's first stand falls in its place's walking order (the fault ledger's retakes)."""
    from tools.ingame import faults as F
    lines = F.retakes(place, places)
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
    d = P.board_data(now)
    pile = P.load_pile(P.ROOT)
    steps = P.cards_of(P.pile_items(P.ROOT, pile, now))
    names = place_names()
    on = [c for c in d["board"] if c["state"] == "checking"]
    return {"cards": order([describe(c, steps.get(c["id"], []), names) for c in on]),
            "waiting": [c["id"] for c in d["board"] if c["state"] == "queued"],
            "fixing": [c["id"] for c in d["board"] if c["state"] in ("not started", "doing")
                       and not c["id"].startswith("last:")],
            "recording": d["checking"].get("walk")}


def text(g: dict) -> str:
    cards = g["cards"]
    lines = [f"{len(cards)} cards on the play machine wait for their check; {len(g['waiting'])} more are fixed and wait "
             f"for the next full update; {len(g['fixing'])} are still being fixed.",
             "The order below is a suggestion: change it as you go where another order saves a new game or a journey. "
             "A stand is where to start looking; frame each thing as you judge best.",
             "Begin each card with `walklist begin <card>`, judge it with `walklist seen|reopen <card> --still N`.",
             "Film the whole session: `walkfilm start --session` before the first move, `walkfilm stop` after the last; "
             "it is cut afterwards into one film per place and per quest, so begin every card (its caption) and stay in "
             "true first person (`hand.sh first`).",
             "Never close the game inside the session (a fresh new game from the game's own menu); if `walkfilm "
             "status` says the recorder stopped, run `walkfilm start --session --continue` at once."]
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
    return "\n".join(lines)


# --- judging --------------------------------------------------------------------------------------------------------

def film_event(ev: dict) -> None:
    from tools.ingame import walkfilm as W
    w = W.running()
    if w:
        W.append(w, ev)


def begin(card: str, g: dict | None = None) -> dict:
    """A card's chapter in the session's film, and a mark of its place or quest when that changes."""
    g = g or gather()
    c = next((x for x in g["cards"] if x["card"] == card), None)
    if c is None:
        raise SystemExit(f"walklist: {card} is not on the list (its fix is not on the play machine, or it is judged)")
    from tools.ingame import walkfilm as W
    w = W.running()
    if not w:
        raise SystemExit("walklist: no session is recording: start it with `python3 -m tools.ingame.walkfilm start --session`")
    evs = [json.loads(x) for x in W.log_path(w).read_text().splitlines() if x.strip()]
    chs = W.chapters(evs)
    now_subject = chs[-1]["subject"] if chs else None
    want = f"quest-{c['quest']}" if c["quest"] else c["place"]
    if want and want != now_subject:
        W.append(w, {"kind": "mark", **({"quest": c["quest"]} if c["quest"] else {"place": c["place"]})})
    W.append(w, {"kind": "card", "card": card, "title": c["title"]})
    W.append(w, {"kind": "note", "text": f"Now checking: {c['title']}"})
    return c


def pile_check_step(card: str, P=None) -> str | None:
    P = P or projection()
    steps = P.cards_of(P.pile_items(P.ROOT, P.load_pile(P.ROOT), time.time())).get(card, [])
    s = next((i for i in reversed(steps) if i.get("check") and not i["id"].endswith(":deployed")), None)
    return s["id"] if s else None


def judge(card: str, verdict: str, still: str, what: str = "", also: list | None = None, run=subprocess.run) -> str:
    """One card judged in the game, by its own ledger; the film gets the verdict as a caption."""
    if verdict not in ("seen", "reopen"):
        raise SystemExit("walklist: a card is judged seen or reopen")
    if verdict == "reopen" and not what:
        raise SystemExit("walklist: reopen needs --what (what the still shows)")
    evidence = f"still {still}" + (f", also {', '.join(map(str, also))}" if also else "")
    if card.startswith("fault:"):
        from tools.ingame import faults as F
        _, place, fid = card.split(":", 2)
        r = F.move(place, fid, verdict, None, still, what or None, also=also)
        said = f"{card} {r['state']}"
    elif card.startswith("item:"):
        JUDGED.parent.mkdir(parents=True, exist_ok=True)
        with JUDGED.open("a") as h:
            h.write(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "card": card,
                                "verdict": verdict, "evidence": evidence, "what": what}) + "\n")
        said = f"{card} {verdict}: recorded for the lead to confirm on issue {card.split(':')[1].split('.')[0]} ({JUDGED})"
    else:
        step = pile_check_step(card) if verdict == "seen" else card
        if not step:
            raise SystemExit(f"walklist: {card} has no check step in the pile")
        args = ([sys.executable, str(REPO / "tooling" / "work_status.py"), "done", step, "--evidence",
                 f"seen right in the game, {evidence}"] if verdict == "seen" else
                [sys.executable, str(REPO / "tooling" / "work_status.py"), "reopen", card, "--evidence",
                 f"reopened in the game, {evidence}: {what}"])
        r = run(args, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"walklist: work_status refused: {(r.stderr or r.stdout).strip()[-300:]}")
        said = f"{card} {verdict}"
    film_event({"kind": "judged", "card": card, "verdict": verdict, "still": still})
    return said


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
    if g["fixing"] or not ready_ok or not g["waiting"] or last.get("ready") == ready:
        return None
    n = len(g["waiting"]) + len(g["cards"])
    return (f"a full update is ready: {n} cards (main at {ready[:9]}); start the play machine, update it "
            f"(tooling/update_play_machine.sh) and walk the one list (python3 -m tools.ingame.walklist)")


def wake_check(g: dict | None = None, state: Path = STATE) -> str | None:
    g = g or gather()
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
    ap.add_argument("verb", nargs="?", default="list", choices=("list", "json", "begin", "seen", "reopen", "wake-check"))
    ap.add_argument("card", nargs="?")
    ap.add_argument("--still"); ap.add_argument("--what", default=""); ap.add_argument("--also", action="append")
    a = ap.parse_args(argv)
    if a.verb == "list":
        print(text(gather()))
    elif a.verb == "json":
        print(json.dumps(gather(), indent=1))
    elif a.verb == "begin":
        if not a.card:
            ap.error("begin <card>")
        c = begin(a.card)
        print(f"begun: {c['card']} ({c['title']})")
    elif a.verb in ("seen", "reopen"):
        if not a.card or not a.still:
            ap.error(f"{a.verb} <card> --still N")
        print(judge(a.card, a.verb, a.still, a.what, a.also))
    else:
        line = wake_check()
        print(line or "no wake: something is still being fixed, main is not ready, nothing waits, or already woken")
    return 0


if __name__ == "__main__":
    sys.exit(main())
