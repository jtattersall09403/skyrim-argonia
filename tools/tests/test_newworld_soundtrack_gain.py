"""soundtrack.gain_to: a short call in silence reaches its target loudness with a real peak (loudnorm's one pass fell
4 to 7 LU short on the soundscape's one-shots and the pack refused to build)."""
import shutil
import subprocess

import pytest

from tools.newworld.music import soundtrack as S

pytestmark = pytest.mark.skipif(not shutil.which(S.FFMPEG), reason="ffmpeg not on PATH")


@pytest.mark.parametrize("target", [-28.0, -18.0])
def test_one_shot_in_silence_reaches_target(tmp_path, target):
    src = tmp_path / "call.wav"   # 1.5 s of a quiet tone, then 4 s of silence: a call in a one-shot's file
    subprocess.run([S.FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=220:duration=1.5",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono:d=4", "-filter_complex",
                    "[0]volume=-30dB[a];[a][1]concat=n=2:v=0:a=1", str(src)], check=True)
    out = tmp_path / "out.wav"
    S.gain_to(src, out, target)
    lufs, peak = S.loudness(out)
    assert abs(lufs - target) <= 1 and peak <= S.TRUE_PEAK + 0.5   # a pure tone has no crest: the peak floor is judged on the real calls
