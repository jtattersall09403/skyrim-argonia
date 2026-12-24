#!/usr/bin/env python3
"""The blackout trial: one switch that skips nearly every check, and puts them back exactly when turned off.

Owner, chat, 2026-12-15: "why don't we try literally just skipping all of it, apart from maybe one or two very fast,
very important things. See what happens... a blackout type approach to determining which tests you actually need or
what actually matters." Kept in case it goes badly wrong.

    python3 tooling/blackout.py on [--by WHO]   the switch file ~/.argonia/state/blackout written
    python3 tooling/blackout.py off             removed: every check runs again, exactly as before
    python3 tooling/blackout.py status          on or off, since when, how many steps skipped
    python3 tooling/blackout.py audit [--since SHA]   every skipped step run off to the side (through ~/.argonia/bin/heavy,
                                                in a detached worktree of its commit), never blocking anything; one row a
                                                step in ~/.argonia/state/blackout-audit.jsonl: red or green, on what, seconds
    python3 tooling/blackout.py build           the kept build step alone (the lane check's)
    python3 tooling/blackout.py readback <set> <commit> [--list]   the kept read-back of a set built under the switch

While the switch is on, only these are kept: the no-assets and secrets guard wherever it runs, every step that makes
files from changed sources and judges nothing (the lane check's: tooling/land_gate.py makers), the game files build
(the records plugin built from its Spriggit YAML and read back, `build`), and a copy of the world file and its stamps
before a world rebuild writes it (tools/newworld/rebuild.py). Every other step is skipped and logged, one line each,
to ~/.argonia/state/blackout-skipped.jsonl (time, tool, step, commit or stage, the command, its usual seconds).
"""
from __future__ import annotations

import argparse
import json
import os
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
WORDS = ("why don't we try literally just skipping all of it, apart from maybe one or two very fast, very important "
         "things. See what happens... a blackout type approach to determining which tests you actually need or what "
         "actually matters.")
KEPT = "assets guard, makers, build"


def state() -> Path:
    return Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state"))


def switch() -> Path:
    """ARGONIA_BLACKOUT_SWITCH names another switch file: the unit tests point it at one that never exists, so they
    run the same with the trial on or off."""
    return Path(os.environ.get("ARGONIA_BLACKOUT_SWITCH") or state() / "blackout")


def skipped_log() -> Path:
    return state() / "blackout-skipped.jsonl"


def active() -> bool:
    """On while the switch file exists; never inside the audit's own runs, which run the checks as they are."""
    return switch().exists() and not os.environ.get("ARGONIA_BLACKOUT_AUDIT")


