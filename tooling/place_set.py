"""The places a change's own check must build and check, worked out from the change itself (never remembered by the
agent): every place whose files changed against origin/main (committed, staged, unstaged or new), plus the proving
places (every_place_stamp.PROVING: one large, one small) when the change touches what every place's build or check
reads (the builder's code, the checks' code, the shared stock, travel, people lookups and the world's records). The
shared test checks every place after the landing.

    python3 tooling/place_set.py [--base origin/main] [named places ...] [--keep "<reason>"]

Prints the places to check, one a line, and on stderr one line for each named place dropped (not owed by this change)
or added (owed and not named). --keep "<reason>" keeps every named place, the reason said."""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tooling"))
import every_place_stamp as E  # noqa: E402


def changed(base: str = "origin/main", root: Path = REPO) -> list[str]:
    def git(*a: str) -> list[str]:
        r = subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True)
        return [x for x in r.stdout.splitlines() if x.strip()]
    return sorted(set(git("diff", "--name-only", f"{base}...HEAD") + git("diff", "--name-only", "HEAD")
                      + git("ls-files", "--others", "--exclude-standard")))


def needed(paths: list[str], root: Path = REPO) -> list[str]:
    own = {p.split("/")[2] for p in paths if p.startswith("newworld/places/") and p.count("/") >= 3}
    own = {p for p in own if (root / "newworld/places" / p).is_dir()}
    if E.touches_shared(paths):
        own |= set(E.PROVING)
    return sorted(own)


def choose(named: list[str], owed: list[str], keep: str | None = None) -> tuple[list[str], list[str]]:
    """(the places to check, the lines saying what was dropped or added and why)."""
    say = []
    if keep:
        out = list(dict.fromkeys(named + owed))
        say += [f"place_set: {p} kept beyond what this change owes ({keep})" for p in named if p not in owed]
    else:
        out = list(owed)
        say += [f"place_set: {p} dropped: this change touches neither its files nor the shared build or check code "
                f"(the shared test checks it after the landing; --keep \"<reason>\" keeps it)" for p in named if p not in owed]
    say += [f"place_set: {p} added: this change owes its check" for p in owed if named and p not in named]
    return out, say


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="place_set")
    ap.add_argument("places", nargs="*")
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--keep")
    a = ap.parse_args(argv)
    out, say = choose(a.places, needed(changed(a.base)), a.keep)
    for s in say:
        print(s, file=sys.stderr)
    if out:
        print("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
