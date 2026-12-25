#!/usr/bin/env python3
"""The lead's handover: what a fresh session needs of the last one, written to a file instead of kept in a conversation.

A wake of the build machine starts a fresh Claude session (infra/build-vm/resume.sh): reading an old conversation
back costs its whole context again at uncached price. So whatever the old session knew that matters is written down,
and the fresh session reads it at its start:

  ~/.argonia/state/handover.md        lanes (worktree, branch, brief's first line, last commit, uncommitted files, whether
                                      the agent handed back), jobs, the stop's reason, the lead's notes
  ~/.argonia/state/handover-briefs/   each open lane's whole brief, so a fresh lead can start a new agent on the lane's
                                      worktree with it (a fresh session cannot SendMessage an old session's agents)
  ~/.argonia/state/handover-notes     the lead's own lines: what is promised to the owner, what is next (`note`)

Written at a clean stop (tooling/agent_stop.sh), every 10 minutes while Claude runs (infra/build-vm/watchdog.sh) and
at every boot before Claude starts, so an unclean stop loses nothing that the files and the tree hold.

  handover.py write                     write the handover from the newest lead session and the tree
  handover.py note "<line>"             add a line to the lead's notes (kept until `note --clear`)
  handover.py decide --mode M           print `fresh` or `continue` and why: the wake rule below
  handover.py show                      print the handover

The wake rule (decide): a session is continued only when its prompt cache is still warm, that is the lead's
transcript was last written at most WAKE_RESUME_WARM_MIN minutes ago (default 50: Claude Code writes this project's
cache with a one-hour lifetime); every other wake starts fresh. Mode `idle` (nothing to do) never starts work.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import subprocess
import sys
import time

HOME = pathlib.Path(os.environ.get("HOME", "~")).expanduser()
STATE = HOME / ".argonia" / "state"
REPO = pathlib.Path(__file__).resolve().parents[1]
WARM_MIN_DEFAULT = 50


def projects_dir(repo=None):
    repo = str(repo or os.environ.get("ARGONIA_REPO") or HOME / "skyrim-argonia")
    return HOME / ".claude" / "projects" / repo.replace("/", "-")


def newest_lead(pdir):
    """The newest top-level transcript (a lead session), or None."""
    files = sorted(pdir.glob("*.jsonl"), key=lambda p: p.stat().st_mtime) if pdir.is_dir() else []
    return files[-1] if files else None


def warm_minutes():
    v = os.environ.get("WAKE_RESUME_WARM_MIN")
    if v is None:
        f = STATE / "wake-resume-warm-min"
        v = f.read_text().strip() if f.is_file() else ""
    try:
        return float(v)
    except ValueError:
        return float(WARM_MIN_DEFAULT)


def decide(mode, age_min, warm_min):
    """(`fresh` | `continue` | `idle`, reason). age_min: minutes since the lead's transcript was last written, or None."""
    if mode == "idle":
        return "idle", "nothing to do: Claude waits at its prompt"
    if age_min is None:
        return "fresh", "no earlier session"
    if age_min <= warm_min:
        return "continue", f"last session written {age_min:.0f} min ago, cache still warm (<= {warm_min:.0f} min)"
    return "fresh", f"last session written {age_min:.0f} min ago, cache cold (> {warm_min:.0f} min)"


def sh(*cmd, cwd=None):
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=60).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def first_line(text):
    for line in text.splitlines():
        if line.strip():
            return line.strip()[:300]
    return ""


def lanes(session):
    """Each agent of the session whose worktree still exists (not yet landed and tidied)."""
    out = []
    sub = session.with_suffix("") / "subagents"
    for meta in sorted(sub.glob("*.meta.json")) if sub.is_dir() else []:
        try:
            m = json.loads(meta.read_text())
        except (OSError, ValueError):
            continue
        wt = m.get("worktreePath")
        if not wt or not pathlib.Path(wt).is_dir():
            continue
        tr = meta.with_name(meta.name.replace(".meta.json", ".jsonl"))
        brief, handed = "", False
        if tr.is_file():
            with tr.open() as fh:
                for i, line in enumerate(fh):
                    if i == 0:
                        try:
                            c = json.loads(line)["message"]["content"]
                            brief = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c)
                        except (ValueError, KeyError, TypeError):
                            pass
                    if '"SubagentHandback"' in line and '"tool_use"' in line:
                        try:
                            d = json.loads(line)
                        except ValueError:
                            continue
                        c = d.get("message", {}).get("content") if d.get("type") == "assistant" else None
                        handed = handed or any(isinstance(x, dict) and x.get("type") == "tool_use"
                                               and x.get("name") == "SubagentHandback" for x in c or [])
        aid = tr.stem
        if brief:
            (STATE / "handover-briefs").mkdir(parents=True, exist_ok=True)
            (STATE / "handover-briefs" / f"{aid}.md").write_text(brief)
        out.append({
            "agent": aid, "type": m.get("agentType", ""), "what": m.get("description", ""),
            "worktree": wt, "branch": m.get("worktreeBranch", ""), "brief": first_line(brief),
            "brief_file": str(STATE / "handover-briefs" / f"{aid}.md") if brief else "",
            "last_commit": sh("git", "log", "-1", "--format=%h %cI %s", cwd=wt),
            "uncommitted": len([x for x in sh("git", "--no-optional-locks", "status", "--porcelain", cwd=wt).splitlines() if x]),
            "handed_back": handed,
            "last_active": dt.datetime.fromtimestamp(tr.stat().st_mtime, dt.timezone.utc).strftime("%FT%TZ")
            if tr.is_file() else "",
        })
    return out


