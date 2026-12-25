#!/usr/bin/env python3
"""Every reading the 20-minute tick calls for, run in one command and read whole (tooling/tick.md).

    python3 tooling/tick_readings.py           run every duty, print what is new, write the tick's ledger row
    python3 tooling/tick_readings.py --json    the same as JSON
    python3 tooling/tick_readings.py assign|done|show|close ...     what was done about each line (tooling/tick_close.py)

The readings are the tick's symptoms, never the tick: what each lane is told comes from the conversation with it
(tick.md). Each duty gives what it owes thing by thing, each line with an id that stays while the thing is owed. Lines as
they were at the last tick fold to their ids and count; new and changed ones print whole; `show <id|duty>` prints any
whole. First and last stands what no one has: the last tick's failure to close, every line open across two ticks, an
assignment gone stale, a duty that could not run. The tick ends with `close`, which exits 0 only when every owed line is
assigned, held or done, and prints the lead's reply. One row a tick goes to ~/.argonia/state/tick-ledger.jsonl.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tick_close as C  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
LEDGER = STATE / "tick-ledger.jsonl"
OUT = STATE / "tick-readings"
LESSONS = REPO / "docs" / "red-lessons.jsonl"
TICK_S = 20 * 60
PY = str(Path.home() / ".argonia/venv/bin/python")      # the tools' own libraries: with the system's python the pages were never read
PY = PY if Path(PY).exists() else sys.executable
NEW_LINES = 14            # a duty's new detail lines printed; the rest by `show <duty>`


def run(argv: list[str], timeout: float = 300) -> tuple[int, str]:
    try:
        r = subprocess.run(argv, cwd=REPO, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout + (r.stderr if r.returncode else "")).rstrip()
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"{' '.join(argv)[-80:]} did not finish in {timeout:.0f} s") from None
    except OSError as e:
        return 127, f"could not run: {e}"


def last_row(ledger: Path = LEDGER) -> dict:
    try:
        lines = [x for x in ledger.read_text().splitlines() if x.strip()]
        return json.loads(lines[-1]) if lines else {}
    except (OSError, ValueError):
        return {}


# ---- the duties: each returns (lines to print, owed and unassigned: [str], owed and assigned: [str]) -------------

def duty_jobs() -> tuple[list[str], list[str], list[str]]:
    rc, out = run([PY, "tooling/tick_jobs.py"])
    rc, status = run(["tooling/job_guard.sh", "status"])
    now = time.time()
    return out.splitlines() + running_commands(status), memory_kills(now - 24 * 3600) + behind(now - TICK_S - 600) + long_jobs(status), []


def memory_kills(since: float, kernel: str | None = None, jobs_dir: Path | None = None) -> list[str]:
    """Each program the kernel killed for memory: owed by its own line until it is done, with the jobs running then."""
    if kernel is None:
        kernel = run(["sudo", "-n", "journalctl", "-k", "-o", "short-unix", "--since", f"@{int(since)}", "--no-pager"])[1]
    jobs_dir, out = jobs_dir or Path.home() / ".argonia" / "jobs", []
    for t, pid, name, kb in re.findall(r"^(\d+)[.\d]* .*Killed process (\d+) \(([^)]*)\).*?anon-rss:(\d+)kB", kernel, re.M):
        ran = []
        for p in jobs_dir.glob("*.pid"):
            rc = p.with_suffix(".rc")
            if p.stat().st_mtime <= int(t) and (not rc.exists() or rc.stat().st_mtime >= int(t)) and int(t) - p.stat().st_mtime < 86400:
                cwd = p.with_suffix(".cwd")
                ran.append(f"{p.stem} (in {Path(cwd.read_text().strip()).name if cwd.exists() else '?'})")
        out.append(f"killed for memory: {name} pid{pid} at {time.strftime('%H:%MZ', time.gmtime(int(t)))} holding {int(kb) / 1048576:.1f} GB: find its job "
                   f"and why the admission let it grow, cure that; jobs running then: {', '.join(sorted(ran)[:12]) or 'none under job_guard'}")
    return out


def behind(since: float, notices: Path | None = None) -> list[str]:
    """Each notice since the last tick that the studio's tree could not be levelled: owed even when it is level by now."""
    try:
        rows = [json.loads(x) for x in (notices or STATE / "notices.jsonl").read_text().splitlines()[-400:] if x.startswith("{")]
    except (OSError, ValueError):
        return []
    cut = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(since))
    got = [r for r in rows if r.get("by") == "level_main" and str(r.get("at")) >= cut and "behind" in str(r.get("what"))]
    return [f"the studio's tree fell behind main at {got[-1]['at'][11:16]}Z: {got[-1]['what'][:260]}: whose files collided and what stops it again "
            "(level now? tooling/level_main.sh --line)"] if got else []


