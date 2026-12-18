"""The relief's directions store puts the old wording back and the new again, in tsv, quest lines and records."""
import json

from tools.questform import directions_store as S


def test_undo_redo(tmp_path):
    (tmp_path / "story/data").mkdir(parents=True)
    (tmp_path / "t.tsv").write_text("talk.directions\tnew way\n", encoding="utf-8")
    (tmp_path / "q.json").write_text(json.dumps({"t": {"infos": [{"lines": ["new two"]}]}}), encoding="utf-8")
    (tmp_path / "r.yaml").write_text("journalText: new three\n", encoding="utf-8")
    rows = [{"file": "t.tsv", "key": "1", "old": "old way", "new": "new way"},
            {"file": "q.json", "key": "t#0#0", "old": "old two", "new": "new two"},
            {"file": "r.yaml", "key": "stage:10:journalText", "old": "old three", "new": "new three"}]
    (tmp_path / S.STORE).write_text(json.dumps(rows), encoding="utf-8")
    assert S.run(tmp_path, undo=True) == 0
    assert "old way" in (tmp_path / "t.tsv").read_text()
    assert json.loads((tmp_path / "q.json").read_text())["t"]["infos"][0]["lines"] == ["old two"]
    assert "old three" in (tmp_path / "r.yaml").read_text()
    assert S.run(tmp_path, undo=False) == 0
    assert "new way" in (tmp_path / "t.tsv").read_text() and "new three" in (tmp_path / "r.yaml").read_text()
