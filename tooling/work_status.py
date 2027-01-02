#!/usr/bin/env python3
"""Mark a step of the work pile done (or open again) in docs/work-status.jsonl, which the time-left dashboard reads.

    python3 tooling/work_status.py start <card> --by "<the agent and what it is doing>"
                                                    (its branch, or ARGONIA_LANE, is kept as the card's lane: the
                                                    change that fixes it names it `Cures: <card>` in its commit
                                                    message and the landing marks it; tooling/card_marks.py)
                                                    an agent takes a card of the board: an ask (ask:<slug>), a
                                                    quest (quest:MN04), an owner item (item:118.31 or 118.31), a fault
                                                    row (fault:<place>:<Fid>) or one step; the card shows in Doing
                                                    until its fix is recorded or it is reopened (a step's start row
                                                    also times its kind, start to done)
                                                    several cards at once, in one commit: start, done, open, judge
                                                    and proven take <card>,<card>,...
    python3 tooling/work_status.py done <item> --evidence "<what shows it: a commit, a job, a walk sheet>"
    python3 tooling/work_status.py open <item> --evidence "<why it is open again>"
    python3 tooling/work_status.py judge <card> --why "<what only the walk can show>"
                                                    the card's owner says no change can come before the next walk
                                                    judges it: the board shows it fixed, "unproven", waiting for the
                                                    update, until it is reopened or a lane takes it up again
    python3 tooling/work_status.py proven <card> --by "<block or skill seen working in the game>"
                                                    the fix is a shape already proven in the game: it is done once
                                                    it is on the play machine, and no walk lists it (owner, #128,
                                                    2026-12-15); a card without it is a new shape, walked
    python3 tooling/work_status.py add ask:<slug> --title "<plain words>" [--steps landed,deployed,seen]
                                                    --evidence "<issue #N item K, or the chat date>"
                                                    an owner ask enters the pile (docs/asks.jsonl) when it is
                                                    acknowledged; steps default to all three, `landed` alone where
                                                    there is nothing to see; then `done ask:<slug>:<step>` as each happens
    python3 tooling/work_status.py deployed <commit>   after the play machine was updated with main at <commit>
                                                    (tooling/update_play_machine.sh runs it): every item landed at a
                                                    commit at or before it gets `deployed` done
    python3 tooling/work_status.py reopen <ask:slug | item> --evidence "<why>" [--redo]
                                                    a cure that failed in game: its `seen` step opens again (with
                                                    --redo `landed` and `deployed` too); never a new item
    python3 tooling/work_status.py merge ask:<slug> --into ask:<earlier> --evidence "<why>"
                                                    an ask that is the same work as an earlier one: counted once
    python3 tooling/work_status.py drop <item> --evidence "<why>"
                                                    an item that is no longer work: taken out of every total
                                                    (docs/work-dropped.jsonl), its marks kept as history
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
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import projection as P  # noqa: E402


def card_ids(repo: Path) -> set[str]:
    """Every card a `start` may name besides the pile's steps: the pile's cards, the owner items, the fault rows."""
    pile = P.load_pile(repo)
    ids = {i.get("card") for i in pile["items"]} - {None}
    ids |= {f"item:{P.ISSUE}.{i['k']}" for i in P.load_items(repo)}
    if str(P.ROOT) not in sys.path:
        sys.path.insert(0, str(P.ROOT))
    from tools.places import variant   # the one lister of the place folders
    for f in [d / "walk-faults.jsonl" for d in variant.place_folders(repo / "newworld" / "places")
              if (d / "walk-faults.jsonl").exists()]:
        ids |= {f"fault:{f.parent.name}:{json.loads(x)['id']}" for x in f.read_text().splitlines() if x.strip()}
    return ids


def card_id(item: str) -> str:
    """118.31, item:118.31 and #118.31 name the same owner item."""
    import card_marks
    item = card_marks.canon(item)
    x = item.removeprefix("item:").lstrip("#")
    return f"item:{x}" if x.replace(".", "", 1).isdigit() and "." in x else item


