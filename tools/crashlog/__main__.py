"""Read a Crash Logger SSE crash log: what crashed, the ranked diagnoses with the log lines behind each, the suspect
files (DLLs, plugins, meshes) and the records the log names. The rules are Phostwood's Skyrim Crash Log Analyzer as
ported by Ciltress's skyrim-modding-tools-core (vendor/, GPL-3.0); report.ts is our entry over them.

    python3 -m tools.crashlog <crash-*.log> [--json]     one log on this machine
    python3 -m tools.crashlog --play [--json]           the play machine's newest crash log, fetched over SSH first

The play machine's Crash Logger writes `crash-<time>.log` (and older builds `.txt`) to
Documents/My Games/Skyrim Special Edition/SKSE. A log names where the game crashed, not always why: read the first
diagnosis's evidence, then the suspects; a mesh named as `loadingModel` was being loaded at the crash.
Needs node 22 or later (type stripping); exit 0 report written, 2 no log.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SKSE = r"$env:USERPROFILE\Documents\My Games\Skyrim Special Edition\SKSE"


def report(log: Path) -> dict:
    node = shutil.which("node") or str(Path.home() / ".local/bin/node")
    out = subprocess.run([node, "--experimental-transform-types", "--no-warnings", str(HERE / "report.ts"), str(log)],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def fetch_latest(dest: Path) -> Path | None:
    run = REPO / "infra/gpu-box/run.sh"
    ps = (f"Get-ChildItem '{SKSE}' -File | Where-Object {{ $_.Name -match '^crash-.+\\.(log|txt)$' }} | "
          "Sort-Object LastWriteTime | Select-Object -Last 1 -ExpandProperty FullName")
    name = subprocess.run([str(run), "ps", ps], capture_output=True, text=True).stdout.strip().splitlines()
    if not name:
        return None
    local = dest / Path(name[-1].replace("\\", "/")).name
    subprocess.run([str(run), "get", name[-1].replace("\\", "/"), str(local)], check=True)
    return local


def text(r: dict) -> str:
    c = r["crash"]
    lines = [f"{Path(r['file']).name}: game {r.get('game')}, Crash Logger {r.get('crashLogger')}, {r.get('time')}",
             f"crash: {c.get('exception')} at {c.get('at')}"]
    if c.get("loadingModel"):
        lines.append(f"loading model: {c['loadingModel']}")
    for s in c.get("gameState") or []:
        lines.append(f"  {s}")
    for i, d in enumerate(r["diagnoses"], 1):
        lines.append(f"{i}. [{d['confidence']}] {d['title']} ({d['rule']})")
        lines.append(f"   {d['explain']}")
        lines.append(f"   fix: {d['fix']}")
        lines += [f"   - {e}" for e in d["evidence"]]
    if r["suspects"]:
        lines.append("suspects: " + "; ".join(f"{s['file']} ({s['kind']})" for s in r["suspects"]))
    for rec in r.get("records") or []:
        lines.append(f"record: {json.dumps(rec, ensure_ascii=False)}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools.crashlog", description=__doc__.splitlines()[0])
    ap.add_argument("log", nargs="?", type=Path)
    ap.add_argument("--play", action="store_true", help="fetch the play machine's newest crash log first")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    with tempfile.TemporaryDirectory() as tmp:
        log = fetch_latest(Path(tmp)) if a.play else a.log
        if not log or not log.exists():
            print("no crash log", file=sys.stderr)
            return 2
        r = report(log)
    print(json.dumps(r, indent=1, ensure_ascii=False) if a.json else text(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
