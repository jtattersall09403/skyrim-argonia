"""The showcase's page copy is fitted to a size target before it is segmented (2026-12-12: the recut's 168 parts
were the 1.36 GiB 1080p film cut as it was)."""
import json
import subprocess

from tools.ingame import walkfilm as W


def test_the_page_copy_is_fitted_and_its_parts_are_under_the_limit(tmp_path):
    src = tmp_path / "film.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30",
                    "-t", "20", "-c:v", "libx264", "-crf", "10", "-g", "60", "-pix_fmt", "yuv420p", str(src)], check=True)
    out = tmp_path / "small.mp4"
    W.render_page_copy(src, out, target_mib=1.0)
    assert out.stat().st_size < src.stat().st_size / 4
    assert out.stat().st_size <= 1.0 * 2 ** 20 * 1.35
    h = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=height",
                        "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout.strip()
    assert h == str(W.SHOW_PAGE_HEIGHT)


def test_page_copy_rewrites_the_manifest(tmp_path):
    (tmp_path / "w").mkdir(); (tmp_path / "showcase" / "w").mkdir(parents=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30",
                    "-t", "12", "-c:v", "libx264", "-g", "60", "-pix_fmt", "yuv420p", str(tmp_path / "w" / "film.mp4")], check=True)
    (tmp_path / "showcase" / "w" / "film.json").write_text(json.dumps({"walk": "w", "shots": 3, "parts": ["old"]}))
    m = W.page_copy("w", tmp_path)
    assert m["shots"] == 3 and m["parts"] != ["old"] and m["init"] == "init.mp4"
    assert all((tmp_path / "showcase" / "w" / q).exists() for q in m["parts"])
