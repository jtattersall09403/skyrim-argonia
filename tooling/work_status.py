#!/usr/bin/env python3
"""Mark a step of the work pile done (or open again) in docs/work-status.jsonl, which the time-left dashboard reads.

    python3 tooling/work_status.py start <item> --evidence "<the lane or job>"   when the step begins (its real
                                                    duration, start to done, then times its kind)
    python3 tooling/work_status.py done <item> --evidence "<what shows it: a commit, a job, a walk sheet>"
    python3 tooling/work_status.py open <item> --evidence "<why it is open again>"
    python3 tooling/work_status.py add ask:<slug> --title "<plain words>" [--steps landed,deployed,seen]
                                                    --evidence "<issue #N item K, or the chat date>"
                                                    an owner ask enters the pile (docs/asks.jsonl) when it is
                                                    acknowledged; steps default to all three, `landed` alone where
                                                    there is nothing to see; then `done ask:<slug>:<step>` as each happens
    python3 tooling/work_status.py list [category]      each item of the pile with its state
    python3 tooling/work_status.py quests <built|deployed> <quest id...> --evidence "<the job>"
                                                    what the tools mark themselves: each quest's step done (plugin.sh
                                                    quests after a clean seed and read-back, places_deploy.sh at
                                                    DEPLOY OK), committed by path; a quest not in the pile is passed by

Item ids are those of tooling/work_pile.json, expanded (quest:MN01:built, station:pg05, talk:helstrom:seen).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import projection as P  # noqa: E402


def mark(item: str, state: str, evidence: str, repo: Path = P.ROOT, at: str | None = None) -> dict:
    ids = {i["id"] for i in P.load_pile(repo)["items"]}
    if item not in ids:
        raise SystemExit(f"work_status: no pile item {item!r} (python3 tooling/work_status.py list)")
    if not evidence.strip():
        raise SystemExit("work_status: name the evidence")
    row = {"item": item, "state": state, "evidence": evidence.strip(),
           "at": at or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    with (repo / "docs" / "work-status.jsonl").open("a") as f:
        f.write(json.dumps(row) + "\n")
    return row


def add_ask(slug: str, title: str, steps: list[str], evidence: str, repo: Path = P.ROOT,
            at: str | None = None) -> dict:
    slug = slug.removeprefix("ask:")
    bad = [x for x in steps if x not in P.ASK_STEPS]
    if bad or not steps or not slug or not title.strip() or not evidence.strip():
        raise SystemExit("work_status: add ask:<slug> --title T --evidence E [--steps landed,deployed,seen]")
    f = repo / P.ASKS
    if f.exists() and any(json.loads(x)["slug"] == slug for x in f.read_text().splitlines() if x.strip()):
        raise SystemExit(f"work_status: ask {slug!r} is already in the pile")
    row = {"slug": slug, "title": title.strip(), "steps": steps, "evidence": evidence.strip(),
           "at": at or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    with f.open("a") as h:
        h.write(json.dumps(row) + "\n")
    return row


def quest_item(qid: str, step: str) -> str:
    """quest.main.mn01 (or MN01) -> quest:MN01:<step>"""
    return f"quest:{qid.rsplit('.', 1)[-1].upper()}:{step}"


def mark_quests(step: str, quests: list[str], evidence: str, repo: Path = P.ROOT) -> list[str]:
    ids = {i["id"] for i in P.load_pile(repo)["items"]}
    done = P.pile_done(repo, P.load_pile(repo))
    items = [quest_item(q, step) for q in quests]
    items = [i for i in dict.fromkeys(items) if i in ids and i not in done]
    for i in items:
        mark(i, "done", evidence, repo)
    if items:     # the main tree commits through lane_commit.sh; a worktree by path
        st = "docs/work-status.jsonl"
        main = (repo / ".git").is_dir()
        cmd = ([str(repo / "tooling/lane_commit.sh"), "-m", f"work status: {', '.join(items)}", "--", st] if main
               else ["git", "-C", str(repo), "commit", "-q", "-m", f"work status: {', '.join(items)}", "--", st])
        import subprocess
        subprocess.run(cmd, check=False, cwd=repo)
    return items


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("verb", choices=("start", "done", "open", "list", "quests", "add"))
    ap.add_argument("item", nargs="?")
    ap.add_argument("quests", nargs="*")
    ap.add_argument("--evidence", default="")
    ap.add_argument("--title", default="")
    ap.add_argument("--steps", default="landed,deployed,seen")
    ap.add_argument("--at", default=None, help="the time the row is true from (ISO, UTC); default now")
    a = ap.parse_args(argv)
    if a.verb == "list":
        pile = P.load_pile(P.ROOT)
        done = P.pile_done(P.ROOT, pile)
        for i in pile["items"]:
            if not a.item or i["category"] == a.item:
                print(f"{'done' if i['id'] in done else 'open':5} {i['category']:9} {i['id']:28} {i['what']}")
        return 0
    if a.verb == "quests":
        if a.item not in ("built", "deployed") or not a.quests:
            ap.error("quests <built|deployed> <quest id...>")
        print("marked:", ", ".join(mark_quests(a.item, a.quests, a.evidence or "the tool's run")) or "nothing new")
        return 0
    if not a.item:
        ap.error("name the item")
    if a.verb == "add":
        print(json.dumps(add_ask(a.item, a.title, [x for x in a.steps.split(",") if x], a.evidence, at=a.at)))
        return 0
    print(json.dumps(mark(a.item, a.verb, a.evidence, at=a.at)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