def running_commands(status: str, jobs_dir: Path | None = None) -> list[str]:
    """What every running job runs, however short it has run: its log's first line, so the lead judges each tick
    whether the job is needed at all (a proof, a replay, a whole build or a re-render that a narrower run or a
    number already in a log would replace), not only whether it is long (owner, chat, 2026-12-19)."""
    import re
    jobs_dir = jobs_dir or Path.home() / ".argonia" / "jobs"
    lines = []
    for line in status.splitlines():
        m = re.match(r"\s*(\S+)\s+running\s+(\d+)m", line)
        if not m:
            continue
        head = ""
        try:
            with open(jobs_dir / f"{m.group(1)}.log", errors="replace") as fh:
                head = fh.readline().strip()
        except OSError:
            pass
        lines.append(f"  running {m.group(2)} min: {m.group(1)}: {head[:200] or '(no log line yet)'}")
    return (["  every running job, to be judged needed or not this tick:"] + lines) if lines else []


LONG_JOB_MIN = 20


def long_jobs(status: str | None = None) -> list[str]:
    """Every job running past LONG_JOB_MIN minutes is owed a challenge: what it runs, why nothing shorter proves
    or makes the same thing, and what one unit of it costs (owner, chat, 2026-12-19)."""
    import re
    if status is None:
        rc, status = run(["tooling/job_guard.sh", "status"])
    owed = []
    for line in status.splitlines():
        m = re.match(r"\s*(\S+)\s+running\s+(\d+)m", line)
        if m and int(m.group(2)) >= LONG_JOB_MIN:
            owed.append(f"long job: {m.group(1)} running {m.group(2)} min: challenge its lane this tick (what it "
                        f"runs, why nothing shorter does it, the cost of one unit); read its log head "
                        f"(~/.argonia/jobs/{m.group(1)}.log)")
    return owed


def duty_lost() -> tuple[list[str], list[str], list[str]]:
    rc, out = run([PY, "tooling/tick_jobs.py", "--lost"])
    lines = out.splitlines()
    since = next((ln for ln in lines if ln.startswith("lost work since the last tick")), "")
    owed = [] if since.endswith(": none") or not since else [f"lost work this tick: {since}: ask why that kind of loss "
                                                               "can happen and replace its cause (tick.md, Lost work)"]
    return lines, owed, []


def duty_skills() -> tuple[list[str], list[str], list[str]]:
    rc, out = run([PY, "tooling/skill_lessons.py", "report"])
    lines = [ln for ln in out.splitlines() if not re.match(r"\s+[0-9a-f]{8,12} ", ln)]      # the fixes already taught: counted by their heading
    unassigned = [ln.strip() for ln in lines if "LESSON LOST" in ln and "[owner:" not in ln]
    unassigned += [ln.strip() for ln in lines if ln.strip().startswith("lesson owed:") and "[owner:" not in ln]
    unassigned += [ln.strip() for ln in lines if "which no longer exists" in ln or "no Skill line:" in ln]
    routes = lines[lines.index(next(ln for ln in lines if ln.startswith("skills not routed")))+1:] \
        if any(ln.startswith("skills not routed") for ln in lines) else []
    unassigned += [f"not routed: {ln.strip()}" for ln in routes if ln.strip()]
    assigned = [ln.strip() for ln in lines if ("LESSON LOST" in ln or "lesson owed:" in ln) and "[owner:" in ln]
    return lines, unassigned, assigned


def duty_churn() -> tuple[list[str], list[str], list[str]]:
    rc, out = run([PY, "-m", "tools.ingame.faults", "churn"])
    lines = out.splitlines()
    # a round's verdict is owed only for each place's latest round with cures: older rounds are history
    rounds: dict[str, tuple[str, str]] = {}
    for ln in lines:
        m = re.match(r"\s*([a-z0-9-]+)\s+(\d{4}-\d\d-\d\d)\s.*cures\s+(\d+)", ln)
        if m and int(m.group(3)) > 0 and m.group(2) >= rounds.get(m.group(1), ("", ""))[0]:
            rounds[m.group(1)] = (m.group(2), ln.strip())
    bad = [ln for _, ln in rounds.values() if re.search(r": (churning|circling)$", ln)]
    bad += [ln.strip() for ln in lines if re.search(r"untaught|cured (two|three|\d) times", ln)]
    past = sum(bool(re.match(r"\s*[a-z0-9-]+\s+\d{4}-\d\d-\d\d\s", ln)) for ln in lines)
    return [f"{past} rounds of walks and cures read, the verdict of each place's latest judged (python3 -m tools.ingame.faults churn)"], bad, []


