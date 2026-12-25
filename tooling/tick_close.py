#!/usr/bin/env python3
"""What was done about each owed line of the tick, and whether the tick may end (tooling/tick.md): the clerk's, every 20
minutes, and the lead's, every hour.

    python3 tooling/tick_readings.py assign <line id>... --to <agent id|cloud:<session>|lead> --how "<what was sent or done>"
    python3 tooling/tick_readings.py assign <line id>... --held "<the measured dependency it waits for>"
    python3 tooling/tick_readings.py done <line id>... --evidence "<what was read, looked at or made>"
    python3 tooling/tick_readings.py show <line id|duty>...          lines whole
    python3 tooling/tick_readings.py hand <line id>... --why "<the judgement it needs>" [--urgent]     to the lead
    python3 tooling/tick_readings.py close [--cannot <line id> --why "<one sentence>"]...              the clerk's tick
    python3 tooling/tick_readings.py mine                            opens the lead's tick: what was handed to him, his own lines
    python3 tooling/tick_readings.py close --lead [--cannot ..]      the lead's tick

Every owed line has an id that stays while the thing is owed (`places-3f2a`: its duty and a hash of what it is about, never
of its figures). An assignment stands until its line's cause changes, its agent ends, or its figures have not moved for
STALE_TICKS ticks (TAKEN_OVER for a cloud session, LEAD_TICKS when the lead took it himself, HELD_TICKS when it is held); then the line is open again and says
so. An assignment to an agent of this machine counts only when a message went to it, read from the lead's own transcript.

The lines of LEAD_DUTIES are the lead's alone: `done` or `assign` on one is refused unless his tick is open (`mine`). They and
the lines handed to him never hold the clerk's tick open; what the clerk's `close` prints is his return, the urgent first. A
handed line is printed first at every tick until the lead answers it. The lead's `close` exits 0 only when those are answered
as well. What it prints under REPLY is his whole reply. A line that cannot be closed is said with --cannot and why; the tick
then ends unclosed and the next one prints that first.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
STORE, NOW, CLOSED, RIGHT = "tick-assignments.json", "tick-now.json", "tick-closed.jsonl", "tick-put-right.json"
STALE_TICKS, LEAD_TICKS, HELD_TICKS, DONE_TICKS = 3, 1, 9, {"lanes": 3}
TAKEN_OVER = {"cloud": 1}      # a cloud session woken and not moved by the next tick is taken over by a local agent
ONCE = re.compile(r"^(cloud|broken|memory|cures)$|killed for memory")   # one event or one state read: done stands while its words do
LEAD_DUTIES = ("speed", "lanes", "broken", "ledger", "idle", "orders")   # his own conversations and acts
LEAD = "tick-lead.json"        # {opened, closed}: when the lead's own tick was last opened and closed
LEAD_S = 75 * 60               # his tick is hourly: past this without a close it is said first
SAME_TICK_S = 10 * 60          # the readings run twice within this are one tick
TOLD_S = 60 * 60               # a message to an agent this long ago still tells it (tick.md: never the same within the hour)
AGE = re.compile(r"(,? ?flat for \d+ rows \([\d.]+ h\))|(started )?[\d.]+ ?(h|hours?|min|minutes?|s|seconds?)\b( old| ago| since started)?"
                 r"|(?<=running )\d+m?\b|\(written to .*\)")
NUM = re.compile(r"(?<![\w.-])\d+(\.\d+)?%?(?![\w-])")
# what a line is about, where its words also hold figures or reasons that move
SPEED_S = 50 * 60              # what was done about a speed line stands to his next hour, which reads the number again
KEYS = {"speed": r"speed: ([^:]+?)(?: by \d+ lanes)?:", "jobs": r"running [^:]*: (\S+)|killed for memory: \S+ (pid\d+)|(the studio's tree)", "ended": r"ended: (\S+)", "places": r"place ([^:]+):|(unstated: [^:]+):", "rulings": r"([^:]+):",
        "mains_findings": r"([^:]+):", "gallery": r"gallery: (?:\d+ (pictures)|no picture in [\d.]+ h from (\w+)|the kit branch (\S+))",
        "lanes": r"lane (\w+)", "cloud": r"PR (\d+ \S+)", "broken": r"(.{0,90})", "memory": r"grew since the last reading: (.*?) [\d.]+ ->",
        "gap": r"(gap)", "cures": r"(\S+):", "lost": r"(lost work)", "inbox": r"(the owner(?:'s inbox)?)"}
EXCUSE = re.compile(r"next tick|not done|no time|\blater\b|look again|will do|to do|too many|ran out|asked it\W*$", re.I)


def value(line: str) -> str:
    """A line without its ages: the same while nothing has moved."""
    return re.sub(r"\s+", " ", AGE.sub("", line)).strip()


def cause(line: str) -> str:
    """A line without its figures: the same while the thing owed is the same thing."""
    return NUM.sub("#", value(line))


def key(duty: str, line: str) -> str:
    m = re.search(KEYS[duty], line) if duty in KEYS else None
    return next((g for g in m.groups() if g), m[0]) if m and m.groups() else cause(line)


def _short(duty: str, words: str) -> str:
    return f"{duty}-{hashlib.sha1(f'{duty} {words}'.encode()).hexdigest()[:4]}"


def identify(duty: str, lines: list[str]) -> list[dict]:
    """Each owed line with its id; two lines about one thing are told apart by their words."""
    keys = [key(duty, x) for x in lines]
    return [{"id": _short(duty, k if keys.count(k) == 1 else f"{k} {cause(x)}"), "duty": duty, "text": x, "value": value(x),
             "cause": cause(x) if duty not in ("places", "mains_findings", "rulings", "jobs", "gallery", "memory", "lanes", "speed") else k}
            for x, k in zip(lines, keys)]


def _read(name: str, state: Path) -> dict:
    try:
        return json.loads((state / name).read_text())
    except (OSError, ValueError):
        return {}


def _write(name: str, d: dict, state: Path) -> None:
    state.mkdir(parents=True, exist_ok=True)
    tmp = state / f"{name}.tmp"
    tmp.write_text(json.dumps(d, indent=1))
    tmp.replace(state / name)


# ---- what the lead's own transcript shows --------------------------------------------------------------------------

def transcript() -> str | None:
    """The lead's transcript: the session whose agents are the newest."""
    sys.path.insert(0, str(REPO / "tooling"))
    import agent_idle as AI
    sub = AI.newest_session()
    f = os.path.dirname(sub) + ".jsonl" if sub else None
    return f if f and os.path.exists(f) else None


