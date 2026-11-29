"""python -m tools.places lessons-now <place_id>: lessons from the owner's studio edits so far, without a finalise
(docs/design/place-studio.md, Lessons as you go).

The studio's Send lessons now starts this (and so does every note batch he sends): it takes the fault edits of his
autosaved session that no lessons run has taken yet, and runs the finalise chain's own learn step on them alone
(tools/places/finalise.py step_learn: the place-lessons agent, the same prompt, budget and commit). Each edit a run
learns from is written to the place's lessons ledger, `newworld/places/<place_id>/edits/lessons-taken.jsonl`, one
line per edit {key, run, at}, keyed by what the edit does (its op, ids, before and after; never its number, time,
call or note). A later lessons run, or the finalise of a save holding the same edits, leaves out every edit the
ledger holds, so no edit is learnt twice. A run that fails takes nothing: its edits stay for the next.

    python -m tools.places lessons-now helstrom          learn from his session's new fault edits
    python -m tools.places lessons-now helstrom --dry    say which edits a run would take; run nothing
"""
from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

CODE_REPO = Path(__file__).resolve().parents[2]
LEDGER = Path("edits") / "lessons-taken.jsonl"
VOLATILE = ("n", "at", "call", "note", "client_id", "written_at")


def op_key(op: dict) -> str:
    """What an edit does, as a key: the op without its number, time, call or note."""
    body = {k: v for k, v in op.items() if k not in VOLATILE}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:24]


def ledger(place_dir: Path) -> Path:
    return Path(place_dir) / LEDGER


def taken(place_dir: Path) -> set[str]:
    p = ledger(place_dir)
    if not p.exists():
        return set()
    return {json.loads(x)["key"] for x in p.read_text().splitlines() if x.strip()}


def untaken(ops: list[dict], place_dir: Path) -> list[dict]:
    """The fault edits no lessons run has taken yet."""
    have = taken(place_dir)
    return [op for op in ops if op.get("call", "fault") == "fault" and op_key(op) not in have]


def mark(place_dir: Path, ops: list[dict], run_id: str) -> Path:
    """Write each of these edits to the ledger once (an edit already there is not written again)."""
    p, have = ledger(place_dir), taken(place_dir)
    at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = []
    for op in ops:
        k = op_key(op)
        if k not in have:
            have.add(k)
            rows.append(json.dumps({"key": k, "run": run_id, "at": at}))
    if rows:
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a") as fh:
            fh.write("\n".join(rows) + "\n")
    return p


def session(repo: Path, place_id: str) -> dict | None:
    p = Path(repo) / "out/places/autosave" / f"{place_id}.json"
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return None


def run(place_id: str, repo: Path = CODE_REPO, budget: float | None = None, turns: int | None = None,
        dry: bool = False) -> dict:
    from tools.places import finalise
    repo = Path(repo).resolve()
    sess = session(repo, place_id)
    if not sess:
        return {"status": "nothing to learn", "why": "no autosaved session for this place"}
    place_dir = repo / "newworld/places" / place_id
    todo = untaken(sess.get("ops") or [], place_dir)
    if dry or not todo:
        return {"status": "nothing to learn" if not todo else "would learn", "edits": len(todo)}
    lock = open(repo / "out/places/runs" / f".lessons.{place_id}.lock", "w") if (repo / "out/places/runs").is_dir() \
        else None
    if lock:
        fcntl.flock(lock, fcntl.LOCK_EX)   # one lessons run of a place at a time; the next takes what is left
        todo = untaken((session(repo, place_id) or sess).get("ops") or [], place_dir)
        if not todo:
            return {"status": "nothing to learn", "edits": 0}
    run_id = f"{place_id}.lessons.{time.strftime('%Y%m%dT%H%M%S', time.gmtime())}"
    r = finalise.Run(repo, place_id, "autosave", run_id)
    r.save_path = r.dir / "save.json"
    r.save_path.write_text(json.dumps(sess | {"ops": todo, "name": "the session so far"}, indent=1))
    res = finalise.step_learn(r, budget or finalise.BUDGET_USD, turns or finalise.MAX_TURNS)
    r.stamp("learn", res)
    return res | {"run": run_id, "edits": len(todo)}


def start(place_id: str, repo: Path = CODE_REPO) -> str:
    """Launch a run under tooling/job_guard.sh; returns the job's name."""
    from tools.places.finalise import PY
    name = f"lessons.{place_id}.{time.strftime('%Y%m%dT%H%M%S', time.gmtime())}"
    cmd = [str(repo / "tooling/job_guard.sh"), "run", name, "--", PY, "-m", "tools.places", "lessons-now", place_id]
    subprocess.Popen(cmd, cwd=repo, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return name


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places lessons-now")
    ap.add_argument("place_id")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    print(json.dumps(run(a.place_id, dry=a.dry)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