def duty_gap() -> tuple[list[str], list[str], list[str]]:
    rc, out = run([PY, "tooling/projection.py", "--gap"])
    lines = out.splitlines()
    m = re.search(r"Unassigned \((\d+)\)", out)
    n = int(m.group(1)) if m else 0
    m2 = re.search(r"(\d+) not started", out)
    owed = [f"gap: {n} cards with no owner, {m2.group(1) if m2 else '?'} not started: start each (tick.md, Work "
            "nobody is on)"] if n or (m2 and int(m2.group(1))) else []
    return lines, owed, []


AGENT_ID = re.compile(r"\ba[0-9a-f]{16}\b")
LEAD_HOLD_H = 6


def agent_alive(aid: str, now: float) -> bool:
    """An agent is running or warm when its transcript (any session of the project) was written within the store's
    hour (tooling/agent_idle.py); no transcript, or an older one, is ended."""
    sys.path.insert(0, str(REPO / "tooling"))
    import agent_idle as AI
    import glob
    common = os.popen(f"git -C '{REPO}' rev-parse --path-format=absolute --git-common-dir 2>/dev/null").read().strip()
    root = os.path.dirname(common) if common else str(REPO)
    pd = AI.st.project_dir(root)
    for path in glob.glob(os.path.join(pd, "*", "subagents", f"agent-{aid}.jsonl")):
        if (now - AI.read_agent(path)["last_t"]) / 60 <= AI.EXPIRY_MIN:
            return True
    return False


def ended_cards(cards: list[dict], marks: list[dict], alive, now: float) -> list[str]:
    """Cards being fixed (the board's "fixing" column) whose latest `by` names agent ids none of which is running or
    warm, or names none and was started over LEAD_HOLD_H hours ago (held by the lead). `alive(id)` says an agent is."""
    import calendar
    out = []
    for c in cards:
        if c.get("column") != "fixing":
            continue
        starts = [m for m in marks if m.get("state") == "start" and (m.get("item") == c["id"] or str(m.get("item")).startswith(c["id"] + ":"))]
        if not starts:
            continue
        m = max(starts, key=lambda r: r["at"])
        by = str(m.get("by") or m.get("evidence") or "")
        hours = (now - calendar.timegm(time.strptime(m["at"], "%Y-%m-%dT%H:%M:%SZ"))) / 3600
        ids = AGENT_ID.findall(by)
        if ids and not any(alive(i) for i in ids):
            pass
        elif not ids and hours > LEAD_HOLD_H:
            by = f"by the lead, started {hours:.0f} h ago: {by}"
        else:
            continue
        out.append(f"{c['id']}  {str(c.get('title') or '')[:70]}  [{by[:60]}]  {hours:.0f} h since started")
    return out


def duty_ended() -> tuple[list[str], list[str], list[str]]:
    sys.path.insert(0, str(REPO / "tooling"))
    import projection as P
    now = time.time()
    rows = ended_cards(P.state(now)["cards"], P.load_marks(P.ROOT), lambda i: agent_alive(i, now), now)
    if not rows:
        return ["cards whose agent has ended: 0"], [], []
    return [f"cards whose agent has ended: {len(rows)}"] + [f"  {r}" for r in rows], \
        [f"cards whose agent has ended: {r}" for r in rows], []


def cure_rows(since: float, path: Path = LESSONS) -> list[dict]:
    rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.exists() else []
    out = []
    for r in rows:
        if r.get("kind") != "cure" or r.get("accepted"):
            continue
        none = [k for k in ("guard", "skill") if str(r.get(k) or "none").strip().lower().startswith("none")]
        if "caused_by" in r and not r["caused_by"] and not str(r.get("skill") or "none").lower().startswith("none"):
            none.append("caused_by")   # a skill taught with no step of it named as the fault's cause
        if none:
            out.append({**r, "none": none})
    return out


def duty_cures(since: float) -> tuple[list[str], list[str], list[str]]:
    rc, out = run([PY, "tooling/red_lesson.py", "check"])
    failing = [f"cure row fails the ledger's rules: {ln.strip()} (owed by the lane that cured it; red_lesson.py amend)"
               for ln in out.splitlines() if ln.strip() and not ln.startswith("cure rows checked")]
    owed = failing + [f"{r['id']}: {r.get('card')} cured in {str(r.get('cure'))[:9]} with {' and '.join(k.title() + ': none' for k in r['none'])}"
            f" ({str(r.get('skill') if 'skill' in r['none'] else r.get('guard'))[:140]}): owed by the lane that cured it, "
            "until accepted (red_lesson.py accept <id> --why) or sent back" for r in cure_rows(since)]
    return owed or ["cure rows: nothing owed"], owed, []