def log(tool: str, step: str, cmd, ref: str = "", seconds: float | None = None, cwd: str | None = None) -> None:
    """One skipped step, one line."""
    if not ref:
        ref = subprocess.run(["git", "-C", str(cwd or REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    row = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tool": tool, "step": step, "ref": ref,
           "cmd": cmd if isinstance(cmd, str) else [str(c) for c in cmd], "cwd": str(cwd or REPO)}
    if seconds is not None:
        row["usual_s"] = seconds
    state().mkdir(parents=True, exist_ok=True)
    with open(skipped_log(), "a") as f:
        f.write(json.dumps(row) + "\n")


def banner(n: int, kept: str = KEPT) -> str:
    return f"BLACKOUT: skipped {n} checks, kept: {kept} (python3 tooling/blackout.py off restores them)"


# ---- the kept build step ----------------------------------------------------------------------------------------

def parse_esp(data: bytes) -> str | None:
    """Read a plugin back as a file the game can load: a TES4 header, then top-level GRUPs whose sizes tile the file
    exactly. None when whole, else what is wrong."""
    if len(data) < 24 or data[:4] != b"TES4":
        return "no TES4 header"
    off = 24 + struct.unpack_from("<I", data, 4)[0]
    groups = 0
    while off < len(data):
        if off + 24 > len(data) or data[off:off + 4] != b"GRUP":
            return f"no GRUP at byte {off}"
        size = struct.unpack_from("<I", data, off + 4)[0]
        if size < 24 or off + size > len(data):
            return f"GRUP at byte {off} runs past the file ({size} bytes)"
        off += size
        groups += 1
    return None if off == len(data) else f"{len(data) - off} bytes past the last group"


def build(repo: Path = REPO, plugins=("Argonia", "ArgoniaMapMarkers")) -> tuple[bool, str]:
    """The records plugins built from their Spriggit YAML (plugin/<name>) and read back: seconds, no game data."""
    spriggit = Path.home() / ".argonia/spriggit/0.41.0/Spriggit.CLI"
    dn = str(Path.home() / ".dotnet")
    env = dict(os.environ, DOTNET_ROOT=dn, PATH=f"{dn}:{os.environ.get('PATH', '')}", DOTNET_CLI_TELEMETRY_OPTOUT="1",
               DOTNET_NOLOGO="1")
    t = time.time()
    with tempfile.TemporaryDirectory() as d:
        for name in plugins:
            src = repo / "plugin" / name
            if not src.is_dir():
                continue
            esp = Path(d) / f"{name}.esp"
            r = subprocess.run([str(spriggit), "deserialize", "-i", str(src), "-o", str(esp), "-p", "Spriggit.Yaml",
                                "-v", "0.41.0"], env=env, capture_output=True, text=True)
            if r.returncode or not esp.exists():
                tail = [ln for ln in (r.stdout + r.stderr).splitlines() if not ln.startswith("   at")][-3:]
                return False, f"plugin/{name} did not build: {' | '.join(tail)[:300]}"
            bad = parse_esp(esp.read_bytes())
            if bad:
                return False, f"plugin/{name} built but does not read back: {bad}"
    return True, f"{', '.join(plugins)} built and read back ({time.time() - t:.1f} s)"


def readback(seal: Path, commit: str, same: bool = False) -> tuple[list[str], list[str]]:
    """The kept read-back of a set built under the switch: the set is of `commit`, every file it lists is there with
    its sum (the faces an update bakes in apart), and every plugin parses. (faults, one line per file: path, bytes,
    commit). same: the build of `commit` made byte for byte the files of a set already kept under the same key
    (places_deploy.sh seal_make keeps it as it is), so its manifest names the earlier commit."""
    sys.path.insert(0, str(REPO / "tooling"))
    import seal_whole
    m = json.loads((seal / "manifest.json").read_text())
    bad = []
    if m.get("commit") != commit and not same:
        bad.append(f"the set is of {str(m.get('commit'))[:9]}, not {commit[:9]}")
    bad += [f"moved or missing: {x}" for x in seal_whole.moved(seal, "derived/argonia-faces/")]
    lines = []
    for name in sorted(m["files"]):
        f = seal / name
        if name.endswith((".esp", ".esm")) and f.is_file():
            why = parse_esp(f.read_bytes())
            if why:
                bad.append(f"{name} does not read back: {why}")
        lines.append(f"{name}  {f.stat().st_size if f.is_file() else 'MISSING'} bytes  main {str(m.get('commit'))[:9]}  set {m.get('key')}")
    for k, o in (m.get("outside") or {}).items():
        lines.append(f"{k} (outside): {o['path']}  sha256 {o['sha256'][:16]}")
    return bad, lines


# ---- the audit ----------------------------------------------------------------------------------------------------

def rows(since: str | None = None) -> list[dict]:
    if not skipped_log().exists():
        return []
    out = [json.loads(ln) for ln in skipped_log().read_text().splitlines() if ln.strip()]
    if since:
        keep = set(subprocess.run(["git", "-C", str(REPO), "rev-list", f"{since}..origin/main"], capture_output=True,
                                  text=True).stdout.split()) | {since}
        out = [r for r in out if not r.get("ref") or any(r["ref"].startswith(k[:len(r["ref"])]) or k.startswith(r["ref"])
                                                          for k in keep)]
    return out


def audit(since: str | None = None, heavy: str = str(Path.home() / ".argonia/bin/heavy")) -> int:
    """Run every skipped step's command off to the side at its commit and write whether it would have been red."""
    out = state() / "blackout-audit.jsonl"
    done = set()
    if out.exists():
        done = {(r["ref"], r["step"], json.dumps(r["cmd"])) for r in map(json.loads, out.read_text().splitlines()) if r}
    todo = []
    for r in rows(since):
        k = (r.get("ref", ""), r["step"], json.dumps(r["cmd"]))
        if k not in done and k not in {(x.get("ref", ""), x["step"], json.dumps(x["cmd"])) for x in todo}:
            todo.append(r)
    print(f"blackout audit: {len(todo)} skipped steps to run")
    for r in todo:
        ref = r.get("ref") or "HEAD"
        wt = Path(tempfile.mkdtemp(prefix="blackout-audit-", dir=Path.home() / ".argonia/wt"
                                   if (Path.home() / ".argonia/wt").is_dir() else None))
        wt.rmdir()
        add = subprocess.run(["git", "-C", str(REPO), "worktree", "add", "-q", "--detach", str(wt), ref],
                             capture_output=True, text=True)
        cmd = r["cmd"] if isinstance(r["cmd"], list) else ["bash", "-c", r["cmd"]]
        t = time.time()
        if add.returncode:
            rc, tail = -1, f"no worktree of {ref}: {add.stderr.strip()[:200]}"
        else:
            env = dict(os.environ, ARGONIA_BLACKOUT_AUDIT="1")
            pre = [heavy] if Path(heavy).exists() else []
            p = subprocess.run([*pre, *cmd], cwd=wt, capture_output=True, text=True, env=env)
            rc = p.returncode
            tail = " | ".join((p.stdout + p.stderr).strip().splitlines()[-6:])[:600]
        subprocess.run(["git", "-C", str(REPO), "worktree", "remove", "--force", str(wt)], capture_output=True)
        row = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "ref": r.get("ref", ""), "tool": r["tool"],
               "step": r["step"], "cmd": r["cmd"], "red": rc != 0, "rc": rc, "on": tail if rc else "",
               "seconds": round(time.time() - t, 1)}
        with open(out, "a") as f:
            f.write(json.dumps(row) + "\n")
        print(f"  {'RED  ' if rc else 'green'} {r['tool']}: {r['step']} at {ref[:9]} ({row['seconds']} s)")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    on = sub.add_parser("on")
    on.add_argument("--by", default=os.environ.get("USER", "lead"))
    sub.add_parser("off")
    sub.add_parser("status")
    sub.add_parser("build")
    rb = sub.add_parser("readback")
    rb.add_argument("seal")
    rb.add_argument("commit")
    rb.add_argument("--list", action="store_true")
    rb.add_argument("--same", action="store_true", help="the build of COMMIT found the set already kept under its key")
    au = sub.add_parser("audit")
    au.add_argument("--since")
    a = ap.parse_args(argv)
    if a.cmd == "on":
        state().mkdir(parents=True, exist_ok=True)
        switch().write_text(json.dumps({"started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                        "owner_words": WORDS, "said": "owner, chat, 2026-12-15", "by": a.by}) + "\n")
        print(f"blackout on: {switch()}")
        return 0
    if a.cmd == "readback":
        bad, lines = readback(Path(a.seal), a.commit, a.same)
        if a.list:
            print("\n".join(lines))
        print("\n".join(f"READBACK FAULT: {b}" for b in bad) or f"read back: {len(lines)} files of main {a.commit[:9]}, whole, every plugin parses")
        return 1 if bad else 0
    if a.cmd == "off":
        switch().unlink(missing_ok=True)
        print("blackout off: every check runs again")
        return 0
    if a.cmd == "status":
        n = len(rows())
        if active():
            d = json.loads(switch().read_text() or "{}")
            print(f"blackout ON since {d.get('started')} by {d.get('by')}; {n} steps skipped so far ({skipped_log()})")
        else:
            print(f"blackout off; {n} steps in the skipped log")
        return 0
    if a.cmd == "build":
        ok, why = build()
        print(f"blackout build: {'ok' if ok else 'RED'}: {why}")
        return 0 if ok else 1
    return audit(a.since)


if __name__ == "__main__":
    sys.exit(main())