def acts(path: str | None, tail: int = 48 << 20) -> list[dict]:
    """[{t, tool, input}] of every tool the lead called, and {t, tool: "compacted"} where his conversation was."""
    if not path:
        return []
    sys.path.insert(0, str(REPO / "tooling"))
    import agent_idle as AI
    out = []
    for r in AI._records(path, tail=tail):
        t = AI._ts(r)
        if r.get("subtype") == "compact_boundary":
            out.append({"t": t, "tool": "compacted", "input": {}})
        c = (r.get("message") or {}).get("content") if isinstance(r.get("message"), dict) else None
        for b in c if isinstance(c, list) and r.get("type") == "assistant" else []:
            if isinstance(b, dict) and b.get("type") == "tool_use":
                out.append({"t": t, "tool": b.get("name"), "input": b.get("input") or {}, "id": b.get("id")})
    return out


def agents(session: str | None, now: float) -> dict[str, dict]:
    """{id: {type, description, last, launched, parent, tool}} of the session's agents that wrote within the last hours."""
    sys.path.insert(0, str(REPO / "tooling"))
    import agent_idle as AI
    out = {}
    for f in glob.glob(os.path.join(session or "/nonexistent", "agent-*.jsonl")):
        if now - os.path.getmtime(f) > 6 * 3600:
            continue
        a = AI.read_agent(f)
        try:
            meta = json.load(open(f[:-len(".jsonl")] + ".meta.json"))
        except (OSError, ValueError):
            meta = {}
        out[a["id"]] = {"type": a["type"], "description": a["description"], "last": a["last_t"], "parent": meta.get("parentAgentId"),
                        "tool": meta.get("toolUseId"), "path": f}
    return out


HELPERS = ("find", "run", "research", "reader", "inspector", "rulings-reader", "trawl", "tally", "corpus-find", "web-fetch", "Explore",
           "claude-code-guide", "paper-player", "rulings-scout", "tick-clerk")