def duty_reds() -> tuple[list[str], list[str], list[str]]:
    rc, out = run([PY, "tooling/red_lesson.py", "owed"])
    lines = [ln for ln in out.splitlines() if ln.strip()]
    return lines or ["red lessons: nothing owed"], lines if rc else [], []


def duty_lane_reds() -> tuple[list[str], list[str], list[str]]:
    """A lane whose lane check went red twice or more today (tooling/lane_reds.py), with each red's cause class."""
    sys.path.insert(0, str(REPO / "tooling"))
    import lane_reds
    owed = lane_reds.owed()
    return owed or ["no lane red twice today"], owed, []


def duty_mains_findings() -> tuple[list[str], list[str], list[str]]:
    """Findings a lane check attributed to main (tools/places/lanecheck.py), owed by the owner of that change."""
    sys.path.insert(0, str(REPO))
    from tools.places import lanecheck
    owed = by_place(lanecheck.mains_owed())
    return owed or ["no finding of main's owed"], owed, []


def by_place(rows: list[str]) -> list[str]:
    """main's findings, one line a place: how many, and each change they came with."""
    per: dict[str, list[str]] = {}
    for r in rows:
        per.setdefault(r.partition(":")[0], []).append(r)
    out = []
    for place, mine in per.items():
        n = [int(m[1]) for r in mine if (m := re.search(r": (\d+) finding", r))]
        from_ = [f"{m[1][:9]} ({k}): {m[2].strip()[:90]}" for r, k in zip(mine, n) if (m := re.search(r"the lane of (\w+).*?first: (.*)", r))]
        out.append(f"{place}: {sum(n)} findings of main's in {len(mine)} groups, by the change they came with (count): " + "; ".join(from_) if n else mine[0])
    return out


def duty_cloud() -> tuple[list[str], list[str], list[str]]:
    """Every cloud session quiet for over forty minutes: finished work is held with what it finished, the rest woken or taken over."""
    rc, out = run([str(Path.home() / ".argonia/bin/cloud_sessions.sh")], timeout=180)
    if rc or "PR " not in out:
        raise RuntimeError(out[-200:] or "no session listed")
    return [*out.splitlines(), "what each owes: ~/.argonia/state/cloud-sessions-owed.md"], C.cloud(out), []


def duty_broken() -> tuple[list[str], list[str], list[str]]:
    owed = C.broken()
    return owed or ["nothing under Likely being broken now"], owed, []


def duty_inbox() -> tuple[list[str], list[str], list[str]]:
    rc1, unread = run([PY, "tooling/owner_inbox.py", "--unread"])
    rc2, items = run([PY, "tooling/owner_inbox.py", "--items"])
    if rc1:
        why = (unread.splitlines() or ["no answer"])[-1][:200]
        return [f"inbox: could not read ({why})", *items.splitlines()], [f"the owner's inbox could not be read ({why}): "
                                                                        "read it again before this tick ends (the lead)"], []
    owed = [] if unread.startswith("nothing from the owner") else [f"the owner wrote: {unread.splitlines()[0][:160]}: "
                                                                    "split into items and acknowledge (the lead)"]
    return [*unread.splitlines(), *items.splitlines()], owed, []


def duty_walk() -> tuple[list[str], list[str], list[str]]:
    rc, out = run([PY, "-m", "tools.ingame.walklist", "machine"], timeout=120)
    rc2, films = run([PY, "-m", "tools.ingame.walkfilm", "owed"], timeout=60)
    owed = [f"{films.strip()}: re-cut the last session (the lead)"] if rc2 else []
    owed += walk_unended()
    return out.splitlines()[:6] + films.splitlines()[:2], owed, []


def walk_unended(rec: dict | None = None, now: float | None = None, machine: str | None = None) -> list[str]:
    """An open walk record past projection.WALK_IDLE_MIN with the play machine stopped: a walk that ended unended,
    which blocks every Papyrus compile (red-be2414)."""
    sys.path.insert(0, str(REPO / "tooling"))
    import projection as P
    rec = P.walk_record() if rec is None else rec
    if P.walk_state(rec, now) != "stale":
        return []
    if machine is None:
        machine = run(["bash", "-c", '. infra/gpu-box/stream_guard.sh; stream_instance_state'], timeout=60)[1].strip()
    if machine == "running":
        return []
    n = len(P.open_steps(rec))
    return [f"walk record has {n} unjudged steps and no walker: end the session (judge or skip each, then "
            "python3 -m tools.ingame.walklist end) (the lead)"]


