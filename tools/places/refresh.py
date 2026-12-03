"""python -m tools.places refresh [place ...]: every named place (default: every place of the game) built once and
checked once, so the plugin is written once and every check reads that plugin (its esp_sha256 is the plugin's).

Building and checking one place at a time rewrites the whole plugin at each build, which leaves every earlier place's
check reading another plugin than the one the deploy sends: a second whole pass. Here the build of all the named
places writes the plugin once (the build skips each plan whose key is unchanged, and the write when nothing it writes
from changed), then one check run checks every named place whose check is not of this plugin or no longer stands for
its files, sharing one read of the plugin. A rerun after an interrupt skips what is already current. The heavy steps
take the machine-wide place lock as the build and check always do; run it under tooling/job_guard.sh.

    python -m tools.places refresh                  # every place of the game
    python -m tools.places refresh helstrom jal-veesa
    python -m tools.places refresh --dry-run        # list what is not current, run nothing

Places outside the named set whose checks read an earlier plugin are listed at the end: the deploy refuses them until
they are checked (`python -m tools.places refresh` with no names leaves none).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from tools.places import build as B


def esp_sha(out: Path) -> str | None:
    esp = out / "plugin" / B.PLUGIN
    return hashlib.sha256(esp.read_bytes()).hexdigest() if esp.exists() else None


def check_of(out: Path, pid: str) -> dict:
    c = out / "shards" / pid / "check.json"
    try:
        return json.loads(c.read_text())
    except (OSError, ValueError):
        return {}


def exact(out: Path, pid: str, sha: str | None) -> bool:
    """The place's check read this very plugin (what the deploy demands)."""
    return bool(sha) and check_of(out, pid).get("esp_sha256") == sha


def current(root: Path, out: Path, pid: str, sha: str | None) -> tuple[bool, str]:
    """(the place needs nothing, why not): its check read this plugin and still stands for its files and code."""
    if not exact(out, pid, sha):
        return False, "its check did not read the plugin on disk"
    from tools.places import handover
    _, ok, line = handover.current_check(root, out.parent, pid)
    return ok, line


def deploy_faults(out: Path) -> list[str]:
    """The deploy's rule, unchanged by staleness being owed: each place the plugin's build holds must have a check of
    exactly this plugin (infra/gpu-box/places_deploy.sh refuses otherwise)."""
    b = json.loads((out / "plugin" / "build.json").read_text())
    return [f"{pid}: its check did not read this build: python -m tools.places refresh {pid}"
            for pid in sorted(b.get("places") or {}) if check_of(out, pid).get("esp_sha256") != b.get("esp_sha256")]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places refresh")
    ap.add_argument("places", nargs="*", metavar="place_id")
    ap.add_argument("--places-dir", default=str(B.PLACES))
    ap.add_argument("--out", default=str(B.OUT))
    ap.add_argument("--dry-run", action="store_true", help="list what is not current; build and check nothing")
    a = ap.parse_args(argv)
    from tools.places import check as C, variant
    pdir, out = Path(a.places_dir), Path(a.out)
    root = pdir.parent.parent
    every = variant.game_places(pdir)
    ids = a.places or every
    if a.dry_run:
        sha = esp_sha(out)
        for pid in ids:
            ok, why = current(root, out, pid, sha)
            print(f"{pid}: {'current' if ok else 'to refresh: ' + why}")
        return 0
    rc = B.main([*ids, "--places-dir", str(pdir), "--out", str(out)])   # one write of the plugin
    if rc:
        print(f"refresh: the build failed (rc {rc}); nothing checked", file=sys.stderr)
        return rc
    sha = esp_sha(out)
    todo = [pid for pid in ids if not current(root, out, pid, sha)[0]]
    if todo:
        print(f"refresh: checking {len(todo)} of {len(ids)}: {' '.join(todo)}", flush=True)
        rc = C.main([*todo, "--keep-going", "--out", str(out), "--places-dir", str(pdir)])
    else:
        print(f"refresh: every check of {len(ids)} reads this plugin and stands", flush=True)
    behind = [pid for pid in every if pid not in ids and not exact(out, pid, sha)]
    if behind:
        print("refresh: these checks read an earlier plugin; the deploy refuses them until checked: "
              f"python -m tools.places refresh {' '.join(behind)}")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