def lanes(who: dict, now: float) -> list[str]:
    """The lead's own running agents: each is asked whether it nears its bar (tick.md), a helper that only reads is none."""
    return [f"lane {i} ({a['type']}, {a['description'][:50]}): has it its bar and the measure of it, and is it nearer "
            "to it than at your last hour? (done --evidence: the bar and what moved; where it has not, the cause and what you changed)"
            for i, a in sorted(who.items()) if not a["parent"] and a["type"] not in HELPERS and "tick clerk" not in a["description"].lower() and now - a["last"] < 3600]


def unread_ledger(did: list[dict], name: str = "lead-rulings.md") -> list[str]:
    """The lead's own rulings are read whole at a session's start and after each compaction."""
    cut = max((a["t"] for a in did if a["tool"] == "compacted" and a["t"]), default=0)
    if any(name in json.dumps(a["input"]) and a["t"] and a["t"] > cut for a in did if a["tool"] in ("Read", "Bash")):
        return []
    when = time.strftime("%H:%MZ", time.gmtime(cut)) if cut else "this session began"
    return [f"your own ledger ~/.argonia/state/{name} has not been read since {'the compaction of ' if cut else ''}{when}: read it whole"]


def cold_sends(did: list[dict], who: dict, since: float) -> list[str]:
    """Messages of this tick to an agent quiet for over five minutes with no `agent_idle.py` run in the 20 minutes before."""
    out = []
    checks = [(a["t"] or 0, str(a["input"].get("command", ""))) for a in did if a["tool"] == "Bash" and "agent_idle.py" in str(a["input"].get("command", ""))]
    for a in did:
        to = str(a["input"].get("to", ""))
        if a["tool"] != "SendMessage" or (a["t"] or 0) < since or to not in who:
            continue
        if any(a["t"] - 1200 <= t <= a["t"] and (to in c or not re.search(r"\ba[0-9a-f]{16}\b", c)) for t, c in checks):
            continue
        if a["t"] - _last_before(who[to]["path"], a["t"]) > 300:
            out.append(to)
    return [f"sent to {', '.join(sorted(set(out)))} after a quiet spell with no agent_idle.py first: run it on each now, and end the "
            "ones it says are expired in favour of a successor"] if out else []


def _last_before(path: str, t: float) -> float:
    import agent_idle as AI
    return max((x for x in (AI._ts(r) for r in AI._records(path, tail=16 << 20)) if x and x < t), default=t)


def unread_orders(did: list[dict], since: float) -> list[str]:
    """Agents launched, or long orders sent, this tick with no rulings-reader asked in the hour before."""
    asked = [a["t"] for a in did if a["tool"] == "Agent" and a["input"].get("subagent_type") in ("rulings-reader", "rulings-scout")]
    out = []
    for a in did:
        if (a["t"] or 0) < since or a["tool"] not in ("Agent", "SendMessage", "RemoteTrigger"):
            continue
        i = a["input"]
        if a["tool"] == "Agent" and i.get("subagent_type") in HELPERS or len(json.dumps(i)) < 900:
            continue
        if not any(a["t"] - 3600 <= t <= a["t"] for t in asked):
            out.append(str(i.get("summary") or i.get("description") or i.get("to") or a["tool"])[:50])
    return [f"{len(out)} orders sent with no rulings-reader asked in the hour before ({'; '.join(out[:4])}): ask it with their text now and "
            "send what it returns"] if out else []


def lead_duties(now: float, since: float, state: Path | None = None) -> dict[str, list[str]]:
    """The tick's duties that only the lead's own acts can show, since his own last tick."""
    since = _read(LEAD, state or STATE).get("closed", since)
    f = transcript()
    did, who = acts(f), agents(f[:-len(".jsonl")] + "/subagents" if f else None, now)
    return {"lanes": lanes(who, now), "ledger": unread_ledger(did), "idle": cold_sends(did, who, since), "orders": unread_orders(did, since)}


def cloud(out: str) -> list[str]:
    return [ln.strip() for ln in out.splitlines() if ln.startswith("PR ") and "QUIET" in ln]


def broken(root: Path = REPO, state: Path | None = None) -> list[str]:
    """The rows of "Likely being broken now" not yet put right: `done` on one settles it for as long as its words stand."""
    try:
        s = (root / "docs" / "rulings-for-current-work.md").read_text()
    except OSError:
        return []
    part = s.partition("## Likely being broken now")[2].partition("\n## ")[0]
    right = set(_read(RIGHT, state or STATE).get("rows", []))
    return [r for r in (ln[2:].strip() for ln in part.splitlines() if ln.startswith("- ")) if r not in right]


