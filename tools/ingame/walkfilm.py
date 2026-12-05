"""A film of an agent's walk: the game's screen recorded on the play machine, cut to the action, captioned in plain
English from the walker's own notes.

    python3 -m tools.ingame.walkfilm start <walk-id>     start recording the game's screen (720p, 15 fps)
    python3 -m tools.ingame.walkfilm note "<text>"       a caption: what I am checking, what I see, what I conclude
    python3 -m tools.ingame.walkfilm stop                stop, fetch the recording and cut the film
    python3 -m tools.ingame.walkfilm cut <walk-id>       cut (again) from a fetched recording

hand.sh logs each of its moves into the running walk's log by itself. The film lands at
~/.argonia/state/ingame-check/walkfilm/<walk-id>/film.mp4 (never in the repo: decision 0003), where the progress
dashboard (tooling/projection.py) picks up the newest one.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
STILLS = Path(os.environ.get("ARGONIA_STILLS", Path.home() / ".argonia" / "state" / "ingame-check"))
FILMS = STILLS / "walkfilm"
CURRENT = FILMS / "current"          # holds the running walk's id; hand.sh logs into its log while it exists
RUN = Path(os.environ.get("HAND_RUN", REPO / "infra" / "gpu-box" / "run.sh"))
FF = r"C:\argonia\tools\ffmpeg\bin\ffmpeg.exe"
REMOTE = "C:/argonia/logs/walkfilm"

READ_RATE = 14.0      # characters a second a viewer reads
MIN_CAPTION = 3.0     # seconds, the shortest a caption stays up
MOVE_SHOT = 4.0       # seconds kept from the start of each hand move (the move itself; its settling wait is cut)
LEAD = 1.0            # seconds of footage before a note's moment
TARGET_MIB = 28.0
MAX_KBPS, MIN_KBPS = 2500, 1000


def log_path(walk: str) -> Path:
    return FILMS / walk / "log.jsonl"


def append(walk: str, ev: dict) -> None:
    p = log_path(walk)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write(json.dumps({"t": round(time.time(), 3), **ev}) + "\n")


def running() -> str | None:
    return CURRENT.read_text().strip() or None if CURRENT.exists() else None


# --- the cut -------------------------------------------------------------------------------------------------------

def caption_secs(text: str) -> float:
    return round(max(MIN_CAPTION, len(text) / READ_RATE), 2)


def shots(events: list[dict], t0: float, duration: float) -> list[dict]:
    """The film's shots in order: each hand move a short uncaptioned shot from its start, each note a shot long enough
    to read its caption. A shot never reuses footage: it starts no earlier than the last one ended, so every note keeps
    its whole reading time in a shot of its own. Idle spans between them are dropped."""
    out, end = [], 0.0
    for e in sorted(events, key=lambda e: e["t"]):
        if e.get("kind") == "note":
            want, length, cap = e["t"] - t0 - LEAD, caption_secs(e["text"]), e["text"]
        elif e.get("kind") == "move":
            want, length, cap = e["t"] - t0, MOVE_SHOT, None
        else:
            continue
        if cap is None and out and out[-1]["caption"] is None and want <= out[-1]["b"] + 0.01:
            out[-1]["b"] = end = round(max(out[-1]["b"], min(duration, want + length)), 3)
            continue                             # two moves running together are one shot
        a = max(want, end, 0.0)
        if a + length > duration:               # past the recording's end: take the last stretch there is
            a = max(0.0, duration - length, end if cap is None else 0.0)
        b = min(duration, a + length)
        if b - a < 0.5:
            continue
        out.append({"a": round(a, 3), "b": round(b, 3), "caption": cap})
        end = b
    return out


def fit(sh: list[dict], target_mib: float = TARGET_MIB) -> tuple[list[dict], int]:
    """Shots that fit the size target, from the first, and the video bitrate (kbit/s) to encode them at."""
    budget = target_mib * 8 * 1024 * 0.92          # kbit, a margin for the container and rate wobble
    total = sum(s["b"] - s["a"] for s in sh)
    if total and budget / total >= MIN_KBPS:
        return sh, int(min(MAX_KBPS, budget / total))
    keep, t = [], 0.0
    for s in sh:
        if (t + s["b"] - s["a"]) * MIN_KBPS > budget:
            break
        keep.append(s)
        t += s["b"] - s["a"]
    return keep, MIN_KBPS


def srt(sh: list[dict]) -> str:
    def stamp(x: float) -> str:
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    rows, t, n = [], 0.0, 0
    for s in sh:
        d = s["b"] - s["a"]
        if s["caption"]:
            n += 1
            rows.append(f"{n}\n{stamp(t)} --> {stamp(t + d)}\n{s['caption']}\n")
        t += d
    return "\n".join(rows)


def render(raw: Path, sh: list[dict], kbps: int, out: Path) -> None:
    work = out.parent
    (work / "captions.srt").write_text(srt(sh))
    parts = [f"[0:v]trim=start={s['a']}:end={s['b']},setpts=PTS-STARTPTS[v{i}]" for i, s in enumerate(sh)]
    cat = "".join(f"[v{i}]" for i in range(len(sh))) + f"concat=n={len(sh)}:v=1:a=0[c]"
    style = "FontName=DejaVu Sans,FontSize=14,BorderStyle=3,Outline=1,Shadow=0,BackColour=&H80000000,MarginV=18"
    sub = f"[c]scale=-2:720,fps=15,subtitles=captions.srt:force_style='{style}'[o]"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw.resolve()), "-filter_complex",
                    ";".join([*parts, cat, sub]), "-map", "[o]", "-an", "-c:v", "libx264", "-preset", "medium",
                    "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.3)}k", "-bufsize", f"{kbps * 2}k",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out.resolve())], cwd=work, check=True)


def probe_secs(p: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=True)
    try:
        return float(r.stdout.strip())
    except ValueError:                           # a recording stopped hard has no duration in its header: its last frame
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time",
                            "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True)
        ts = [float(x) for x in r.stdout.split() if x.replace(".", "", 1).isdigit()]
        if not ts:
            raise SystemExit(f"walkfilm: the recording {p} holds no frames")
        return ts[-1]


def cut(walk: str, target_mib: float = TARGET_MIB) -> Path:
    d = FILMS / walk
    events = [json.loads(x) for x in log_path(walk).read_text().splitlines() if x.strip()]
    t0 = next(e["t_video"] for e in reversed(events) if e.get("kind") == "start" and "t_video" in e)
    raw = d / "raw.mkv"
    sh, kbps = fit(shots(events, t0, probe_secs(raw)), target_mib)
    if not sh:
        raise SystemExit("walkfilm: nothing logged to cut")
    out = d / "film.mp4"
    for _ in range(3):
        render(raw, sh, kbps, out)
        mib = out.stat().st_size / 2 ** 20
        if mib <= target_mib:
            break
        kbps = int(kbps * target_mib / mib * 0.9)
    (d / "film.json").write_text(json.dumps({"walk": walk, "made": time.strftime("%Y-%m-%d %H:%M", time.gmtime()), "kbps": kbps,
                                             "secs": round(sum(s["b"] - s["a"] for s in sh), 1), "shots": sh},
                                            indent=1))
    print(f"{out} {out.stat().st_size / 2 ** 20:.1f} MiB, {len(sh)} shots")
    return out


# --- the recording on the play machine ----------------------------------------------------------------------------

def remote_start(walk: str) -> None:
    # ddagrab of the game's screen, scaled to 720p at 15 fps, written as Matroska so a hard stop still leaves a
    # playable file; NVENC where a one-frame test encode works (the listed
    # encoder can still refuse an old driver), else x264 at its lightest so the game keeps its frame rate
    ps = (f"New-Item -ItemType Directory -Force {REMOTE} | Out-Null; $ff='{FF}'; "
          f"& $ff -hide_banner -loglevel quiet -f lavfi -i nullsrc=s=256x256 -frames:v 1 -c:v h264_nvenc -f null - 2>$null; "
          f"$enc = if ($LASTEXITCODE -eq 0) {{ '-c:v h264_nvenc -preset p1 -b:v 6M' }} "
          "else { '-c:v libx264 -preset ultrafast -crf 26' }; "
          f"$a = \"-hide_banner -loglevel error -y -f lavfi -i ddagrab=output_idx=0:draw_mouse=0:framerate=15,hwdownload,format=bgra "
          f"-vf scale=-2:720,format=yuv420p $enc {REMOTE}/{walk}.mkv\"; "
          f"[math]::Round(((Get-Date).ToUniversalTime() - [datetime]'1970-01-01').TotalSeconds, 3) | Set-Content {REMOTE}/{walk}.t0; "
          f"(Start-Process $ff -ArgumentList $a -WindowStyle Hidden -RedirectStandardError {REMOTE}/{walk}.err -PassThru).Id | Set-Content {REMOTE}/{walk}.pid")
    subprocess.run([str(RUN), "desktop", ps], env={**os.environ, "DESKTOP_JOB": "walkfilm"}, check=True)


def remote_stop(walk: str, d: Path) -> float:
    subprocess.run([str(RUN), "ps", f"Stop-Process -Id (Get-Content {REMOTE}/{walk}.pid) -Force -EA SilentlyContinue; "
                    "Start-Sleep 2"], check=True)
    subprocess.run([str(RUN), "get", f"{REMOTE}/{walk}.mkv", str(d / "raw.mkv")], check=True)
    subprocess.run([str(RUN), "get", f"{REMOTE}/{walk}.t0", str(d / "t0")], check=True)
    subprocess.run([str(RUN), "ps", f"Remove-Item {REMOTE}/{walk}.* -EA SilentlyContinue"], check=False)
    raw = d / "raw.mkv"
    if not raw.exists() or raw.stat().st_size < 10_000:
        log = subprocess.run([str(RUN), "ps", f"Get-Content {REMOTE}/{walk}.err -Tail 5 -EA SilentlyContinue"],
                             capture_output=True, text=True).stdout.strip()
        raise SystemExit(f"walkfilm: the play machine recorded nothing for {walk} (the recording came back empty); "
                         f"its recorder's last words: {log or 'none'}")
    return float((d / "t0").read_text().strip().lstrip("\ufeff"))


def remote_status(walk: str) -> str:
    """The recording's size and length on the play machine, read in one call: size from the file, length from the
    start time it wrote (a Matroska still being written has no duration in its header), and whether its recorder runs."""
    ps = (f"$f = Get-Item {REMOTE}/{walk}.mkv -EA SilentlyContinue; $t0 = [double](Get-Content {REMOTE}/{walk}.t0 -EA SilentlyContinue); "
          f"$now = ((Get-Date).ToUniversalTime() - [datetime]'1970-01-01').TotalSeconds; "
          f"$up = [bool](Get-Process -Id (Get-Content {REMOTE}/{walk}.pid -EA SilentlyContinue) -EA SilentlyContinue); "
          "'{0} {1} {2}' -f $(if ($f) { $f.Length } else { -1 }), $(if ($t0) { [math]::Round($now - $t0) } else { -1 }), $up")
    r = subprocess.run([str(RUN), "ps", ps], capture_output=True, text=True, check=True)
    size, secs, up = r.stdout.split()[-3:]
    if int(size) < 0:
        return f"walkfilm: {walk} has no recording on the play machine"
    return (f"walkfilm: {walk} {int(size) / 2 ** 20:.1f} MiB, {int(secs) // 60}m{int(secs) % 60:02d}s, "
            f"recorder {'running' if up == 'True' else 'stopped'}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("start").add_argument("walk")
    sub.add_parser("note").add_argument("text")
    sub.add_parser("move").add_argument("label")       # hand.sh's own log line
    sub.add_parser("stop")
    sub.add_parser("status")
    c = sub.add_parser("cut")
    c.add_argument("walk")
    c.add_argument("--target-mib", type=float, default=TARGET_MIB)
    a = ap.parse_args(argv)
    if a.cmd == "start":
        if running():
            raise SystemExit(f"walkfilm: {running()} is still recording; stop it first")
        if not all(ch.isalnum() or ch in "-_" for ch in a.walk):
            raise SystemExit("walkfilm: a walk id is letters, digits, - and _")
        append(a.walk, {"kind": "start"})
        remote_start(a.walk)
        CURRENT.write_text(a.walk)
        print(f"walkfilm: recording {a.walk}")
    elif a.cmd in ("note", "move"):
        w = running()
        if not w:
            if a.cmd == "move":
                return 0
            raise SystemExit("walkfilm: no walk is recording")
        append(w, {"kind": "note", "text": a.text.strip()} if a.cmd == "note" else {"kind": "move", "label": a.label})
    elif a.cmd == "stop":
        w = running()
        if not w:
            raise SystemExit("walkfilm: no walk is recording")
        CURRENT.unlink()
        t_video = remote_stop(w, FILMS / w)
        append(w, {"kind": "start", "t_video": t_video})
        try:
            cut(w)
        except subprocess.CalledProcessError as e:
            raise SystemExit(f"walkfilm: the recording of {w} was fetched but could not be cut ({e.cmd[0]} failed); "
                             f"run `walkfilm cut {w}` to try again")
    elif a.cmd == "status":
        w = running()
        if not w:
            raise SystemExit("walkfilm: no walk is recording")
        print(remote_status(w))
    else:
        cut(a.walk, a.target_mib)
    return 0


if __name__ == "__main__":
    sys.exit(main())
