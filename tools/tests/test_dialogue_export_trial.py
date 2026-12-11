import json

from tools.dialogue_review import export_trial as et

NEW = """# X: new answers

## talk.self
- id: `a.tsv:1`
- prompt: Yourself
- rows:
  1. First row.
  2. Second row.
- models: mw00001, mw00002 (related)

## lint.py
all fine
"""


def test_export_rows_accepted_by_loader_fields(tmp_path):
    (tmp_path / "pk").mkdir()
    (tmp_path / "pk" / "new.md").write_text(NEW)
    data = {"answers": {"A1": {"id": "A1", "topic": "t", "rows": [{"id": "a.tsv:1"}, {"id": "a.tsv:2"}]}}, "scenes": {}}
    man = tmp_path / "m.jsonl"
    man.write_text(json.dumps({"answer": "Z", "source": "other"}) + "\n" + json.dumps({"answer": "Z", "source": "opus-sample"}) + "\n")
    n, missed = et.export(tmp_path, "opus-sample", tmp_path / "none.md", man, data)
    rows = [json.loads(x) for x in man.read_text().splitlines()]
    assert (n, missed) == (2, []) and len(rows) == 3 and rows[0]["source"] == "other"
    for r in rows[1:]:
        assert {"answer", "row", "status", "label", "text", "models", "source", "at"} <= set(r)
        assert r["answer"] == "A1" and r["status"] == "trial" and r["models"] == ["mw00001", "mw00002"]
    assert [r["text"] for r in rows[1:]] == ["First row.", "Second row."]