def mark(item: str, state: str, evidence: str, repo: Path = P.ROOT, at: str | None = None, by: str = "") -> dict:
    ids = {i["id"] for i in P.load_pile(repo)["items"]}
    if state in ("start", "judge", "proven"):
        item = card_id(item)
        if item not in ids and item not in card_ids(repo):
            raise SystemExit(f"work_status: no card or pile item {item!r} (python3 tooling/projection.py --gap)")
    elif item not in ids:
        raise SystemExit(f"work_status: no pile item {item!r} (python3 tooling/work_status.py list)")
    evidence = evidence.strip() or by.strip()
    if not evidence:
        raise SystemExit("work_status: name the evidence (for start: --by \"<the agent and what it does>\")")
    row = {"item": item, "state": state, **({"by": by.strip()} if by.strip() else {}), "evidence": evidence,
           "at": at or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    if state == "start":   # the branch that has the card: its change must name it Cures or Open (tooling/card_marks.py)
        import subprocess
        br = subprocess.run(["git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True,
                            text=True).stdout.strip()
        lane = (__import__("os").environ.get("ARGONIA_LANE") or (br if br not in ("", "HEAD", "main") else "")).strip()
        if lane:
            row["lane"] = lane
    with (repo / "docs" / "work-status.jsonl").open("a") as f:
        f.write(json.dumps(row) + "\n")
    import board_refresh                      # the dashboard's board moves with every mark
    board_refresh.poke_quietly(f"work status {item} {state}")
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


def mark_deployed(commit: str, repo: Path = P.ROOT) -> tuple[list[str], list[str]]:
    """After the play machine was updated with main at `commit`: every card whose newest fix is in `commit` has its
    `deployed` step done, again when it was done before that fix (a card reopened by a walk and cured since). A fix is
    each done mark of a step that is not a check (`landed`, a quest's `built` or `fit`); it is in `commit` when every
    commit its evidence names is an ancestor of it, and a fix whose evidence names no commit, when it was made before
    `commit`'s time. Returns (marked, fixes whose evidence names no commit and were made after it: listed, never
    guessed)."""
    import re
    import subprocess
    pile = P.load_pile(repo)
    steps: dict[str, list[dict]] = {}
    for i in pile["items"]:
        steps.setdefault(i["id"].rsplit(":", 1)[0], []).append(i)
    rows = P.status_rows(repo / "docs" / "work-status.jsonl")
    last_done: dict[str, float] = {}
    marks: dict[str, list[dict]] = {}
    for r in rows:
        marks.setdefault(r["item"], []).append(r)
        if r.get("state") == "done":
            last_done[r["item"]] = P.ts(r["at"])
        elif r.get("state") == "open":
            last_done.pop(r["item"], None)
    when = subprocess.run(["git", "-C", str(repo), "show", "-s", "--format=%ct", commit], capture_output=True,
                          text=True).stdout.strip()
    at_commit = float(when) if when else 0.0
    known: dict[str, bool] = {}

    def held(sha: str) -> bool:
        if sha not in known:
            known[sha] = subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", sha, commit],
                                        capture_output=True).returncode == 0
        return known[sha]

    def is_commit(s: str) -> bool:
        return subprocess.run(["git", "-C", str(repo), "cat-file", "-e", f"{s}^{{commit}}"], capture_output=True).returncode == 0

    marked, unknown = [], []
    for base, items in steps.items():
        dep = next((i["id"] for i in items if i["id"].endswith(":deployed")), None)
        if not dep:
            continue
        fixes = [r for i in items if not i.get("check") for r in marks.get(i["id"], []) if r.get("state") == "done"]
        if not fixes:
            continue
        newest = max(P.ts(r["at"]) for r in fixes)
        if last_done.get(dep, -1.0) >= newest:
            continue   # deployed after its newest fix already
        top = [r for r in fixes if P.ts(r["at"]) == newest]
        shas = [s for r in top for s in re.findall(r"\b[0-9a-f]{7,40}\b", r.get("evidence", "")) if is_commit(s)]
        if shas and all(held(s) for s in shas) or not shas and newest <= at_commit:
            mark(dep, "done", f"the play machine updated with main at {commit[:9]}", repo)
            marked.append(dep)
            pv = proven_by(base, rows)
            if pv and f"{base}:seen" in {i["id"] for i in items}:   # a proven shape is done once on the machine
                mark(f"{base}:seen", "done", f"proven shape ({pv}): on the play machine at {commit[:9]}", repo)
                marked.append(f"{base}:seen")
        elif not shas:
            unknown.extend(r["item"] for r in top)
    return marked, unknown


def proven_by(card: str, rows: list[dict]) -> str:
    """The block or skill a card's fix is made from when its owner marked it a proven shape (`proven <card> --by`),
    the latest mark winning; "" when it is a new shape (owner, #128, 2026-12-15: agent walks are reserved for new
    shapes)."""
    out = ""
    for r in rows:
        if r.get("item") == card and r.get("state") == "proven":
            out = r.get("by", "")
    return out


def reopen(item: str, why: str, redo: bool = False, repo: Path = P.ROOT) -> list[str]:
    """A cure that failed in game is the same work as before: its item's `seen` step opens again (and `landed` and
    `deployed` too with redo, when the cure must be made again), never a new item. `item` is ask:<slug> or a step id."""
    if re.fullmatch(r"item:\d+\.\d+", item):
        # an owner item has no steps of its own: its reopening is the walk's verdict on it, which the board reads
        # (projection.walk_verdicts) as being fixed again until a fix lands after it
        f = Path(os.environ.get("WALK_JUDGED", Path.home() / ".argonia" / "state" / "walklist-judged.jsonl"))
        f.parent.mkdir(parents=True, exist_ok=True)
        with f.open("a") as h:
            h.write(json.dumps({"at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "card": item,
                                "verdict": "reopen", "evidence": "work_status reopen", "what": why}) + "\n")
        return [item]
    ids = {i["id"] for i in P.load_pile(repo)["items"]}
    base = item.rsplit(":", 1)[0] if item.rsplit(":", 1)[-1] in P.ASK_STEPS else item
    steps = ["seen"] + (["landed", "deployed"] if redo else [])
    out = [f"{base}:{s}" for s in steps if f"{base}:{s}" in ids]
    if not out:
        raise SystemExit(f"work_status: {item!r} has no step to open again (python3 tooling/work_status.py list)")
    for i in out:
        mark(i, "open", f"reopened: {why}", repo)
    return out


def merge(slug: str, into: str, why: str, repo: Path = P.ROOT) -> dict:
    """An ask that is the same work as an earlier one is merged into it: counted once, as the earlier ask."""
    slug, into = slug.removeprefix("ask:"), into.removeprefix("ask:")
    known = {json.loads(x)["slug"] for x in (repo / P.ASKS).read_text().splitlines() if x.strip()}
    if slug not in known or into not in known or slug == into or not why.strip():
        raise SystemExit("work_status: merge ask:<slug> --into ask:<earlier slug> --evidence <why>")
    row = {"slug": slug, "into": into, "why": why.strip(),
           "at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    with (repo / P.ASKS_MERGED).open("a") as h:
        h.write(json.dumps(row) + "\n")
    return row


def commit_mark(label: str, paths: list[str], repo: Path = P.ROOT) -> bool:
    """A mark made in the main tree is committed by path at once (lane_commit.sh); in a worktree the lane commits it.
    The mark is already written: a failed commit prints its cure and never fails the mark."""
    if not (repo / ".git").is_dir():
        print(f"work_status: {', '.join(paths)} changed in a worktree: commit it with the lane's other paths")
        return False
    import subprocess
    r = subprocess.run([str(repo / "tooling/lane_commit.sh"), "-m", f"work status: {label}", "--", *paths],
                       cwd=repo, capture_output=True, text=True)
    if r.returncode:
        print(f"work_status: the mark is written but not committed ({(r.stderr or r.stdout).strip()[:200]}); "
              f"commit it: tooling/lane_commit.sh -m 'work status: {label}' -- {' '.join(paths)}")
    return r.returncode == 0


def drop(item: str, why: str, repo: Path = P.ROOT) -> dict:
    """An item that is no longer work leaves the pile: counted in no total."""
    if item not in {i["id"] for i in P.load_pile(repo)["items"]} or not why.strip():
        raise SystemExit("work_status: drop <item of the pile> --evidence <why>")
    row = {"item": item, "why": why.strip(), "at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    with (repo / P.WORK_DROPPED).open("a") as h:
        h.write(json.dumps(row) + "\n")
    return row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("verb", choices=("start", "done", "open", "judge", "proven", "list", "quests", "add", "deployed", "reopen", "merge", "drop"))
    ap.add_argument("--into", default="")
    ap.add_argument("--redo", action="store_true", help="reopen: the cure must be made again (landed, deployed too)")
    ap.add_argument("item", nargs="?")
    ap.add_argument("quests", nargs="*")
    ap.add_argument("--evidence", default="")
    ap.add_argument("--by", default="", help="start: the agent that has the card and what it is doing")
    ap.add_argument("--why", default="", help="judge: why nothing more can be done before the walk sees it")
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
    if a.verb == "reopen":
        print("open again:", ", ".join(reopen(a.item or "", a.evidence or "the cure did not work in game", a.redo)))
        commit_mark(f"{a.item} reopened", ["docs/work-status.jsonl"])
        return 0
    if a.verb == "merge":
        print(json.dumps(merge(a.item or "", a.into, a.evidence)))
        commit_mark(f"{a.item} merged into {a.into}", [P.ASKS_MERGED])
        return 0
    if a.verb == "drop":
        print(json.dumps(drop(a.item or "", a.evidence)))
        commit_mark(f"{a.item} dropped", [P.WORK_DROPPED])
        return 0
    if a.verb == "deployed":
        if not a.item:
            ap.error("deployed <commit copied onto the play machine>")
        marked, unknown = mark_deployed(a.item)
        print("deployed:", ", ".join(marked) or "nothing new")
        if unknown:
            print("landed with no commit as evidence (not marked; mark each by hand):", ", ".join(unknown))
        if marked:
            commit_mark(f"deployed with main at {a.item[:9]}", ["docs/work-status.jsonl"])
        return 0
    if not a.item:
        ap.error("name the item")
    if a.verb == "judge":   # its owner says: nothing more to change before the next walk judges it (board: unproven)
        if not a.why.strip():
            ap.error("judge needs --why: what only the walk can show, and why no change can come first")
        a.evidence = a.why
    if a.verb == "proven" and not a.by.strip():
        ap.error("proven needs --by: the block or skill already seen working in the game that the fix is made from")
    if a.verb == "add":
        print(json.dumps(add_ask(a.item, a.title, [x for x in a.steps.split(",") if x], a.evidence, at=a.at)))
        commit_mark(f"{a.item} add", ["docs/work-status.jsonl", "docs/asks.jsonl"])
        return 0
    items = [x for x in a.item.split(",") if x]
    for item in items:
        print(json.dumps(mark(item, a.verb, a.evidence, at=a.at, by=a.by)))
    commit_mark(f"{', '.join(items)} {a.verb}", ["docs/work-status.jsonl"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
