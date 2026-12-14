"""A step's declared output version (tools/output_versions.json): what keys a step for its code, never its source's hash.

    python3 -m tools.output_versions <step> [<check>]   prints the version string, e.g. scenes-v1
    python3 -m tools.output_versions --since-deploy     red for each tool change since the last deploy with its step's
                                                        version unchanged and no `Output: none - <why>` (make check-all)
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
    `Output: none - <why>`: the lane check's warning (a forgotten bump leaves the shared test judging old output; the
    deploy check remakes everything whatever the versions)."""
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


def since_last_deploy(deploys: Path = Path.home() / ".argonia/state/places-deploys.jsonl") -> int:
    """The deploy check's step: every tool code change since the last deploy's commit with its step's version
    unchanged and no `Output: none - <why>` line is red (the shared test would have judged that step's old output)."""
    import subprocess
    try:
        last = json.loads(deploys.read_text().splitlines()[-1])["commit"]
    except (OSError, IndexError, KeyError, ValueError):
        print("output versions: no deploy recorded: nothing to compare")
        return 0
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True).stdout   # noqa: E731
    bad = []
    # changes made before the versions existed were keyed by their source: none is owed
    intro = git("log", "--diff-filter=A", "--format=%H", "-1", "--", str(FILE.relative_to(FILE.parents[1]))).strip()
    for sha in git("rev-list", "--no-merges", "HEAD", f"^{last}", *([f"^{intro}"] if intro else [])).split():
        paths = git("show", "--name-only", "--format=", sha).split()
        for w in unbumped(paths, git("log", "-1", "--format=%B", sha)):
            bad.append(f"{sha[:9]} {w}")
    for b in bad:
        print(f"FAIL output version not bumped: {b}")
    print(f"output versions: {len(bad)} unbumped tool changes since {last[:9]}")
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--since-deploy"]:
        sys.exit(since_last_deploy())
    print(version(*sys.argv[1:3]))
