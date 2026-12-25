#!/usr/bin/env python3
"""Every reading the 20-minute tick calls for, run in one command and read whole (tooling/tick.md).

    python3 tooling/tick_readings.py           run every duty, print each owed thing, write the tick's ledger row
    python3 tooling/tick_readings.py --json    the same as JSON

The readings are the tick's symptoms, never the tick: what each lane is told comes from the conversation with it
(tick.md). Each duty prints what it owes thing by thing (its id, where, what put it there, and who owes it), or
"nothing owed" in one line. It writes one row a tick to ~/.argonia/state/tick-ledger.jsonl (the time, each duty run
or not, what was owed, what was assigned to whom), and it starts with what the ledger shows was missed: a duty that
did not run at the last tick, a thing owed and unassigned across two ticks, or a gap of more than two ticks since the
last one. It exits 1 while anything is owed and unassigned. It is read by the lead and gates nothing: no landing,
update or deploy waits on it.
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

REPO = Path(__file__).resolve().parents[1]
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
LEDGER = STATE / "tick-ledger.jsonl"
OUT = STATE / "tick-readings"
LESSONS = REPO / "docs" / "red-lessons.jsonl"
TICK_S = 20 * 60
PY = sys.executable


def run(argv: list[str], timeout: float = 300) -> tuple[int, str]:
    try:
        r = subprocess.run(argv, cwd=REPO, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout + (r.stderr if r.returncode else "")).rstrip()
    except subprocess.TimeoutExpired:
        return 124, f"did not finish in {timeout:.0f} s"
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
    return out.splitlines() + running_commands(status), long_jobs(status), []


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
    lines = out.splitlines()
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
    return lines, bad, []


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
        starts = [m for m in marks if m.get("state") == "start" and m.get("item") == c["id"]]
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
    owed = lanecheck.mains_owed()
    return owed or ["no finding of main's owed"], owed, []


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


def duty_rulings() -> tuple[list[str], list[str], list[str]]:
    """Each lane that changes a place with no ledger of the owner's rulings, or with rows not settled (rulings-ledger)."""
    sys.path.insert(0, str(REPO / "tooling"))
    import rulings_ledger
    owed = rulings_ledger.lanes()
    return owed or ["every ledger settled"], owed, []


def duty_pages() -> tuple[list[str], list[str], list[str]]:
    """The Atlas and the story explorer, where main is ahead of what is published: only the lead publishes them."""
    rc, out = run([PY, "tooling/pages.py", "owe"])
    if rc:
        raise RuntimeError(out[-200:])
    behind = out.rsplit("pages owed: ", 1)[-1].strip()
    owed = [] if behind == "none" else [f"{p}: the published page is behind main (the lead: python3 tooling/pages.py owed, "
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
    owed = [ln for ln in still.splitlines() if ln.startswith("place ")]
    return [*got.splitlines(), f"send {out / 'place-progress.json'} to the work page (the lead)",
            *([] if owed else [still])], owed, []


def readings(now: float | None = None, ledger: Path = LEDGER) -> dict:
    now = now or time.time()
    prev = last_row(ledger)
    since = prev.get("t", now - TICK_S)
    duties = {"jobs": duty_jobs, "lost": duty_lost, "skills": duty_skills, "churn": duty_churn, "gap": duty_gap,
              "ended": duty_ended, "cures": lambda: duty_cures(since), "reds": duty_reds, "lane_reds": duty_lane_reds,
              "mains_findings": duty_mains_findings, "inbox": duty_inbox, "walk": duty_walk,
              "bypass": duty_bypass, "memory": duty_memory, "shared_test": lambda: duty_shared_test(since),
              "rulings": duty_rulings, "pages": duty_pages, "places": duty_places,
              "gallery": duty_gallery}
    got = {}
    for name, fn in duties.items():
        try:
            lines, owed, assigned = fn()
            got[name] = {"run": True, "lines": lines, "owed": owed, "assigned": assigned}
        except Exception as e:  # noqa: BLE001 - a duty that cannot run is said, never skipped silently
            got[name] = {"run": False, "lines": [f"did not run: {type(e).__name__}: {e}"], "owed": [], "assigned": []}
    missed = []
    if prev and now - prev.get("t", now) > 2 * TICK_S:
        missed.append(f"no tick for {(now - prev['t']) / 60:.0f} minutes: at least one tick was skipped")
    for name, d in (prev.get("duties") or {}).items():
        if not d.get("run"):
            missed.append(f"{name}: did not run at the last tick")
        again = set(d.get("owed") or []) & set(got.get(name, {}).get("owed") or [])
        missed += [f"{name}: owed and unassigned across two ticks: {x}" for x in sorted(again)]
    missed += [f"{name}: did not run now" for name, d in got.items() if not d["run"]]
    return {"t": now, "missed": missed, "duties": got}


def text(r: dict) -> str:
    out = []
    if r["missed"]:
        out += ["MISSED OR OWED ACROSS TWO TICKS, FIRST:"] + [f"  {m}" for m in r["missed"]] + [""]
    for name, d in r["duties"].items():
        n = len(d["owed"])
        out.append(f"== {name}: " + (f"{n} owed and unassigned" if n else "nothing owed")
                   + (f", {len(d['assigned'])} assigned" if d["assigned"] else ""))
        out += [f"  OWED {x}" for x in d["owed"]]
        out += [f"  {ln}" for ln in d["lines"] if ln.strip() and ln.strip() not in d["owed"]]
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    r = readings()
    body = json.dumps(r, indent=1) if a.json else text(r)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / time.strftime("tick-%Y%m%d-%H%M.txt", time.gmtime(r["t"]))
    path.write_text(text(r) + "\n")
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a") as f:
        f.write(json.dumps({"t": r["t"], "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(r["t"])),
                            "missed": r["missed"],
                            "duties": {n: {"run": d["run"], "owed": d["owed"], "assigned": d["assigned"]}
                                       for n, d in r["duties"].items()}}) + "\n")
    print(body)
    print(f"\n(written to {path})")
    owed = r["missed"] or any(d["owed"] for d in r["duties"].values())
    return 1 if owed else 0


if __name__ == "__main__":
    sys.exit(main())
