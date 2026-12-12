"""The showcase's download is a plain MP4 the page builds from a small head and the playing parts' samples, so the
samples are stored once (2026-12-12: the fragments joined showed a phone 3:42 of an 18:28 film; a second, plain copy
did not fit the 256 MiB one version of the page may hold)."""
import json
import struct
import subprocess

import pytest

from tools.ingame import walkfilm as W


def page_join(out, man) -> bytes:
    """The page's showParts and mdats (tooling/projection_page.html), the same logic in Python."""
    bufs = [(out / man["download_head"]).read_bytes()]
    for q in man["parts"]:
        bufs += W.mdat_payloads((out / q).read_bytes())
    return b"".join(bufs)


def mvhd_secs(data: bytes, at: int, size: int) -> float:
    j = data.index(b"mvhd", at, at + size) + 4
    if data[j] == 1:
        scale, dur = struct.unpack(">IQ", data[j + 20:j + 32])
    else:
        scale, dur = struct.unpack(">II", data[j + 12:j + 20])
    return dur / scale


def frames(p) -> str:
    return subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                           "stream=nb_read_frames", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout


def assert_plain(tmp_path, data: bytes, src) -> None:
    bs = list(W.mp4_boxes(data))
    kinds = [b[0] for b in bs]
    assert "moof" not in kinds and "sidx" not in kinds and kinds.count("moov") == 1, kinds
    assert kinds.index("moov") < kinds.index("mdat"), kinds
    _, at, size, _ = bs[kinds.index("moov")]
    assert abs(mvhd_secs(data, at, size) - W.probe_secs(src)) <= 0.1
    j = tmp_path / "joined.mp4"
    j.write_bytes(data)
    assert frames(j).strip() == frames(src).strip() != ""
    assert subprocess.run(["ffmpeg", "-v", "error", "-i", str(j), "-f", "null", "-"],
                          capture_output=True, text=True).stderr == ""
    pk = lambda p: sorted([(ln.split(b",")[0], i, ln.split(b",")[5]) for i, ln in enumerate(subprocess.run(  # noqa: E731
        ["ffmpeg", "-v", "error", "-i", str(p), "-c", "copy", "-f", "framemd5", "-"], capture_output=True).stdout
        .splitlines()) if not ln.startswith(b"#")])   # each stream's packet data hashes in order
    assert [(a, h) for a, _, h in pk(j)] == [(a, h) for a, _, h in pk(src)]


def film(tmp_path, sound: bool, secs=24):
    src = tmp_path / "film.page.mp4"
    a = ["-f", "lavfi", "-i", "sine", "-c:a", "aac"] if sound else []
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30", *a,
                    "-t", str(secs), "-c:v", "libx264", "-crf", "8", "-g", "60", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(src)], check=True)
    return src


@pytest.mark.parametrize("sound", [False, True])
def test_the_page_built_download_is_a_plain_mp4_of_the_whole_film(tmp_path, sound):
    src = film(tmp_path, sound)
    out = tmp_path / "showcase" / "w"
    m = W.showcase_parts(src, out, part_mib=0.5)
    assert len(m["parts"]) > 1 and (out / m["download_head"]).stat().st_size < 64 * 1024
    assert_plain(tmp_path, page_join(out, m), src)
    assert all(q.suffix in W.SERVED_MEDIA for q in out.iterdir()), list(out.iterdir())
    assert not list(out.glob("*.tmp.mp4"))


def test_the_head_is_rebuilt_from_the_parts_and_copied_for_the_page(tmp_path):
    src = film(tmp_path, False)
    out = tmp_path / "showcase" / "w"
    m = W.showcase_parts(src, out, part_mib=0.5)
    (out / m.pop("download_head")).unlink()
    (out / "film.json").write_text(json.dumps(m))
    got = W.rebuild_download("w", tmp_path)
    assert json.loads((out / "film.json").read_text())["download_head"] == "dl-head.mp4"
    assert_plain(tmp_path, page_join(out, got), src)
    (tmp_path / "showcase" / "latest").write_text("w")
    assert W.copy_showcase(tmp_path / "page", tmp_path)["download_head"] == "showcase/dl-head.mp4"