def words(x: dict) -> str:
    """What a line says is owed: while it is the same, an answer of the lead's to it stands."""
    if x["duty"] == "places":            # its figures are what it says; the branches its files moved on are not
        return re.split(r"; not known:|; main's own copy|; owner ", x["value"])[0]
    return x["value"] if x["duty"] in ("mains_findings", "rulings") else cause(x["text"])


def _grown(line: str) -> float:
    m = re.search(r"-> ([\d.]+) GB", line)
    return float(m[1]) if m else 0.0


def moved_on(x: dict, a: dict) -> bool:
    """Whether a line answered `done` says something new. A memory growth answered with a measurement comes back only when
    it reads over a tenth higher than the figure answered."""
    if x["duty"] == "memory":
        return _grown(x["text"]) > 1.1 * _grown(a.get("then", ""))
    return a["value"] != x["value"]


# ---- the tick's lines and what stands for them ---------------------------------------------------------------------

def settle(owed: dict[str, list[str]], now: float, alive, state: Path = STATE) -> dict:
    """The tick's lines, written as the tick that `close` closes, each assignment counted on or dropped."""
    prev, store = _read(NOW, state), _read(STORE, state)
    new_tick = not prev or now - prev.get("t", 0) > SAME_TICK_S
    items = [x for d, lines in owed.items() for x in identify(d, lines)]
    ids = {x["id"] for x in items}
    for i, a in list(store.items()):
        x = next((x for x in items if x["id"] == i), None)
        if x is None:
            a["gone"] = a.get("gone", 0) + new_tick                       # cured, or its reading failed: kept two ticks
            if a["gone"] > 2:
                del store[i]
        elif a["cause"] != x["cause"] or "done" in a and once(x) and moved_on(x, a):
            del store[i]
        else:
            a["gone"] = 0
            a["still"] = 0 if a["value"] != x["value"] else a.get("still", 0) + new_tick
            a["value"] = x["value"]
    was = {x["id"]: x["value"] for x in prev.get("items", [])} if new_tick else prev.get("was", {})
    tick = {"t": now if new_tick else prev["t"], "items": items, "was": was,
            "open_before": sorted(ids & set(prev.get("open", []))) if new_tick else prev.get("open_before", [])}
    _write(STORE, store, state)
    for x in items:
        x["state"] = standing(x, store.get(x["id"]), alive, now)
        if x["duty"] in LEAD_DUTIES and x["state"].split()[0] in ("OPEN", "STALE"):
            x["state"] = "LEAD'S HOUR " + x["state"]
    tick["open"] = [x["id"] for x in items if x["state"].split()[0] in ("OPEN", "STALE")]
    _write(NOW, tick, state)
    return tick


def once(x: dict) -> bool:
    return bool(ONCE.search(x["duty"]) or ONCE.search(x["text"]))


def standing(x: dict, a: dict | None, alive, now: float | None = None) -> str:
    """"OPEN ..", "STALE ..", or what stands for the line."""
    if not a:
        return "OPEN"
    if x["duty"] == "speed" and (now or time.time()) - a["at"] > SPEED_S:
        did = a.get("done") or a.get("how") or a.get("held") or a.get("ask") or ""
        return f"OPEN (has it fallen?) At {time.strftime('%H:%MZ', time.gmtime(a['at']))} it read [{a.get('then', '')[:160]}] and this was done: {did[:100]}. Now:"
    still = a.get("still", 0)
    if a.get("asked") == words(x) and "ask" not in a and x["duty"] not in LEAD_DUTIES:
        still = 0                  # the lead has answered these very words: never handed to him again until they change
    if "done" in a:
        n = 10**9 if once(x) else DONE_TICKS.get(x["duty"], 1)
        return f"done: {a['done']}" if still < n else f"OPEN (said done {still} ticks ago, still owed: {a['done'][:80]})" if n == 1 else "OPEN"
    if "ask" in a:
        return f"FOR THE LEAD{' URGENT' * bool(a.get('urgent'))}: {a['ask']}"
    if "held" in a:
        return f"held: {a['held']}" if still < HELD_TICKS else f"STALE held {still} ticks: measure what it waits for again ({a['held'][:80]})"
    to = a["to"]
    if re.fullmatch(r"a[0-9a-f]{16}", to) and not alive(to):
        return f"STALE {to} has ended: give it to its successor ({a['how'][:80]})"
    n = LEAD_TICKS if to == "lead" else TAKEN_OVER.get(x["duty"], STALE_TICKS)
    return f"with {to}: {a['how']}" if still < n else f"STALE with {to}, unmoved for {still} ticks ({a['how'][:80]})"


