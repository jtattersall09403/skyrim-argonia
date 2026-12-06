"""After the play machine is updated with main at a commit, every item landed at or before it is marked deployed."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import work_status as W  # noqa: E402


def test_landed_at_or_before_the_copied_commit_is_marked_deployed(tmp_path, monkeypatch):
    g = lambda *a: subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True, text=True).stdout.strip()
    g("init", "-q")
    for m in ("one", "two", "three"):
        g("-c", "user.email=a@b", "-c", "user.name=a", "commit", "-q", "--allow-empty", "-m", m)
    one, two, three = g("rev-list", "--reverse", "HEAD").split()
    ids = [f"ask:{x}:{s}" for x in ("a", "b", "c", "d") for s in ("landed", "deployed")]
    pile = {"items": [{"id": i, "category": "ask", "what": i} for i in ids]}
    monkeypatch.setattr(W.P, "load_pile", lambda repo: pile)
    monkeypatch.setattr(W.P, "pile_done", lambda repo, p: {json.loads(x)["item"] for x in
                                                          (tmp_path / "docs/work-status.jsonl").read_text().splitlines()
                                                          if json.loads(x)["state"] == "done"})
    (tmp_path / "docs").mkdir()
    rows = [("ask:a:landed", f"landed {one[:9]}"), ("ask:b:landed", f"landed as {three[:9]}"),
            ("ask:c:landed", "landed in the chat"), ("ask:d:landed", f"{two}")]
    (tmp_path / "docs/work-status.jsonl").write_text("".join(
        json.dumps({"item": i, "state": "done", "evidence": e, "at": "x"}) + "\n" for i, e in rows))
    marked, unknown = W.mark_deployed(two, tmp_path)
    assert sorted(marked) == ["ask:a:deployed", "ask:d:deployed"] and unknown == ["ask:c:landed"]
    assert W.mark_deployed(two, tmp_path)[0] == []
