"""A step's declared output version (tools/output_versions.json): what keys a step for its code, never its source's hash.
What is built of a place has none: it stays as it was made (tools/places/built.py).

    python3 -m tools.output_versions <step> [<check>]   prints the version string, e.g. scenes-v1
    python3 -m tools.output_versions --since-deploy     red for each tool change since the last deploy that no later
                                                        bump of its step covers and that no `Output: none - <why>`,
                                                        nor the step's `none` list, says changes nothing (make check-all)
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


def since_last_deploy(deploys: Path = Path.home() / ".argonia/state/places-deploys.jsonl") -> int:
    """The deploy check's step: each tool code change since the last deploy's commit that no version covers (owed)."""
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
    for step, c in bad:
        code = [p for p in c["paths"] if any(fnmatch(p, g) for g in table()[step]["code"])]
        print(f"FAIL output version not bumped: {c['sha'][:9]} {step}: {', '.join(code[:3])}")
    print(f"output versions: {len(bad)} unbumped tool changes since {last[:9]}")
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--since-deploy"]:
        sys.exit(since_last_deploy())
    print(version(*sys.argv[1:3]))