def render(session, lane_rows, jobs, stop, notes):
    now = dt.datetime.now(dt.timezone.utc).strftime("%FT%TZ")
    o = [f"# Handover ({now})", "",
         f"Last lead session: {session.stem if session else 'none'}. Stop: {stop or 'none recorded (unclean stop or still running)'}.", "",
         "## Lanes still open", ""]
    if not lane_rows:
        o.append("None.")
    for r in lane_rows:
        state = "handed back: land it (tooling/land.sh)" if r["handed_back"] else \
            "not handed back: start a new agent of the same type on this worktree with its brief, told to continue from the branch"
        o += [f"- {r['what']} ({r['type']}, agent {r['agent']}): {state}",
              f"  worktree {r['worktree']}, branch {r['branch']}, last active {r['last_active']}",
              f"  last commit {r['last_commit'] or 'none'}; {r['uncommitted']} uncommitted file(s)",
              f"  brief: {r['brief']}", f"  whole brief: {r['brief_file']}"]
    o += ["", "## Jobs", "", "```", jobs or "(none)", "```", "", "## The lead's notes", "", notes or "None."]
    return "\n".join(o) + "\n"


def write(repo):
    STATE.mkdir(parents=True, exist_ok=True)
    session = newest_lead(projects_dir(repo))
    rows = lanes(session) if session else []
    jobs = sh(str(REPO / "tooling" / "job_guard.sh"), "status")
    stop = ""
    if (STATE / "clean-stop").is_file():
        try:
            c = json.loads((STATE / "clean-stop").read_text())
            stop = f"clean, {c.get('at')}: {c.get('reason')}"
        except ValueError:
            pass
    notes = (STATE / "handover-notes").read_text().strip() if (STATE / "handover-notes").is_file() else ""
    tmp = STATE / "handover.md.tmp"
    tmp.write_text(render(session, rows, jobs[-3000:], stop, notes))
    tmp.replace(STATE / "handover.md")
    return STATE / "handover.md"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("write").add_argument("--if-older", type=float, default=0, help="minutes; skip if fresher")
    n = sp.add_parser("note")
    n.add_argument("line", nargs="?")
    n.add_argument("--clear", action="store_true")
    d = sp.add_parser("decide")
    d.add_argument("--mode", required=True, choices=["resume", "wake", "idle"])
    d.add_argument("--age-min", type=float, help="instead of the newest transcript's age (tests)")
    sp.add_parser("show")
    a = ap.parse_args(argv)
    if a.cmd == "write":
        f = STATE / "handover.md"
        if a.if_older and f.is_file() and time.time() - f.stat().st_mtime < a.if_older * 60:
            return 0
        print(write(None))
    elif a.cmd == "note":
        STATE.mkdir(parents=True, exist_ok=True)
        if a.clear:
            (STATE / "handover-notes").unlink(missing_ok=True)
        if a.line:
            with (STATE / "handover-notes").open("a") as fh:
                fh.write(f"- {dt.datetime.now(dt.timezone.utc):%FT%TZ} {a.line}\n")
    elif a.cmd == "decide":
        age = a.age_min
        if age is None:
            s = newest_lead(projects_dir(None))
            age = (time.time() - s.stat().st_mtime) / 60 if s else None
        kind, why = decide(a.mode, age, warm_minutes())
        print(f"{kind}\t{why}")
    elif a.cmd == "show":
        f = STATE / "handover.md"
        print(f.read_text() if f.is_file() else "no handover written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
