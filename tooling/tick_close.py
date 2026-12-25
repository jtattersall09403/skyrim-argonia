#!/usr/bin/env python3
"""What the lead did about each owed line of the tick, and whether the tick may end (tooling/tick.md).

    python3 tooling/tick_readings.py assign <line id>... --to <agent id|cloud:<session>|lead> --how "<what was sent or done>"
    python3 tooling/tick_readings.py assign <line id>... --held "<the measured dependency it waits for>"
    python3 tooling/tick_readings.py done <line id>... --evidence "<what was read, looked at or made>"
    python3 tooling/tick_readings.py show <line id|duty>...          lines whole
    python3 tooling/tick_readings.py close [--cannot <line id> --why "<one sentence>"]...

Every owed line has an id that stays while the thing is owed (`places-3f2a`: its duty and a hash of what it is about, never
of its figures). An assignment stands until its line's cause changes, its agent ends, or its figures have not moved for
STALE_TICKS ticks (TAKEN_OVER for a cloud session, LEAD_TICKS when the lead took it himself, HELD_TICKS when it is held); then the line is open again and says
so. An assignment to an agent of this machine counts only when a message went to it, read from the lead's own transcript.

`close` exits 0 only when no line is open. What it prints under REPLY is the lead's whole reply to the tick. A line that
cannot be closed is said with --cannot and why; the tick then ends unclosed and the next one prints that first.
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
SAME_TICK_S = 10 * 60          # the readings run twice within this are one tick
TOLD_S = 60 * 60               # a message to an agent this long ago still tells it (tick.md: never the same within the hour)
AGE = re.compile(r"(,? ?flat for \d+ rows \([\d.]+ h\))|(started )?[\d.]+ ?(h|hours?|min|minutes?|s|seconds?)\b( old| ago| since started)?"
                 r"|(?<=running )\d+m?\b|\(written to .*\)")
NUM = re.compile(r"(?<![\w.-])\d+(\.\d+)?%?(?![\w-])")
# what a line is about, where its words also hold figures or reasons that move
KEYS = {"jobs": r"(?:long job|running [^:]*): (\S+)|killed for memory: \S+ (pid\d+)|(the studio's tree)", "ended": r"ended: (\S+)", "places": r"place ([^:]+):", "rulings": r"([^:]+):",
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
             "cause": cause(x) if duty not in ("places", "mains_findings", "rulings", "jobs", "gallery", "memory", "lanes") else k}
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
           "claude-code-guide", "paper-player", "rulings-scout")


def lanes(who: dict, now: float) -> list[str]:
    """The lead's own running agents: each is a conversation this tick owes (tick.md), a helper that only reads is none."""
    return [f"lane {i} ({a['type']}, {a['description'][:50]}): talk with it about its approach and the quality of what it will "
            "deliver, and look at one piece of its evidence yourself (done --evidence: what you looked at and what you told it)"
            for i, a in sorted(who.items()) if not a["parent"] and a["type"] not in HELPERS and now - a["last"] < 3600]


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


def lead_duties(now: float, since: float) -> dict[str, list[str]]:
    """The tick's duties that only the lead's own acts can show."""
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
        elif a["cause"] != x["cause"]:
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
        x["state"] = standing(x, store.get(x["id"]), alive)
    tick["open"] = [x["id"] for x in items if x["state"].split()[0] in ("OPEN", "STALE")]
    _write(NOW, tick, state)
    return tick


def standing(x: dict, a: dict | None, alive) -> str:
    """"OPEN ..", "STALE ..", or what stands for the line."""
    if not a:
        return "OPEN"
    still = a.get("still", 0)
    if "done" in a:
        n = DONE_TICKS.get(x["duty"], 1)
        return f"done: {a['done']}" if still < n else f"OPEN (said done {still} ticks ago, still owed: {a['done'][:80]})" if n == 1 else "OPEN"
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
           evidence: str = "", told=None) -> list[str]:
    tick, store = _read(NOW, state), _read(STORE, state)
    lines = {x["id"]: x for x in tick.get("items", [])}
    if bad := [i for i in ids if i not in lines]:
        raise SystemExit(f"no owed line {', '.join(bad)} at this tick (tick_readings.py show <duty>)")
    if held:
        row = {"held": _lint(held, "--held")}
    elif evidence:
        row = {"done": _lint(evidence, "--evidence")}
    else:
        if not re.fullmatch(r"lead|cloud:\S+|a[0-9a-f]{16}", to):
            raise SystemExit("--to: an agent's id, cloud:<session> or lead; else --held")
        if to.startswith("a") and told is not None and not told(to):
            raise SystemExit(f"no message went to {to} in the last hour: send it the line first, then assign it")
        row = {"to": to, "how": _lint(how, "--how")}
    for i in ids:
        store[i] = {**row, "cause": lines[i]["cause"], "value": lines[i]["value"], "still": 0, "at": now or time.time(), "tick": tick["t"]}
    _write(STORE, store, state)
    if put_right := [lines[i]["text"] for i in ids if evidence and lines[i]["duty"] == "broken"]:
        _write(RIGHT, {"rows": [*_read(RIGHT, state).get("rows", []), *put_right][-400:]}, state)
    return ids