def _lint(words: str, what: str) -> str:
    words = " ".join((words or "").split())
    if len(words) < 20:
        raise SystemExit(f"{what}: say in a sentence what was sent, done, read or measured")
    if m := EXCUSE.search(words):
        raise SystemExit(f"{what}: {m[0]!r} is no answer: act on the line in this tick, or measure what it waits for")
    return words


def record(ids: list[str], state: Path = STATE, now: float | None = None, to: str = "", how: str = "", held: str = "",
           evidence: str = "", told=None, ask: str = "", urgent: bool = False) -> list[str]:
    tick, store = _read(NOW, state), _read(STORE, state)
    lines = {x["id"]: x for x in tick.get("items", [])}
    if bad := [i for i in ids if i not in lines]:
        raise SystemExit(f"no owed line {', '.join(bad)} at this tick (tick_readings.py show <duty>)")
    if his := [i for i in ids if lines[i]["duty"] in LEAD_DUTIES and not ask and not lead_open(state)]:
        raise SystemExit(f"{', '.join(his)}: the lead's own line, answered in his tick (tick_readings.py mine opens it)")
    if ask:
        row = {"ask": _lint(ask, "--why"), "urgent": urgent}
    elif held:
        row = {"held": _lint(held, "--held")}
    elif evidence:
        row = {"done": _lint(evidence, "--evidence")}
    else:
        if not re.fullmatch(r"lead|cloud:\S+|a[0-9a-f]{16}", to):
            raise SystemExit("--to: an agent's id, cloud:<session> or lead; else --held")
        if to.startswith("a") and told is not None and not told(to):
            raise SystemExit(f"no message went to {to} in the last hour: send it the line first, then assign it")
        row = {"to": to, "how": _lint(how, "--how")}
    if ask and not urgent and (again := [i for i in ids if store.get(i, {}).get("asked") == words(lines[i]) and "ask" not in store[i]]):
        raise SystemExit(f"{', '.join(again)}: the lead was handed this and answered it, and its words are the same: it stands")
    for i in ids:
        had = store.get(i, {}).get("asked")
        store[i] = {**row, **({"asked": words(lines[i])} if ask else {"asked": had} if had else {}), "cause": lines[i]["cause"], "value": lines[i]["value"], "then": lines[i]["text"], "still": 0, "at": now or time.time(), "tick": tick["t"]}
    _write(STORE, store, state)
    if put_right := [lines[i]["text"] for i in ids if evidence and lines[i]["duty"] == "broken"]:
        _write(RIGHT, {"rows": [*_read(RIGHT, state).get("rows", []), *put_right][-400:]}, state)
    return ids


def lead_open(state: Path = STATE) -> bool:
    d = _read(LEAD, state)
    return d.get("opened", 0) > d.get("closed", 0)


def mine(state: Path = STATE, now: float | None = None) -> str:
    """Opens the lead's tick and prints what is his: the lines handed to him, the urgent first, then his own duties'."""
    now, d = now or time.time(), _read(LEAD, state)
    if not lead_open(state):
        _write(LEAD, {**d, "opened": now}, state)
    tick, store = _read(NOW, state), _read(STORE, state)
    handed = sorted((x for x in tick.get("items", []) if "ask" in store.get(x["id"], {})), key=lambda x: not store[x["id"]].get("urgent"))
    own = [x for x in tick.get("items", []) if x["duty"] in LEAD_DUTIES and x not in handed and x["state"].startswith("LEAD'S HOUR")]
    out = [f"HANDED TO YOU ({len(handed)}):"] + [f"  {x['id']}  {standing(x, store[x['id']], None)}\n      {x['text']}" for x in handed]
    out += [f"YOURS ({len(own)}):"] + [f"  {x['id']}  {x['text']}" for x in own]
    stood = [(x, a) for x in tick.get("items", []) if (a := store.get(x["id"], {})).get("asked") == words(x) and "ask" not in a and x not in own]
    out += [f"STILL OWED, by your last answer ({len(stood)}; change the answer where it has not worked):"] * bool(stood)
    out += [f"  {x['id']}  {f"{a['to']}: {a['how']}" if "to" in a else a.get("held") or a.get("done")} (since {time.strftime('%H:%MZ', time.gmtime(a['at']))})\n      {x['text']}" for x, a in stood]
    return "\n".join(out + ["Answer each (assign, hold, done), then: python3 tooling/tick_readings.py close --lead"])