def duty_bypass() -> tuple[list[str], list[str], list[str]]:
    """Every process over 0.5 GB outside the admission, with its lane: owed until the lane runs it through `heavy`."""
    sys.path.insert(0, str(REPO / "tooling"))
    import machine_memory
    owed = machine_memory.bypass()
    return owed or ["nothing over 0.5 GB outside the admission"], owed, []


def duty_memory() -> tuple[list[str], list[str], list[str]]:
    """Each command family by measured peak times runs, optimised or not; a kind grown since the last reading is owed
    (the lead gives the family's optimisation to a lane, worked from the top of the list)."""
    sys.path.insert(0, str(REPO / "tooling"))
    import machine_memory
    lines, grown = machine_memory.memory_reading()
    return grown + lines[:15], grown, []


def duty_shared_test(since: float) -> tuple[list[str], list[str], list[str]]:
    """Each run of the shared test since the last tick over its kind's expected time, with the part that cost most,
    and each step that ran though none of its inputs had moved (tooling/run_summary.py --over)."""
    sys.path.insert(0, str(REPO / "tooling"))
    import run_summary
    owed = run_summary.over(since, STATE / "shared-test-runs.jsonl")
    return owed or ["no run over its kind's expected time"], owed, []


def held_trees(rows: list[str], now: float, trees: Path = Path.home() / "argonia-wt") -> list[str]:
    """The rulings rows whose worktree has moved within WORKED_H hours (its last commit, a changed file): one that
    has not is an ended agent's and no lane, though its files may still be wanted."""
    out = []
    for r in rows:
        t = trees / r.partition(":")[0]
        if t.is_dir():
            changed = [t / ln[3:].strip('"') for ln in run(["git", "-C", str(t), "--no-optional-locks", "status", "--porcelain"])[1].splitlines()]
            made = run(["git", "-C", str(t), "log", "-1", "--format=%ct"])[1]
            moved = max([p.stat().st_mtime for p in changed if p.exists()] + [int(made) if made.isdigit() else 0])
            if now - moved > WORKED_H * 3600:
                continue
        out.append(r)
    return out


WORKED_H = 6


def duty_rulings() -> tuple[list[str], list[str], list[str]]:
    """Each lane that changes a place with no ledger of the owner's rulings, or with rows not settled (rulings-ledger)."""
    sys.path.insert(0, str(REPO / "tooling"))
    import rulings_ledger
    owed = held_trees(rulings_ledger.lanes(), time.time())
    return owed or ["every ledger settled"], owed, []


def duty_pages() -> tuple[list[str], list[str], list[str]]:
    """The Atlas and the story explorer, where main is ahead of what is published: only the lead publishes them."""
    rc, out = run([PY, "tooling/pages.py", "owe"])
    if rc:
        raise RuntimeError(out[-200:])
    behind = out.rsplit("pages owed: ", 1)[-1].strip()
    owed = [] if behind == "none" else [f"{p}: the published page is behind main (the lead: python3 tooling/pages.py owed --out <a new folder in the scratchpad>, "
                                        "publish, mark)" for p in behind.split(", ")]
    return owed or ["every page as main has it"], owed, []


GALLERY_PAGE = "1a67b75a-45cf-4e8a-9980-dbfc42eeee4f"
PICTURE_H = 2.0
PICTURE_AGENTS = ("place-drafter", "placing-tool")     # the agents whose work the owner asked to see unfold
GALLERY_WORDS = re.compile(r"gallery\.py[\x27\x22]? add (?!-h|--h)|gallery\.add\(|(>>|tee)[^|;]*captions\.jsonl")


def showed(rec: dict) -> bool:
    """A transcript record that puts a picture in the gallery: the one command, or a caption line written by hand."""
    c = (rec.get("message") or {}).get("content")
    return any(isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") in ("Bash", "Write", "Edit")
               and GALLERY_WORDS.search(json.dumps(b.get("input") or {})) for b in (c if isinstance(c, list) else []))


def quiet_agents(session: str | None, now: float) -> list[str]:
    """Each place or furnishing agent that is running or warm, has been for PICTURE_H, and put no picture in the gallery since."""
    sys.path.insert(0, str(REPO / "tooling"))
    import agent_idle as AI
    out = []
    for path in sorted(Path(session).glob("agent-*.jsonl")) if session else []:
        if now - path.stat().st_mtime > AI.EXPIRY_MIN * 60:
            continue
        a = AI.read_agent(str(path))
        first = next((t for t in map(AI._ts, AI._records(str(path))) if t), now)
        if a["type"] not in PICTURE_AGENTS or now - a["last_t"] > AI.EXPIRY_MIN * 60 or now - first < PICTURE_H * 3600:
            continue
        if not any(now - (AI._ts(r) or 0) < PICTURE_H * 3600 and showed(r) for r in AI._records(str(path), tail=32 << 20)):
            out.append(f"{a['id']} ({a['type']}, {a['description'][:50]})")
    return out


