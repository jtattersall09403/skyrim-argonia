"""A step's declared output version (tools/output_versions.json): what keys a step for its code, never its source's hash.

    python3 -m tools.output_versions <step> [<check>]   prints the version string, e.g. scenes-v1
    python3 -m tools.output_versions --since-deploy     red for each tool change since the last deploy that no later
                                                        bump of its step covers and that no `Output: none - <why>`,
                                                        nor the step's `none` list, says changes nothing (make check-all)
          --plan-again                                  first drops the kept plans made before such a change, so those
                                                        places alone are planned again at the next build
"""
import json
import re
import sys
from pathlib import Path

FILE = Path(__file__).with_name("output_versions.json")


def table() -> dict:
    return json.loads(FILE.read_text())


def version(step: str, check: str | None = None) -> str:
    row = table()[step]
    if check is not None:
        return f"{step}:{check}-v{row.get('checks', {}).get(check, row['version'])}"
    return f"{step}-v{row['version']}"




def unbumped(paths: list[str], messages: str) -> list[str]:
    """Each step whose tool code a change touches while its version is unchanged and no commit says
    `Output: none - <why>`: the lane check's warning (a forgotten bump leaves the shared test judging old output)."""
    from fnmatch import fnmatch
    if "tools/output_versions.json" in paths or re.search(r"^Output: none\b", messages, re.M):
        return []
    out = []
    for step, row in table().items():
        if not isinstance(row, dict):
            continue
        hit = [p for p in paths if any(fnmatch(p, g) for g in row.get("code", ()))]
        if hit:
            out.append(f"{step}: {', '.join(hit[:3])}")
    return out


def owed(commits: list[dict], now: dict) -> list[tuple[str, dict]]:
    """(step, commit) for each change of a step's tool code that no version covers. `commits`: oldest first, each {sha,
    paths, message, table (output_versions.json as that commit left it, only where it changed it)}. A step is remade
    whole by the code as it is when its version moves, so a bump covers every earlier change of that step; a commit
    that says `Output: none`, or whose sha the step's `none` list holds with its reason, changes no output."""
    from fnmatch import fnmatch
    table, before = now["was"], {}
    for c in commits:
        after = c.get("table") or table
        for step, row in now["table"].items():
            if not isinstance(row, dict):
                continue
            a, b = table.get(step) or {}, after.get(step) or {}
            if (a.get("version"), a.get("checks")) != (b.get("version"), b.get("checks")):
                before.pop(step, None)
                continue
            none = {k[:9] for k in row.get("none") or {}}
            if (any(fnmatch(p, g) for p in c["paths"] for g in row.get("code", ()))
                    and "tools/output_versions.json" not in c["paths"] and not re.search(r"^Output: none\b", c["message"], re.M) and c["sha"][:9] not in none):
                before.setdefault(step, []).append(c)
        table = after
    return [(step, c) for step, cs in before.items() for c in cs]


def kept_plans(root: Path, outs: list[Path]) -> dict[str, float]:
    """{place: when its kept plan was made} for each plan on the disk that still stands for the place's own files: the
    only plans a later build would take as they are. Every other place is planned again by the code as it is."""
    from tools.places import build as B, refresh, variant
    got: dict[str, float] = {}
    for out in outs:
        for pid in variant.game_places(root / "newworld/places"):
            sh = out / "places/shards" / pid
            try:
                same = json.loads((sh / "files.json").read_text()) == B.built_files(root / "newworld/places" / pid)
                at = (sh / "key.txt").stat().st_mtime
            except (OSError, ValueError):
                continue
            if same and refresh.plan_stands(root / "newworld/places", out / "places", pid):   # its world, ground and kit pieces too
                got[pid] = min(at, got.get(pid, at))
    return got


def plan_again(root: Path, outs: list[Path], pids: list[str]) -> None:
    """The kept plans of `pids` dropped, so the next build plans those places and no other by the code as it is."""
    for out in outs:
        for pid in pids:
            for f in ("key.txt", "world.json"):
                (out / "places/shards" / pid / f).unlink(missing_ok=True)


PLANS = ("places-plan", "places-write")      # steps whose kept output is each place's own plan, or is written from them at every build


def since_last_deploy(again: bool = False, deploys: Path = Path.home() / ".argonia/state/places-deploys.jsonl") -> int:
    """The deploy check's step: each tool code change since the last deploy's commit that no version covers (owed). A
    change to the code that plans places is owed only where a plan made before it still stands for its place."""
    import subprocess
    from fnmatch import fnmatch
    try:
        last = json.loads(deploys.read_text().splitlines()[-1])["commit"]
    except (OSError, IndexError, KeyError, ValueError):
        print("output versions: no deploy recorded: nothing to compare")
        return 0
    root = FILE.parents[1]
    git = lambda *a: subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True).stdout   # noqa: E731
    rel = str(FILE.relative_to(root))

    def at(sha: str) -> dict:
        try:
            return json.loads(git("show", f"{sha}:{rel}"))
        except ValueError:
            return {}
    commits = []
    for rec in git("log", "--reverse", "--topo-order", "--no-merges", "--name-only", "--format=%x1e%H%x1f%ct%x1f%B%x1f", f"{last}..HEAD").split("\x1e")[1:]:
        sha, ct, body, names = rec.split("\x1f")
        paths = names.split("\n")
        commits.append({"sha": sha, "at": int(ct), "message": body, "paths": [p for p in paths if p],
                        "table": at(sha) if rel in paths else None})
    commits.append({"sha": "uncommitted", "at": 0, "message": "", "paths": [], "table": table()})
    bad = owed(commits, {"was": at(last), "table": table()})
    if any(step in PLANS for step, _ in bad):
        from tools.places import handover, outlink
        main = (outlink.main_tree(root) or root)
        outs = [main / "out", Path.home() / ".argonia/wt/ready/out", *handover.store().glob("[0-9a-f]*")]
        kept = kept_plans(root, outs)
        if again:
            old = sorted(p for p, t in kept.items() if any(s in PLANS and t < c["at"] for s, c in bad))
            plan_again(root, outs, old)
            print(f"output versions: kept plans dropped, planned again at the next build: {', '.join(old) or 'none'}")
            kept = {p: t for p, t in kept.items() if p not in old}
        still = [(s, c, sorted(p for p, t in kept.items() if t < c["at"]) if s in PLANS else None) for s, c in bad]
    else:
        still = [(s, c, None) for s, c in bad]
    n = 0
    for step, c, places in still:
        if places == []:
            continue
        n += 1
        code = [p for p in c["paths"] if any(fnmatch(p, g) for g in table()[step]["code"])]
        print(f"FAIL output version not bumped: {c['sha'][:9]} {step}: {', '.join(code[:3])}"
              + (f" (kept plans made before it: {', '.join(places)}: --plan-again)" if places else ""))
    print(f"output versions: {n} unbumped tool changes since {last[:9]}"
          + (f"; {len(still) - n} more reach no kept plan (every place is planned again by the code as it is)" if len(still) > n else ""))
    return 1 if n else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--since-deploy"]:
        sys.exit(since_last_deploy("--plan-again" in sys.argv))
    print(version(*sys.argv[1:3]))
