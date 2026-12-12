"""The showcase's download is a plain MP4: one moov before the mdat with the whole length, no fragments (2026-12-12:
the playing fragments joined showed a phone 3:42 of an 18:28 film, the first of five segment indexes)."""
import json
import struct
import subprocess

from tools.ingame import walkfilm as W


def boxes(data: bytes) -> list[tuple[str, int, int]]:
    """The top-level boxes as (type, offset, size)."""
    out, i = [], 0
    while i + 8 <= len(data):
        size, kind = struct.unpack(">I4s", data[i:i + 8])
        if size == 1:
            size = struct.unpack(">Q", data[i + 8:i + 16])[0]
        elif size == 0:
            size = len(data) - i
        out.append((kind.decode("latin-1"), i, size))
        i += size
    return out


def mvhd_secs(data: bytes, moov_at: int, moov_size: int) -> float:
    j = data.index(b"mvhd", moov_at, moov_at + moov_size) + 4
    if data[j] == 1:
        scale, dur = struct.unpack(">IQ", data[j + 20:j + 32])
    else:
        scale, dur = struct.unpack(">II", data[j + 12:j + 20])
    return dur / scale


def assert_plain(data: bytes, secs: float) -> None:
    kinds = [k for k, _, _ in boxes(data)]
    assert "moof" not in kinds and "sidx" not in kinds and kinds.count("moov") == 1, kinds
    assert kinds.index("moov") < kinds.index("mdat"), kinds
    _, at, size = next(b for b in boxes(data) if b[0] == "moov")
    assert abs(mvhd_secs(data, at, size) - secs) <= 0.1


def film(tmp_path, secs=24):
    src = tmp_path / "film.page.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30",
                    "-f", "lavfi", "-i", "sine", "-t", str(secs), "-c:v", "libx264", "-crf", "8", "-g", "60",
                    "-c:a", "aac", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(src)], check=True)
    return src


def test_the_download_joined_is_a_plain_mp4_of_the_films_length(tmp_path):
    src = film(tmp_path)
    out = tmp_path / "showcase" / "w"
    m = W.showcase_parts(src, out, part_mib=0.5)
    assert len(m["parts"]) > 1 and len(m["download"]) > 1
    assert all((out / q).stat().st_size <= 0.5 * 2 ** 20 for q in m["download"])
    assert_plain(b"".join((out / q).read_bytes() for q in m["download"]), W.probe_secs(src))
    assert all(q.suffix in W.SERVED_MEDIA for q in out.iterdir() if q.name != "film.json"), list(out.iterdir())


def test_the_download_is_rebuilt_from_the_fragments_without_reencoding(tmp_path):
    src = film(tmp_path)
    out = tmp_path / "showcase" / "w"
    m = W.showcase_parts(src, out, part_mib=0.5)
    for q in m.pop("download"):
        (out / q).unlink()
    (out / "film.json").write_text(json.dumps(m))
    got = W.rebuild_download("w", tmp_path)
    assert json.loads((out / "film.json").read_text())["download"] == got["download"]
    assert_plain(b"".join((out / q).read_bytes() for q in got["download"]), W.probe_secs(src))
    assert not list(out.glob("*.tmp.mp4"))
    page = W.copy_showcase(tmp_path / "page", tmp_path) if (tmp_path / "showcase" / "latest").write_text("w") else None
    assert page["download"] == [f"showcase/{q}" for q in got["download"]]