def told_lately(now: float | None = None):
    """Whether the lead's transcript, or a tick clerk's, shows a message to an agent, or its launch, within TOLD_S."""
    now, f = now or time.time(), transcript()
    who = agents(f[:-len(".jsonl")] + "/subagents" if f else None, now)
    clerks = [a["path"] for a in who.values() if a["type"] == "tick-clerk" or "tick clerk" in a["description"].lower()]
    did = [a for p in (f, *clerks) for a in acts(p) if a["t"] and now - a["t"] <= TOLD_S]
    calls = {a.get("id") for a in did if a["tool"] == "Agent"}
    return lambda i: any(a["tool"] == "SendMessage" and a["input"].get("to") == i for a in did) or who.get(i, {}).get("tool") in calls


def fresh(tick: dict, alive, state: Path = STATE, live=None, lead: bool = False) -> list[dict]:
    """The tick's lines still open now: the clerk's, or with `lead` the lead's and those handed to him. `live`: the lead's
    own duties read again, as his later acts may have met them."""
    store = _read(STORE, state)
    met = {d for d in ("ledger", "idle", "orders") if live is not None and not live.get(d)}
    out = []
    for x in tick.get("items", []):
        s = standing(x, store.get(x["id"]), alive)
        his = s.startswith("FOR THE LEAD") or x["duty"] in LEAD_DUTIES
        if his == lead and s.split()[0] in ("OPEN", "STALE", "FOR") and x["duty"] not in met:
            out.append({**x, "state": s})
    return out


def reply(tick: dict, state: Path = STATE, since: float | None = None) -> list[str]:
    """One line for each thing this tick assigned, held or did, or with `since` all done from then on: what the lead answers,
    and all of it."""
    store, by = _read(STORE, state), {}
    for i, a in store.items():
        if "ask" not in a and (a.get("tick") == tick["t"] if since is None else a.get("at", 0) >= since):
            by.setdefault(f"{a['to']}: {a['how']}" if "to" in a else f"held: {a['held']}" if "held" in a else f"done: {a['done']}", []).append(i)
    return [f"{', '.join(ids)}: {what}" for what, ids in sorted(by.items(), key=lambda q: q[1])]


def for_lead(tick: dict, state: Path = STATE) -> list[str]:
    """What the clerk returns: each line handed to the lead, the urgent first."""
    store = _read(STORE, state)
    got = [(x, store[x["id"]]) for x in tick.get("items", []) if "ask" in store.get(x["id"], {})]
    return [f"{'URGENT ' * bool(a.get('urgent'))}{x['id']}: {a['ask']}" for x, a in sorted(got, key=lambda q: not q[1].get("urgent"))]


def lead_late(now: float, state: Path = STATE) -> list[str]:
    d = _read(LEAD, state)
    ago = now - d.get("closed", now)
    return [f"THE LEAD'S HOUR IS OVERDUE: his tick was last closed {ago / 60:.0f} minutes ago"] if ago > LEAD_S else []


def last_unclosed(t: float | None, state: Path = STATE) -> list[str]:
    """What the tick at `t` left: said first by the next one."""
    if not t:
        return []
    try:
        rows = [json.loads(x) for x in (state / CLOSED).read_text().splitlines() if x.strip()]
    except (OSError, ValueError):
        rows = []
    mine = [r for r in rows if r["t"] == t and not r.get("lead")]
    if mine and mine[-1]["closed"]:
        return []
    when = time.strftime("%H:%MZ", time.gmtime(t))
    if not mine:
        return [f"THE TICK OF {when} WAS NEVER CLOSED (tick_readings.py close)"]
    return [f"THE TICK OF {when} COULD NOT CLOSE: {c['id']}: {c['why']}" for c in mine[-1]["cannot"]] or \
        [f"THE TICK OF {when} DID NOT CLOSE: {', '.join(mine[-1]['open'][:12])}"]