def duty_gallery(now: float | None = None) -> tuple[list[str], list[str], list[str]]:
    """The work-in-progress gallery (owner, chat, 2026-12-23): the pictures added since the page was last built, and each
    place, kit or furnishing lane that shows none."""
    sys.path.insert(0, str(REPO / "tooling"))
    import contextlib
    import io

    import agent_idle
    import gallery
    import place_progress as PP
    now, root = now or time.time(), str(gallery.ROOT)
    with contextlib.redirect_stderr(io.StringIO()) as why:
        items = gallery.collect(root)
    new, owed = gallery.unsent(items, root), []
    if new:
        per: dict[str, int] = {}
        for r in new:
            per[r["lane"]] = per.get(r["lane"], 0) + 1
        owed.append(f"gallery: {len(new)} pictures not on the owner's page ({', '.join(f'{k} {n}' for k, n in sorted(per.items()))}): "
                    f"python3 tooling/gallery.py build --out <a new folder in the scratchpad>, publish_files slug {GALLERY_PAGE}, "
                    "mode patch, `remove` as remove.json has it (the lead)")
    owed += [f"gallery: no picture in {PICTURE_H:.0f} h from {a}: ask it for the last thing it drew "
             "(python3 tooling/gallery.py add <place> <still> --title T --note N)"
             for a in quiet_agents(agent_idle.newest_session(), now)]
    newest: dict[str, float] = {}
    for r in items:
        newest[r["lane"]] = max(newest.get(r["lane"], 0.0), gallery.when(r["at"]))
    cities = {k["branch"]: k["log"].split("/")[1] for p in PP.places() for k in p.get("kit") or []}
    for branch, city in sorted(cities.items()):                 # the kit sessions, by their branches
        t = (PP.git(PP.KIT, "log", "-1", "--format=%ct", f"origin/{branch}") or "").strip()
        shown = max((newest.get(x, 0.0) for x in {city, *city.split("-")}), default=0.0)
        if t and now - int(t) < PICTURE_H * 3600 and now - shown > PICTURE_H * 3600:
            owed.append(f"gallery: the kit branch {branch} moved in the last {PICTURE_H:.0f} h and {city} has shown no picture "
                        "in them: ask its session for some")
    refused = [ln[:200] for ln in why.getvalue().splitlines() if ln.startswith("skipped")]
    return [f"pictures ready for the page: {len(items)}; the newest {(now - max(newest.values(), default=0.0)) / 3600:.1f} h old",
            *([f"{len(refused)} left out by the gallery's own rules, the last: {refused[-1]}"] if refused else [])], owed, []


UPDATE_ONLY = re.compile(r"items under 100: On the play machine \d+; not known: none")      # it waits for the update alone: owed by nobody


def duty_places() -> tuple[list[str], list[str], list[str]]:
    """A row a place in the history of the two charts, the page's data written again, and what is owed: every place whose
    everything else is under 100, its items short of it by name, and each built place under 90 that has not moved in its
    last three rows (owner, 2026-12-24; #131, 2026-12-25)."""
    out = Path(os.environ.get("BOARD_PUBLISH", Path.home() / ".argonia" / "projection"))
    rc, got = run([PY, "tooling/place_progress.py", "collect", "--board", "--out", str(out)])
    if rc:
        raise RuntimeError(got[-300:])
    rc, still = run([PY, "tooling/place_progress.py", "flat"])
    if rc:
        raise RuntimeError(still[-300:])
    owed = [ln for ln in still.splitlines() if ln.startswith("place ") and not UPDATE_ONLY.search(ln)]
    return [*got.splitlines(), f"send {out / 'place-progress.json'} to the work page (the lead)",
            *([] if owed else [still])], owed, []


