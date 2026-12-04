"""The bench's ledger of builds is appended to, never rewritten (tools/places/bench.py)."""
import json

from tools.places import bench


def test_the_ledger_only_grows_and_a_log_restores_a_missing_build(tmp_path, monkeypatch):
    led = tmp_path / "builds.jsonl"
    monkeypatch.setenv("ARGONIA_BENCH_BUILDS", str(led))
    assert bench.ledger_add({"place": "a", "esp_sha256": "1", "commit": "c1"})
    assert bench.ledger_add({"place": "b", "esp_sha256": "2", "commit": "c2"})
    assert not bench.ledger_add({"place": "a", "esp_sha256": "1", "commit": "c1"})
    log = tmp_path / "job.log"
    log.write_text('noise\n{"bench": true, "place": "a", "esp_sha256": "3", "commit": "c3"}\n')
    assert [r["commit"] for r in bench.ledger_from_log(log, world="w")] == ["c3"]
    rows = [json.loads(x) for x in led.read_text().splitlines()]
    assert [r["commit"] for r in rows] == ["c1", "c2", "c3"] and rows[2]["world_sha256"] == "w"
