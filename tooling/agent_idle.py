#!/usr/bin/env python3
"""Which of this session's agents are still warm, and what waking one costs against a fresh start.

    agent_idle.py [--session DIR]               one line per subagent of the newest session
    agent_idle.py <id> [--session DIR]          that agent's line; exit 0 warm, 3 expired
    agent_idle.py handover <id> --out FILE      what a successor needs, pulled from the transcript by script

An agent's context is stored in the one-hour cache; idle past 60 minutes it has expired, and waking the agent stores
its whole context again (context x the model's one-hour store price). A fresh agent starts at about 41k tokens.
The wake price is a percentage of the weekly allowance (1% is about $19), never dollars (owner ruling A-usage-in-percent).
The rule this serves (CLAUDE.md, Agents): an agent idle past the expiry is never woken for new work; the lead starts
a new agent of the same type, briefed from the ledgers, the handover file and `agent_idle.py handover`.
"""
import argparse
import calendar
import glob
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import session_tokens as st  # noqa: E402

EXPIRY_MIN = 60
FRESH_TOKENS = 41_000
USD_PER_PERCENT = 19.0
PICTURES = (
    "If you make or change a place, a kit, a room or its furnishing, put plenty of your pictures in the owner's gallery as you make them, "
    "at least one every two hours: `python3 tooling/gallery.py add <place> <still> --title \"<what it is>\" --note \"<what it shows>\"` "
    "(which pictures: skill place-system, Planner sessions). The owner, 2026-12-23: \"I would like to see lots of "
    "images from the place/kit agents as they go along ... I just want to see the work unfolding\".")


def newest_session(root=None):
    if root is None:  # the main tree's project folder, also from a worktree
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        common = os.popen(f"git -C '{here}' rev-parse --path-format=absolute --git-common-dir 2>/dev/null").read().strip()
        root = os.path.dirname(common) if common else here
    pd = st.project_dir(root)
    dirs = [d for d in glob.glob(os.path.join(pd, "*", "subagents")) if os.path.isdir(d)]
    return max(dirs, key=os.path.getmtime) if dirs else None


def _records(path, tail=None):
    """Each record; with tail, only those in the file's last `tail` bytes (a transcript runs to hundreds of MB)."""
    f = open(path, "rb")
    size = os.path.getsize(path)
    if tail and size > tail:
        f.seek(size - tail)
        f.readline()
    for raw in f:
        line = raw.decode("utf-8", "replace")
        try:
            yield json.loads(line)
        except ValueError:
            continue


def _ts(r):
    t = r.get("timestamp")
    if not t:
        return None
    return calendar.timegm(time.strptime(t[:19], "%Y-%m-%dT%H:%M:%S"))


def read_agent(path):
    """{id, type, description, model, last_t, context} from one subagent transcript."""
    aid = os.path.basename(path)[len("agent-"):-len(".jsonl")]
    meta = {}
    mp = path[:-len(".jsonl")] + ".meta.json"
    if os.path.exists(mp):
        try:
            meta = json.load(open(mp))
        except ValueError:
            pass
    last_t, ctx, model = None, 0, meta.get("model")
    for r in _records(path, tail=4 << 20):
        t = _ts(r)
        if t:
            last_t = t
        m = r.get("message") or {}
        u = m.get("usage") if isinstance(m, dict) else None
        if u and m.get("model") != "<synthetic>":
            ctx = (u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0) + \
                (u.get("cache_creation_input_tokens") or 0)
            model = m.get("model") or model
    return {"id": aid, "type": meta.get("agentType", "?"), "description": meta.get("description", ""),
            "model": model, "last_t": last_t or os.path.getmtime(path), "context": ctx}


def wake_percent(model, tokens):
    p = st.PRICES.get(model)
    return None if not p else tokens * p[0] * st.STORE_1H / 1e6 / USD_PER_PERCENT


def line(a, now):
    idle = (now - a["last_t"]) / 60
    state = "EXPIRED" if idle > EXPIRY_MIN else f"expires in {int(EXPIRY_MIN - idle)} min"
    wake, fresh = wake_percent(a["model"], a["context"]), wake_percent(a["model"], FRESH_TOKENS)
    price = "wake UNPRICED" if wake is None else f"wake {wake:.2f}% vs fresh {fresh:.2f}% of the week"
    return (f"{a['id']}  {a['type']:<14} idle {idle:5.0f} min  ctx {a['context'] / 1e3:6.0f}k  {state:<18} {price}"
            f"  {a['description'][:50]}")


