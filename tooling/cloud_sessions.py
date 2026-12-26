#!/usr/bin/env python3
"""One row per open pull request of the kit repository (a cloud session each), read from GitHub itself, never from a checkout's
last fetch: its branch's head, each export branch of its and that one's head, its own last comment and the newest comment's
first words. A session none of these moved for over 40 minutes is QUIET, for the lead to read and wake or take over; one whose own
"Finished: nothing owed" is the newest comment, and that has pushed nothing since, is FINISHED and owes nobody anything.

    python3 tooling/cloud_sessions.py        (~/.argonia/bin/cloud_sessions.sh runs it)
"""
from __future__ import annotations

import calendar
import json
import re
import subprocess
import sys
import time

REPO = "jtattersall09403/codex-city-kit-builder"
QUIET_MIN = 40
OURS = re.compile(r"\[(lead|lead-kits|tsonac-intake|thorn-intake|furnishing)[^\]]*\]")       # a comment of an agent here, not the session's own
DONE = re.compile(r"finished: nothing owed", re.I)
ASK = """query($owner:String!,$name:String!){repository(owner:$owner,name:$name){
 pullRequests(states:OPEN,first:60){nodes{number headRefName headRef{target{oid ... on Commit{committedDate}}} comments(last:20){nodes{createdAt body}}}}
 refs(refPrefix:"refs/heads/export/",first:100){nodes{name target{oid ... on Commit{committedDate}}}}}}"""


def asked() -> dict:
    owner, name = REPO.split("/")
    r = subprocess.run(["gh", "api", "graphql", "-f", f"query={ASK}", "-F", f"owner={owner}", "-F", f"name={name}"], capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise SystemExit(f"cloud_sessions: GitHub did not answer: {(r.stderr or r.stdout).strip()[-300:]}")
    return json.loads(r.stdout)["data"]["repository"]


def exports_of(branch: str, names: list[str]) -> list[str]:
    """The export branches a session's branch is handed over on: `build/thorn-interior` on export/thorn-rooms, `build/thorn-exterior`
    and `build/gideon-kit` on export/<place>, `build/coldbrine-marshgate` on both places', any other on its own name and its rooms'."""
    stem = branch.partition("/")[2] or branch
    place, _, part = stem.rpartition("-")
    if part == "interior":
        want = {f"{place}-rooms"}
    elif part in ("exterior", "kit"):
        want = {place}
    else:
        want = {stem, f"{stem}-rooms"}
        if not want & set(names):
            want = {f"{p}{e}" for p in stem.split("-") for e in ("", "-rooms")}
    return sorted(want & set(names))


def rows(got: dict, now: float) -> list[str]:
    def since(at: str) -> int:
        return int(now - calendar.timegm(time.strptime(at, "%Y-%m-%dT%H:%M:%SZ"))) // 60
    exports = {r["name"]: r["target"] for r in got["refs"]["nodes"]}
    out = []
    for pr in sorted(got["pullRequests"]["nodes"], key=lambda p: p["number"]):
        said = pr["comments"]["nodes"]
        own = [c for c in said if not OURS.search(c["body"])]
        head = (pr.get("headRef") or {}).get("target")
        age = [since(own[-1]["createdAt"])] if own else []
        line = f"PR {pr['number']} {pr['headRefName'].removeprefix('build/')} head "
        line += f"{head['oid'][:8]} {since(head['committedDate'])} min ago" if head else "gone"
        age += [since(head["committedDate"])] if head else []
        for n in exports_of(pr["headRefName"], list(exports)):
            line += f"; export/{n} {exports[n]['oid'][:8]} {since(exports[n]['committedDate'])} min ago"
            age.append(since(exports[n]["committedDate"]))
        line += f"; own comment {since(own[-1]['createdAt'])} min ago" if own else "; no comment of its own"
        if said:
            line += f"; newest comment of {said[-1]['createdAt'][5:16].replace('T', ' ')}Z: \"{' '.join(said[-1]['body'].split())[:90]}\""
        quiet = min(age, default=10 ** 6)
        if own and said[-1] is own[-1] and DONE.search(own[-1]["body"]) and quiet > since(own[-1]["createdAt"]) - 10:
            out.append(line + ". FINISHED")
            continue
        out.append(line + (f". QUIET {quiet} min: read its events; if stopped, wake it with its owed list; take over if still stopped next tick"
                           if quiet > QUIET_MIN else "."))
    return out


def main() -> int:
    print("\n".join(rows(asked(), time.time())))
    print("owed list: ~/.argonia/state/cloud-sessions-owed.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
