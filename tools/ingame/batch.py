"""Many stills in one game session: the stands of one or every place's fault rows taken in batches.

    python -m tools.ingame.batch retakes <place> ... [--chunk 40] [--dry]
    python -m tools.ingame.batch retakes --all-places [--chunk 40] [--dry]

hand.sh pays four remote round trips for every still (the stream check, the job, the fetch and the hashing of the
plugin and the 470 MB world file) and starts a desktop job for each. A batch pays them once for each chunk of stands:
the stream check, one job (infra/gpu-box/hand_batch.ps1, which runs hand.ps1 for each stand in turn, so the settle test
and the still are hand.ps1's own), the build's hashes read before the first stand and after the last, and one fetch.
Each still is filed as hand.sh files it (<NNN>-<label>.jpg and its json, the place in its label), stamped with the
build hashes; a chunk whose hashes changed between its first and last stand stamps nothing and is said loudly.
Interrupt-proof: every stand done is recorded (~/.argonia/state/batch/done.jsonl, by its label and the row's state);
a rerun sends only the stands not yet done.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from tools.ingame import faults as F
from tools.ingame import state as S

REPO = Path(__file__).resolve().parents[2]
RUN = Path(os.environ.get("HAND_RUN", REPO / "infra/gpu-box/run.sh"))
STILLS = Path(os.environ.get("ARGONIA_STILLS", Path.home() / ".argonia/state/ingame-check"))
DONE = Path(os.environ.get("ARGONIA_BATCH_DONE", Path.home() / ".argonia/state/batch/done.jsonl"))
REMOTE = r"C:\argonia\logs\batch"
STAND_S = 90   # the job's wait allows this long a stand (a cell load and the settle test)


def run(*args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([str(RUN), *args], capture_output=True, text=True, env={**os.environ, **(env or {})})


def key(st: dict) -> str:
    return f"{st['label']}@{st.get('state', '')}"


def done_keys(done: Path = DONE) -> set[str]:
    try:
        return {json.loads(ln)["key"] for ln in done.read_text().splitlines() if ln.strip()}
    except OSError:
        return set()


def mark_done(st: dict, still: str | None, done: Path = DONE) -> None:
    done.parent.mkdir(parents=True, exist_ok=True)
    with done.open("a") as f:
        f.write(json.dumps({"key": key(st), "still": still}) + "\n")


def plan(places: list[str], done: Path = DONE) -> list[dict]:
    """The stands still to take, place after place (each place's outside in walking order, then room by room); a
    room's coc is kept only when a stand of that room is still to take."""
    have = done_keys(done)
    out = []
    for p in places:
        coc = None
        for st in F.retake_stands(p):
            if st.get("move"):
                coc = st
            elif key(st) not in have:
                if st.get("room") and coc is not None:
                    out.append(coc)
                    coc = None
                out.append(st)
    return out


def chunks(stands: list[dict], n: int) -> list[list[dict]]:
    """Chunks of at most n stills; a chunk that starts inside a room starts with that room's coc again."""
    out, cur, coc = [], [], None
    for st in stands:
        if st.get("move"):
            coc = st
        elif not st.get("room"):
            coc = None
        if sum(not s.get("move") for s in cur) >= n and not st.get("move"):
            out.append(cur)
            cur = [coc] if coc is not None and st.get("room") else []
        cur.append(st)
    if cur:
        out.append(cur)
    return out


def stamp(text: str) -> dict:
    h = {}
    for ln in text.lower().splitlines():
        m = re.match(r"(argonianwplaces\.esp|argonianewworld\.esm) ([0-9a-f]{64})$", ln.strip())
        if m:
            h["plugin" if m.group(1).endswith("esp") else "world"] = m.group(2)
    return h


def next_number(stills: Path = STILLS) -> int:
    nums = [int(m.group(1)) for p in stills.glob("*.*") if (m := re.match(r"(\d+)-", p.name))]
    return max(nums, default=0) + 1


def file_chunk(got: Path, chunk: list[dict], stills: Path = STILLS, done: Path = DONE) -> list[str]:
    """File each fetched still as hand.sh does, stamped with the chunk's build; returns the stills filed."""
    a, b = (stamp((got / f).read_text()) if (got / f).exists() else {} for f in ("stamp-start.txt", "stamp-end.txt"))
    if not a or a != b:
        raise SystemExit(f"batch: the build changed during the chunk (or was not read): {a} then {b}; nothing stamped, "
                         f"the stills are left in {got}; run the batch again")
    stills.mkdir(parents=True, exist_ok=True)
    filed = []
    for st in chunk:
        jpg, side = got / f"{st['label']}.jpg", got / f"{st['label']}.json"
        if not jpg.exists():
            continue
        n = next_number(stills)
        name = f"{n:03d}-{st['label']}"
        shutil.move(str(jpg), stills / f"{name}.jpg")
        ans = stills / f"{name}.answer"
        if side.exists():
            shutil.move(str(side), ans)
        else:
            ans.write_text("{}")
        S.main([str(stills / f"{name}.jpg"), str(ans), "--plugin", a.get("plugin", ""), "--world", a.get("world", "")])
        ans.unlink(missing_ok=True)
        sj = stills / f"{name}.json"
        if "still changing" in (sj.read_text() if sj.exists() else ""):
            for ext in (".jpg", ".json"):
                (stills / f"{name}{ext}").rename(stills / f"{name}-unsettled{ext}")
            name += "-unsettled"
            print(f"UNSETTLED STILL: {name} (the scene was still changing; look at it, and take it again if see-through)")
        if not st.get("move"):
            mark_done(st, name, done)
        filed.append(name)
    return filed


def take(chunk: list[dict], runner=run) -> Path:
    """One chunk on the machine: the stream check, the stands sent, one job, one fetch. Returns the fetched folder."""
    c = runner("ps", ". C:\\argonia\\infra\\stream-activity.ps1; (Get-StreamActivity -ClientsOnly).clients -join ','",
               env={"ARGONIA_PEEK": "1"})
    if c.stdout.strip():
        raise SystemExit(f"batch: the owner is streaming ({c.stdout.strip()}): refused")
    tmp = Path(tempfile.mkdtemp(prefix="batch-"))
    (tmp / "stands.jsonl").write_text("".join(json.dumps({"label": s["label"], "args": s["args"]}) + "\n" for s in chunk))
    # a fresh folder for the chunk: what an earlier, cut chunk took and filed is recorded as done and not sent again
    runner("ps", f"Remove-Item -Recurse -Force {REMOTE} -EA SilentlyContinue; New-Item -ItemType Directory -Force {REMOTE} | Out-Null")
    runner("put", str(REPO / "infra/gpu-box/hand_batch.ps1"), str(REPO / "infra/gpu-box/hand.ps1"), "C:/argonia/infra/")
    runner("put", str(tmp / "stands.jsonl"), "C:/argonia/logs/batch/")
    runner("desktop", f"& C:\\argonia\\infra\\hand_batch.ps1 -Dir {REMOTE}",
           env={"DESKTOP_JOB": "batch", "DESKTOP_WAIT": str(STAND_S * len(chunk) + 120)})
    got = tmp / "got"
    got.mkdir()
    runner("get", "C:/argonia/logs/batch/*", str(got))
    return got


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.ingame.batch")
    sub = ap.add_subparsers(dest="verb", required=True)
    r = sub.add_parser("retakes")
    r.add_argument("places", nargs="*")
    r.add_argument("--all-places", action="store_true", help="every place with a fault ledger, in one session")
    r.add_argument("--chunk", type=int, default=40)
    r.add_argument("--dry", action="store_true", help="print the stands and chunks; touch no machine")
    o = ap.parse_args(argv)
    names = sorted(p.parent.name for p in F.PLACES.glob(f"*/{F.NAME}")) if o.all_places else o.places
    if not names:
        ap.error("name places or --all-places")
    todo = plan(names)
    cs = chunks(todo, o.chunk)
    print(f"batch: {len(todo)} stands ({sum(not s.get('move') for s in todo)} stills) in {len(cs)} chunks, "
          f"{', '.join(f'{p} {sum(s['place'] == p and not s.get('move') for s in todo)}' for p in names)}")
    if o.dry:
        for i, c in enumerate(cs, 1):
            print(f"chunk {i}: " + " ".join(s["label"] for s in c))
        return 0
    for i, c in enumerate(cs, 1):
        got = take(c)
        filed = file_chunk(got, c)
        print(f"chunk {i}/{len(cs)}: {len(filed)} stills filed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