def readings(now: float | None = None, ledger: Path = LEDGER, state: Path | None = None) -> dict:
    now, state = now or time.time(), state or ledger.parent
    prev = last_row(ledger)
    since = prev.get("t", now - TICK_S)
    duties = {"jobs": duty_jobs, "lost": duty_lost, "skills": duty_skills, "churn": duty_churn, "gap": duty_gap,
              "ended": duty_ended, "cures": lambda: duty_cures(since), "reds": duty_reds, "lane_reds": duty_lane_reds,
              "mains_findings": duty_mains_findings, "inbox": duty_inbox, "walk": duty_walk,
              "bypass": duty_bypass, "memory": duty_memory, "shared_test": lambda: duty_shared_test(since),
              "rulings": duty_rulings, "broken": duty_broken, "pages": duty_pages, "places": duty_places,
              "gallery": duty_gallery, "cloud": duty_cloud}
    got = {}
    for name, fn in duties.items():
        begun = time.time()
        try:
            lines, owed, assigned = fn()
            got[name] = {"run": True, "lines": lines, "owed": owed, "assigned": assigned}
        except Exception as e:  # noqa: BLE001 - a duty that cannot run is said, never skipped silently
            got[name] = {"run": False, "lines": [], "owed": [f"did not run: {type(e).__name__}: {e}: cure it this tick"], "assigned": []}
        got[name]["secs"] = round(time.time() - begun, 1)
    try:
        mine = C.lead_duties(now, since, state)
    except Exception as e:  # noqa: BLE001
        mine = {"lanes": [f"did not run: {type(e).__name__}: {e}: cure it this tick"]}
    for name, owed in mine.items():
        got[name] = {"run": True, "lines": [], "owed": owed, "assigned": []}
    before = C._read(C.NOW, state)
    tick = C.settle({n: d["owed"] for n, d in got.items()}, now, lambda i: agent_alive(i, now), state)
    missed = C.last_unclosed(before.get("t") if before.get("t") != tick["t"] else None, state)
    if prev and now - prev.get("t", now) > 2 * TICK_S:
        missed.append(f"no tick for {(now - prev['t']) / 60:.0f} minutes: at least one tick was skipped")
    missed += C.lead_late(now, state)
    missed += [f"{x['id']}  {x['state']}: {x['text']}" for x in sorted(tick["items"], key=lambda x: "URGENT" not in x["state"]) if x["state"].startswith("FOR THE LEAD")]
    missed += [f"{n}: did not run now" for n, d in got.items() if not d["run"]]
    opened = set(tick["open"])
    missed += [f"{x['id']}  {x['state']}, owed across two ticks: {x['text']}" for x in tick["items"]
               if x["id"] in opened and (x["id"] in tick["open_before"] or x["state"].startswith("STALE"))]
    return {"t": now, "missed": missed, "duties": got, "tick": tick, "seen": prev.get("seen") or {}}


def seen_of(r: dict) -> dict[str, list[str]]:
    """{duty: a mark of each detail line}: what the next tick folds."""
    import hashlib
    return {n: sorted({hashlib.sha1(C.value(x).encode()).hexdigest()[:8] for x in d["lines"]}) for n, d in r["duties"].items()}


def text(r: dict, whole: bool = False) -> str:
    out, tick = [], r["tick"]
    if r["missed"]:
        out += ["FIRST, WHAT NOBODY HAS:"] + [f"  {m[:420]}" for m in r["missed"]] + [""]
    said = " ".join(r["missed"])
    for name, d in r["duties"].items():
        mine = [x for x in tick["items"] if x["duty"] == name]
        opened = [x for x in mine if x["id"] in tick["open"]]
        out.append(f"== {name}: " + (f"{len(opened)} of {len(mine)} owed lines open" if mine else "nothing owed"))
        new = [x for x in mine if (whole or tick["was"].get(x["id"]) != x["value"]) and x["id"] not in said]
        out += [f"  {x['id']}  {x['state'][:120]}  {x['text']}" for x in new]
        rest = [x["id"] + ("" if x in opened else " +") for x in mine if x not in new and x["id"] not in said]
        if rest:
            out.append(f"  as at the last tick ({len(rest)}; + is assigned, held or done): {', '.join(rest)}")
        old, owed = set(r["seen"].get(name) or []), {C.value(x) for x in d["owed"]}
        import hashlib
        lines = [ln for ln in d["lines"] if ln.strip() and C.value(ln) not in owed]
        fresh = [ln for ln in lines if whole or hashlib.sha1(C.value(ln).encode()).hexdigest()[:8] not in old]
        show = fresh if whole else fresh[:NEW_LINES]
        out += [f"  {ln[:300]}" for ln in show]
        if len(lines) > len(show):
            out.append(f"  ({len(lines) - len(fresh)} lines as at the last tick, {len(fresh) - len(show)} new not shown: show {name})")
    if r["missed"]:
        ids, said = [m.split("  ")[0] for m in r["missed"] if re.match(r"\w+-[0-9a-f]{4}  ", m)], [m for m in r["missed"] if not re.match(r"\w+-[0-9a-f]{4}  ", m)]
        out += ["", "AGAIN, WHAT NOBODY HAS:"] + [f"  {m[:200]}" for m in said] + ([f"  {', '.join(ids)}"] if ids else [])
    return "\n".join(out)