def told_lately(now: float | None = None):
    """Whether the lead's transcript shows a message to an agent, or its launch, within TOLD_S."""
    now, f = now or time.time(), transcript()
    did = [a for a in acts(f) if a["t"] and now - a["t"] <= TOLD_S]
    calls = {a.get("id") for a in did if a["tool"] == "Agent"}
    who = agents(f[:-len(".jsonl")] + "/subagents" if f else None, now)
    return lambda i: any(a["tool"] == "SendMessage" and a["input"].get("to") == i for a in did) or who.get(i, {}).get("tool") in calls


def fresh(tick: dict, alive, state: Path = STATE, live=None) -> list[dict]:
    """The tick's lines still open now. `live`: the lead's own duties read again, as his later acts may have met them."""
    store = _read(STORE, state)
    met = {d for d in ("ledger", "idle", "orders") if live is not None and not live.get(d)}
    out = []
    for x in tick.get("items", []):
        s = standing(x, store.get(x["id"]), alive)
        if s.split()[0] in ("OPEN", "STALE") and x["duty"] not in met:
            out.append({**x, "state": s})
    return out


def reply(tick: dict, state: Path = STATE) -> list[str]:
    """One line for each thing this tick assigned, held or did: what the lead answers, and all of it."""
    store, by = _read(STORE, state), {}
    for i, a in store.items():
        if a.get("tick") == tick["t"]:
            by.setdefault(f"{a['to']}: {a['how']}" if "to" in a else f"held: {a['held']}" if "held" in a else f"done: {a['done']}", []).append(i)
    return [f"{', '.join(ids)}: {what}" for what, ids in sorted(by.items(), key=lambda q: q[1])]


def last_unclosed(t: float | None, state: Path = STATE) -> list[str]:
    """What the tick at `t` left: said first by the next one."""
    if not t:
        return []
    try:
        rows = [json.loads(x) for x in (state / CLOSED).read_text().splitlines() if x.strip()]
    except (OSError, ValueError):
        rows = []
    mine = [r for r in rows if r["t"] == t]
    if mine and mine[-1]["closed"]:
        return []
    when = time.strftime("%H:%MZ", time.gmtime(t))
    if not mine:
        return [f"THE TICK OF {when} WAS NEVER CLOSED (tick_readings.py close)"]
    return [f"THE TICK OF {when} COULD NOT CLOSE: {c['id']}: {c['why']}" for c in mine[-1]["cannot"]] or \
        [f"THE TICK OF {when} DID NOT CLOSE: {', '.join(mine[-1]['open'][:12])}"]


def close(alive, cannot: list[tuple[str, str]] = (), state: Path = STATE, now: float | None = None, live=None, costs=None,
          check: bool = False) -> tuple[int, str]:
    tick = _read(NOW, state)
    if not tick:
        return 1, "no tick to close: python3 tooling/tick_readings.py first"
    left = fresh(tick, alive, state, live)
    said = dict(cannot)
    if bad := [i for i in said if i not in {x["id"] for x in left}]:
        raise SystemExit(f"--cannot {', '.join(bad)}: not an open line of this tick")
    more = [x for x in left if x["id"] not in said]
    out = [f"OPEN {len(more)}: each is assigned, held or done before this tick ends"] * bool(more)
    out += [f"  {x['id']}  {x['state']}  {x['text'][:200]}" for x in more]
    if check:
        return (1 if more else 0), "\n".join(out)
    with (state / CLOSED).open("a") as f:
        f.write(json.dumps({"t": tick["t"], "at": now or time.time(), "closed": not left, "open": [x["id"] for x in more],
                            "cannot": [{"id": i, "why": _lint(w, "--why")} for i, w in said.items()]}) + "\n")
    if not more:
        out += ["REPLY (this and nothing else):", *reply(tick, state), *(f"cannot close {i}: {w}" for i, w in said.items()),
                *([costs()] if costs else [])]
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
    """The reason fed back once when a tick's turn ends unclosed; None lets it end. Never twice for one tick, never for a
    session that did not run the tick, never when a hook already kept the turn going."""
    tick, told = _read(NOW, state), state / "tick-stop-told"
    if payload.get("stop_hook_active") or not tick or told.exists() and told.read_text().strip() == str(tick["t"]):
        return None
    if last_unclosed(tick["t"], state) == [] or any("COULD NOT" in x for x in last_unclosed(tick["t"], state)):
        return None
    if not any(a["t"] and a["t"] >= tick["t"] - 900 and "tick_readings.py" in str(a["input"].get("command", ""))
               for a in acts(payload.get("transcript_path"), 8 << 20)):
        return None
    told.write_text(str(tick["t"]))
    rc, text = close(alive, state=state, live=live, check=True)
    return (text + "\n" if rc else "") + "Close the tick: python3 tooling/tick_readings.py close"
