"""Skyrim's sound files on Linux: read and check WAV, XWM and FUZ, pack and unpack FUZ, and make a WAV the game takes.

    python3 -m tools.audio info <file>...                 format, rate, channels, length, and what the game needs of it
    python3 -m tools.audio wav <in> <out.wav> [--mono]    any audio ffmpeg reads -> 16-bit PCM 44.1 kHz (stereo, or mono)
    python3 -m tools.audio fuz-unpack <in.fuz> <dir>      -> <name>.lip (when it has one) and <name>.xwm
    python3 -m tools.audio fuz-pack <in.xwm> <out.fuz> [--lip <in.lip>]

What the game takes (Skyrim SE, XAudio2):
- A sound descriptor (SNDR) or a music track (MUST) names a .wav or an .xwm; the game plays either. WAV is 16-bit PCM;
  44.1 kHz is what the game's own files use. A sound played on an object in the world (an emitter, a creature call)
  is mono: a stereo file is not placed in 3D. Music and ambient beds may be stereo.
- XWM is RIFF 'XWMA': a WAVEFORMATEX for WMA v2 (tag 0x0161), a 'dpds' table of the decoded byte count after each
  packet, then the packets. The game's own music is 44.1 kHz stereo at 48 kbps, packets of 2230 bytes. xWMA's stream
  is WMA v2 encoded with the bit reservoir and variable block lengths, which ffmpeg's wmav2 encoder does not make: an
  ffmpeg stream wrapped as XWMA does not decode (measured: 'Invalid last frame bit offset' on every packet). An XWM is
  made only by Microsoft's xWMAEncode.exe; we ship WAV.
- FUZ is a voice line: 'FUZE', version 1, the LIP's length, the LIP (lip-sync), then the XWM.
- A descriptor that names a missing file plays silence, with no error.
"""
from __future__ import annotations

import argparse
import struct
import subprocess
import sys
from pathlib import Path


def _riff_chunks(b: bytes):
    if b[:4] != b"RIFF":
        raise ValueError("not a RIFF file")
    i = 12
    while i + 8 <= len(b):
        cid, size = b[i:i + 4], struct.unpack_from("<I", b, i + 4)[0]
        yield cid, b[i + 8:i + 8 + size]
        i += 8 + size + (size & 1)


def riff(b: bytes) -> dict:
    """A WAV or XWM's format and length."""
    kind = b[8:12].decode("latin-1")
    ch = dict(_riff_chunks(b))
    tag, chans, rate, avg, align, bits = struct.unpack_from("<HHIIHH", ch[b"fmt "])
    out = {"kind": kind, "format_tag": hex(tag), "channels": chans, "rate": rate, "bits": bits,
           "bytes_per_second": avg, "block_align": align}
    if kind == "XWMA":
        dp = ch.get(b"dpds", b"")
        decoded = struct.unpack_from("<I", dp, len(dp) - 4)[0] if len(dp) >= 4 else 0
        out |= {"kbps": avg * 8 / 1000, "packets": len(dp) // 4,
                "seconds": round(decoded / (chans * 2 * rate), 3) if rate and chans else None}
    else:
        out["seconds"] = round(len(ch.get(b"data", b"")) / avg, 3) if avg else None
    return out


def fuz_split(b: bytes) -> tuple[bytes, bytes]:
    magic, version, lip_size = struct.unpack_from("<4sII", b)
    if magic != b"FUZE" or version != 1:
        raise ValueError("not a FUZ (FUZE, version 1)")
    return b[12:12 + lip_size], b[12 + lip_size:]


def fuz_join(xwm: bytes, lip: bytes = b"") -> bytes:
    return struct.pack("<4sII", b"FUZE", 1, len(lip)) + lip + xwm


def problems(info: dict, positional: bool = False) -> list[str]:
    """What the game would not take, or would not place, in a file read by riff()."""
    p = []
    if info["kind"] == "WAVE":
        if info["format_tag"] != "0x1" or info["bits"] != 16:
            p.append(f"WAV must be 16-bit PCM (format {info['format_tag']}, {info['bits']} bits)")
    elif info["kind"] == "XWMA":
        if info["format_tag"] != "0x161":
            p.append(f"XWM must be WMA v2 (tag {info['format_tag']})")
        if not info["packets"]:
            p.append("XWM has no dpds table")
    if info["channels"] not in (1, 2, 6):
        p.append(f"{info['channels']} channels: XAudio2 takes 1, 2 or 6")
    if positional and info["channels"] != 1:
        p.append("a sound placed in the world must be mono")
    if info["rate"] not in (22050, 44100, 48000):
        p.append(f"{info['rate']} Hz: use 44100")
    return p


def decodes(xwm: bytes) -> bool:
    """ffmpeg's xWMA reader decodes it as the game does (bit reservoir, variable block lengths) without an error."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "xwma", "-i", "-", "-f", "null", "-"],
                       input=xwm, capture_output=True)
    return r.returncode == 0 and not r.stderr.strip()


def info(path: Path) -> dict:
    b = path.read_bytes()
    lip, audio = fuz_split(b) if b[:4] == b"FUZE" else (None, b)
    a = riff(audio)
    p = problems(a)
    if a["kind"] == "XWMA" and not decodes(audio):
        p.append("the XWM stream does not decode (not made by xWMAEncode)")
    if lip is None:
        return a | {"problems": p}
    return {"kind": "FUZE", "lip_bytes": len(lip), "audio": a, "problems": p}


def to_wav(src: Path, dst: Path, mono: bool = False) -> None:
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-map", "0:a:0",
                    "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "1" if mono else "2", str(dst)], check=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools.audio", description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("info")
    s.add_argument("files", nargs="+", type=Path)
    s.add_argument("--positional", action="store_true", help="the sound plays on an object in the world")
    s = sub.add_parser("wav")
    s.add_argument("src", type=Path)
    s.add_argument("dst", type=Path)
    s.add_argument("--mono", action="store_true")
    s = sub.add_parser("fuz-unpack")
    s.add_argument("src", type=Path)
    s.add_argument("dir", type=Path)
    s = sub.add_parser("fuz-pack")
    s.add_argument("xwm", type=Path)
    s.add_argument("dst", type=Path)
    s.add_argument("--lip", type=Path)
    a = ap.parse_args(argv)
    bad = 0
    if a.cmd == "info":
        for f in a.files:
            i = info(f)
            if a.positional:
                i["problems"] = problems(i.get("audio", i), positional=True)
            bad |= bool(i["problems"])
            print(f"{f}: {i}")
    elif a.cmd == "wav":
        to_wav(a.src, a.dst, a.mono)
    elif a.cmd == "fuz-unpack":
        lip, xwm = fuz_split(a.src.read_bytes())
        a.dir.mkdir(parents=True, exist_ok=True)
        if lip:
            (a.dir / f"{a.src.stem}.lip").write_bytes(lip)
        (a.dir / f"{a.src.stem}.xwm").write_bytes(xwm)
    elif a.cmd == "fuz-pack":
        a.dst.write_bytes(fuz_join(a.xwm.read_bytes(), a.lip.read_bytes() if a.lip else b""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
