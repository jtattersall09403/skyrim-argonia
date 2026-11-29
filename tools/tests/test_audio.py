"""tools.audio: WAV made for the game, FUZ packed and unpacked byte for byte, an ffmpeg-made XWM refused, and the
game's own music and voice read as the game's (when the game's archives are on this machine)."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

from tools import audio

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")


def _sine(tmp: Path) -> Path:
    src = tmp / "s.flac"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=2", str(src)],
                   check=True)
    return src


def test_wav_mono_for_the_world_and_stereo_refused_there(tmp_path):
    src = _sine(tmp_path)
    audio.to_wav(src, tmp_path / "m.wav", mono=True)
    audio.to_wav(src, tmp_path / "s.wav")
    m, s = audio.info(tmp_path / "m.wav"), audio.info(tmp_path / "s.wav")
    assert (m["channels"], m["rate"], m["bits"], m["problems"]) == (1, 44100, 16, [])
    assert s["channels"] == 2 and s["problems"] == []
    assert audio.problems(s, positional=True) == ["a sound placed in the world must be mono"]


def test_ffmpeg_wma_wrapped_as_xwm_is_refused(tmp_path):
    src = _sine(tmp_path)
    asf, raw = tmp_path / "s.asf", tmp_path / "s.raw"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-ac", "2", "-ar", "44100", "-c:a", "wmav2",
                    "-b:a", "48k", str(asf)], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(asf), "-map", "0:a", "-c", "copy", "-f", "data",
                    str(raw)], check=True)
    data = raw.read_bytes()
    align = 278
    n = len(data) // align
    fmt = struct.pack("<HHIIHHH", 0x161, 2, 44100, 6000, align, 16, 0)
    dp = b"".join(struct.pack("<I", (i + 1) * 8192) for i in range(n))
    body = (b"XWMA" + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"dpds" + struct.pack("<I", len(dp)) + dp
            + b"data" + struct.pack("<I", n * align) + data[:n * align])
    (tmp_path / "f.xwm").write_bytes(b"RIFF" + struct.pack("<I", len(body)) + body)
    assert "the XWM stream does not decode (not made by xWMAEncode)" in audio.info(tmp_path / "f.xwm")["problems"]


def test_fuz_round_trip(tmp_path):
    audio.to_wav(_sine(tmp_path), tmp_path / "a.wav", mono=True)
    wav, lip = (tmp_path / "a.wav").read_bytes(), b"LIPDATA" * 10
    fuz = audio.fuz_join(wav, lip)
    assert fuz[:4] == b"FUZE" and audio.fuz_split(fuz) == (lip, wav)


def test_the_games_own_files_read_clean():
    data = Path.home() / "games/skyrimse/Data"
    if not (data / "Skyrim - Sounds.bsa").exists():
        pytest.skip("no game archives here")
    from tools.navmesh import bsa
    from tools.places.assets.resolve import _decompress
    a = bsa.Archive(bsa.local(data / "Skyrim - Sounds.bsa"))
    xwm = _decompress(a, "music/town/mus_village_03.xwm")
    i = audio.riff(xwm)
    assert (i["kind"], i["channels"], i["rate"], i["kbps"], i["block_align"]) == ("XWMA", 2, 44100, 48.0, 2230)
    assert audio.decodes(xwm) and audio.problems(i) == []
    v = bsa.Archive(bsa.local(data / "Skyrim - Voices_en0.bsa"))
    key = sorted(k for k in v.files if k.endswith(".fuz"))[0]
    fuz = _decompress(v, key)
    lip, x = audio.fuz_split(fuz)
    assert audio.fuz_join(x, lip) == fuz and audio.riff(x)["channels"] == 1