def close(alive, cannot: list[tuple[str, str]] = (), state: Path = STATE, now: float | None = None, live=None, costs=None,
          check: bool = False, lead: bool = False) -> tuple[int, str]:
    tick, now = _read(NOW, state), now or time.time()
    if not tick:
        return 1, "no tick to close: python3 tooling/tick_readings.py first"
    if lead and not lead_open(state):
        return 1, "the lead's tick is not open: python3 tooling/tick_readings.py mine first"
    left = fresh(tick, alive, state, live, lead)
    said = dict(cannot)
    if bad := [i for i in said if i not in {x["id"] for x in left}]:
        raise SystemExit(f"--cannot {', '.join(bad)}: not an open line of this tick")
    more = [x for x in left if x["id"] not in said]
    out = [f"OPEN {len(more)}: each is assigned, held or done before this tick ends"] * bool(more)
    out += [f"  {x['id']}  {x['state']}  {x['text'][:200]}" for x in more]
    if check:
        return (1 if more else 0), "\n".join(out)
    with (state / CLOSED).open("a") as f:
        f.write(json.dumps({"t": tick["t"], "at": now, "lead": lead, "closed": not left, "open": [x["id"] for x in more],
                            "cannot": [{"id": i, "why": _lint(w, "--why")} for i, w in said.items()]}) + "\n")
    if not more:
        d = _read(LEAD, state)
        if lead:
            _write(LEAD, {**d, "closed": now}, state)
        out += ["REPLY (this and nothing else):", *(reply(tick, state, d.get("opened")) if lead else for_lead(tick, state) or ["nothing for you"]), *(f"cannot close {i}: {w}" for i, w in said.items()),
                *([costs()] if costs and lead else [])]
    return (1 if left else 0), "\n".join(out)


def costs(state: Path = STATE, now: float | None = None) -> str:
    """AWS month to date and Claude's share of the week, each measured at most every few hours."""
    now, name = now or time.time(), "tick-costs.json"
    d = _read(name, state)
    if now - d.get("aws_t", 0) > 6 * 3600:
        import subprocess
        day = time.gmtime(now + 86400)
        r = subprocess.run(["aws", "ce", "get-cost-and-usage", "--region", "us-east-1", "--granularity", "MONTHLY", "--metrics", "UnblendedCost",
                            "--time-period", f"Start={time.strftime('%Y-%m-01', time.gmtime(now))},End={time.strftime('%Y-%m-%d', day)}"],
                           capture_output=True, text=True, timeout=60)
        if r.returncode == 0:
            d["aws"] = sum(float(x["Total"]["UnblendedCost"]["Amount"]) for x in json.loads(r.stdout)["ResultsByTime"])
            d["aws_t"] = now
    if now - d.get("claude_t", 0) > 2 * 3600:
        import agent_idle as AI
        import session_tokens as S
        sub = AI.newest_session()
        d["claude"] = S.total(S.usage_by_model(os.path.dirname(os.path.dirname(sub)), 7, now)) / AI.USD_PER_PERCENT if sub else None
        d["claude_t"] = now
    _write(name, d, state)
    aws = f"${d['aws']:.0f}" if d.get("aws") is not None else "not read"
    claude = f"{d['claude']:.0f}%" if d.get("claude") is not None else "not read"
    return f"AWS this month {aws}; Claude, last 7 days {claude} of a week's allowance"


def stop_hook(payload: dict, alive, state: Path = STATE, live=None) -> str | None:
    """The reason fed back once when the turn of the lead's tick ends unclosed; None lets it end. Never twice for one tick,
    never for a session that did not open it, never when a hook already kept the turn going."""
    opened, told = _read(LEAD, state).get("opened", 0), state / "tick-stop-told"
    if payload.get("stop_hook_active") or not lead_open(state) or told.exists() and told.read_text().strip() == str(opened):
        return None
    if not any(a["t"] and a["t"] >= opened - 900 and "tick_readings.py mine" in str(a["input"].get("command", ""))
               for a in acts(payload.get("transcript_path"), 8 << 20)):
        return None
    told.write_text(str(opened))
    rc, text = close(alive, state=state, live=live, check=True, lead=True)
    return (text + "\n" if rc else "") + "Close the tick: python3 tooling/tick_readings.py close --lead"
