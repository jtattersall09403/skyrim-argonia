"""One landing at a time, in the order queued."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import land_queue as q  # noqa: E402


def test_lands_in_order_once_each_and_logs_refusals(tmp_path, monkeypatch):
    monkeypatch.setattr(q, "STATE", tmp_path)
    monkeypatch.setattr(q, "QUEUE", tmp_path / "land-queue.json")
    log = tmp_path / "landed"
    stub = tmp_path / "land.sh"
    stub.write_text(f'#!/bin/sh\necho "$1" >> {log}\ncase "$1" in *b) echo "refused: b conflicts" >&2; exit 1;; esac\n')
    stub.chmod(0o755)
    monkeypatch.setenv("LAND_QUEUE_CMD", str(stub))
    starts = []
    for w in ("a", "b", "a", "c"):
        q.add(str(tmp_path / w), False, start=lambda: starts.append(1))
    assert q.run() == 0
    assert [Path(x).name for x in log.read_text().split()] == ["a", "b", "c"]
    assert q.wait(str(tmp_path / "b")) == 1 and q.wait(str(tmp_path / "c")) == 0
    assert q.wait(str(tmp_path / "zz")) == 2