def _text(content):
    if isinstance(content, str):
        return content
    out = []
    for b in content or []:
        if isinstance(b, dict) and b.get("type") == "text":
            out.append(b.get("text", ""))
    return "\n".join(out)


def handover(path, out):
    """The successor's packet: first brief, later messages, last three returns, commits, worktree and branch."""
    msgs, returns, shas, trees, branches = [], [], [], set(), set()
    for r in _records(path):
        m = r.get("message") or {}
        if not isinstance(m, dict):
            continue
        c = m.get("content")
        if r.get("type") == "user":
            t = _text(c) if isinstance(c, str) or any(
                isinstance(b, dict) and b.get("type") == "text" for b in (c or [])) else ""
            if t.strip():
                msgs.append(t.strip())
            for b in c if isinstance(c, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    res = b.get("content")
                    res = res if isinstance(res, str) else _text(res)
                    shas += re.findall(r"^\[[\w/.-]+ ([0-9a-f]{7,40})\]", res or "", re.M)
                    branches.update(re.findall(r"^\[([\w/.-]+) [0-9a-f]{7,40}\]", res or "", re.M))
        elif r.get("type") == "assistant":
            t = _text(c).strip()
            for b in c if isinstance(c, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    inp = b.get("input") or {}
                    if b.get("name") == "SubagentHandback":
                        t = str(inp.get("message", ""))
                    trees.update(re.findall(r"(~?/[\w./-]*/wt/[\w.-]+)", json.dumps(inp)))
            if t:
                returns.append(t)
    with open(out, "w") as f:
        f.write(f"# Handover for agent {os.path.basename(path)[6:-6]}\n\n")
        f.write(f"Made by script from {path}, no model. A Haiku `find` agent may be given this file and that "
                "transcript path to pull further particulars.\n\n")
        f.write("## First brief\n\n" + (msgs[0] if msgs else "(none)") + "\n\n")
        f.write("## Later messages to it\n\n" + ("\n\n---\n\n".join(msgs[1:]) or "(none)") + "\n\n")
        f.write("## Its last three returns\n\n" + ("\n\n---\n\n".join(returns[-3:]) or "(none)") + "\n\n")
        f.write("## Standing order: pictures as you go\n\n" + PICTURES + "\n\n")
        f.write("## Commits\n\n" + ("\n".join(dict.fromkeys(shas)) or "(none)") + "\n\n")
        f.write("## Worktree and branch\n\n" + ("\n".join(sorted(trees)) or "(none seen)") + "\n" +
                ("\n".join(sorted(branches)) or "(no branch seen)") + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("args", nargs="*")
    ap.add_argument("--session")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    d = a.session or newest_session()
    if not d:
        print("no session with subagents found", file=sys.stderr)
        return 2
    if a.session and not d.rstrip("/").endswith("subagents") and os.path.isdir(os.path.join(d, "subagents")):
        d = os.path.join(d, "subagents")
    now = time.time()
    if a.args[:1] == ["handover"]:
        if len(a.args) != 2 or not a.out:
            print("usage: agent_idle.py handover <id> --out FILE", file=sys.stderr)
            return 2
        p = os.path.join(d, f"agent-{a.args[1]}.jsonl")
        if not os.path.exists(p):
            print(f"no transcript {p}", file=sys.stderr)
            return 2
        handover(p, a.out)
        print(a.out)
        return 0
    if a.args:
        p = os.path.join(d, f"agent-{a.args[0]}.jsonl")
        if not os.path.exists(p):
            print(f"no transcript {p}", file=sys.stderr)
            return 2
        ag = read_agent(p)
        print(line(ag, now))
        return 3 if (now - ag["last_t"]) / 60 > EXPIRY_MIN else 0
    for ag in sorted((read_agent(p) for p in glob.glob(os.path.join(d, "agent-*.jsonl"))),
                     key=lambda x: -x["last_t"]):
        print(line(ag, now))
    return 0


if __name__ == "__main__":
    sys.exit(main())