def shown(names: list[str], state: Path) -> str:
    tick, detail, out = C._read(C.NOW, state), C._read("tick-lines.json", state), []
    for n in names:
        mine = [x for x in tick.get("items", []) if n in (x["id"], x["duty"])]
        out += [f"{x['id']}  {x.get('state', '')}\n  {x['text']}" for x in mine] + detail.get(n, [])
        if not mine and n not in detail:
            out.append(f"{n}: neither an owed line nor a duty of this tick")
    return "\n".join(out)


def act(argv: list[str], state: Path) -> int:
    ap = argparse.ArgumentParser(description=C.__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("verb", choices=["assign", "done", "show", "hand", "mine", "close"])
    ap.add_argument("ids", nargs="*")
    for w in ("--to", "--how", "--held", "--evidence"):
        ap.add_argument(w, default="")
    ap.add_argument("--cannot", action="append", default=[])
    ap.add_argument("--why", action="append", default=[])
    ap.add_argument("--urgent", action="store_true", help="hand: the lead is woken now, not at his hour")
    ap.add_argument("--lead", action="store_true", help="close: the lead's own tick")
    ap.add_argument("--check", action="store_true", help="only what is open: writes nothing")
    ap.add_argument("--hook", action="store_true", help="as the session's Stop hook: its payload on the input, one reminder a tick")
    a, now = ap.parse_args(argv), time.time()
    ids = [i for i in a.ids if "-" in i or a.verb == "show"]           # a duty written before its line's id is let through
    if a.verb == "show":
        print(shown(ids, state))
        return 0
    if a.verb == "mine":
        print(C.mine(state, now))
        return 0
    if a.verb == "hand":
        if not ids or len(a.why) != 1:
            ap.error('hand <line id>... --why "<the judgement it needs>" [--urgent]')
        print("handed to the lead: " + ", ".join(C.record(ids, state, now, ask=a.why[0], urgent=a.urgent)))
        return 0
    if a.verb in ("assign", "done"):
        if not ids or a.verb == "done" and not a.evidence or a.verb == "assign" and not (a.held or a.to and a.how):
            ap.error('assign <line id>... --to <who> --how "<what>" | --held "<dependency>"; done <line id>... --evidence "<what>"')
        got = C.record(ids, state, now, a.to, a.how, a.held, a.evidence, C.told_lately(now) if a.to.startswith("a") else None)
        print("recorded: " + ", ".join(got))
        return 0
    since = C._read(C.NOW, state).get("t", now) - TICK_S
    alive = lambda i: agent_alive(i, now)      # noqa: E731
    if a.hook:
        why = C.stop_hook(json.loads(sys.stdin.read() or "{}"), alive, state, C.lead_duties(now, since, state))
        print(json.dumps({"decision": "block", "reason": why}) if why else "{}")
        return 0
    if len(a.cannot) != len(a.why):
        ap.error("each --cannot <line id> has its --why")
    rc, body = C.close(alive, list(zip(a.cannot, a.why)), state, now, C.lead_duties(now, since, state), C.costs, a.check, a.lead)
    print(body)
    return rc


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] in ("assign", "done", "show", "hand", "mine", "close"):
        return act(argv, STATE)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--file", action="store_true", help="print only the path of the whole reading, for the clerk to read in parts")
    a = ap.parse_args(argv)
    r = readings()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / time.strftime("tick-%Y%m%d-%H%M.txt", time.gmtime(r["t"]))
    path.write_text(text(r, whole=True) + "\n")
    C._write("tick-lines.json", {n: d["lines"] for n, d in r["duties"].items()}, STATE)
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a") as f:
        f.write(json.dumps({"t": r["t"], "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(r["t"])),
                            "missed": r["missed"], "seen": seen_of(r),
                            "duties": {n: {"run": d["run"], "secs": d.get("secs"), "owed": [x["id"] for x in r["tick"]["items"] if x["duty"] == n and x["id"] in r["tick"]["open"]],
                                           "assigned": [x["id"] for x in r["tick"]["items"] if x["duty"] == n and x["id"] not in r["tick"]["open"]]}
                                       for n, d in r["duties"].items()}}) + "\n")
    if not a.file:
        print(json.dumps(r, indent=1) if a.json else text(r))
    print(f"\n(whole: {path})")
    print(f"{len(r['tick']['open'])} lines open. Assign, hold, do or hand each, then: python3 tooling/tick_readings.py close")
    return 1 if r["tick"]["open"] else 0


if __name__ == "__main__":
    sys.exit(main())
