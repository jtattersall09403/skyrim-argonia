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
        json.dumps({"item": i, "state": "done", "evidence": e,
                    "at": "2099-01-01T00:00:00Z" if i == "ask:c:landed" else "2026-01-01T00:00:00Z"}) + "\n"
        for i, e in rows))
    marked, unknown = W.mark_deployed(two, tmp_path)
    assert sorted(marked) == ["ask:a:deployed", "ask:d:deployed"] and unknown == ["ask:c:landed"]
    assert W.mark_deployed(two, tmp_path)[0] == []


def test_a_card_reopened_and_cured_again_is_marked_deployed_again_by_the_next_update(tmp_path, monkeypatch):
    """8b91bc3bf: four cards cured again after a walk reopened them stayed "wait for the next full update" after it:
    their deployed step was done from an update before the reopening, and the update marked only steps not done."""
    g = lambda *a: subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True, text=True).stdout.strip()  # noqa: E731
    g("init", "-q")
    for m in ("one", "two"):
        g("-c", "user.email=a@b", "-c", "user.name=a", "commit", "-q", "--allow-empty", "-m", m)
    one, two = g("rev-list", "--reverse", "HEAD").split()
    pile = {"items": [{"id": "ask:a:landed", "category": "ask", "what": "a"},
                      {"id": "ask:a:deployed", "category": "ask", "what": "a", "check": True},
                      {"id": "ask:a:seen", "category": "ask", "what": "a", "check": True},
                      {"id": "quest:Q:fit", "category": "quest", "what": "q"},
                      {"id": "quest:Q:deployed", "category": "quest", "what": "q", "check": True}]}
    monkeypatch.setattr(W.P, "load_pile", lambda repo: pile)
    (tmp_path / "docs").mkdir()
    rows = [("ask:a:landed", "done", one[:9], "2026-01-01T00:00:00Z"),
            ("ask:a:deployed", "done", "updated", "2026-01-02T00:00:00Z"),
            ("ask:a:seen", "open", "reopened: still 1", "2026-01-03T00:00:00Z"),
            ("ask:a:landed", "done", two[:9], "2026-01-04T00:00:00Z"),       # cured again, in the copied commit
            ("quest:Q:deployed", "done", "updated", "2026-01-02T00:00:00Z"),
            ("quest:Q:fit", "done", "reach finding withdrawn", "2026-01-04T00:00:00Z")]   # no commit: by its time
    (tmp_path / "docs/work-status.jsonl").write_text("".join(
        json.dumps({"item": i, "state": s, "evidence": e, "at": t}) + "\n" for i, s, e, t in rows))
    marked, _ = W.mark_deployed(two, tmp_path)
    assert sorted(marked) == ["ask:a:deployed", "quest:Q:deployed"]
    assert W.mark_deployed(two, tmp_path)[0] == []                           # once
    import projection as P
    test = P.machine_holds({"commit": two, "at": 0.0}, tmp_path)
    steps = [{"id": "ask:a:deployed", "done": P.ts("2026-01-02T00:00:00Z")}]
    assert test("pile", steps, P.ts("2026-01-04T00:00:00Z"))                # the board reads the newest mark


def test_a_failed_cure_reopens_its_own_item_and_a_refound_ask_merges(tmp_path, monkeypatch):
    import projection as P
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/asks.jsonl").write_text(
        json.dumps({"slug": "directions-in-quests", "title": "t", "steps": ["landed", "deployed", "seen"],
                    "evidence": "e", "at": "2026-12-06T10:00:00Z"}) + "\n"
        + json.dumps({"slug": "directions-no-paces", "title": "t2", "steps": ["landed"], "evidence": "e",
                      "at": "2026-12-06T17:00:00Z"}) + "\n")
    (tmp_path / "docs/work-status.jsonl").write_text("")
    monkeypatch.setattr(W.P, "load_pile", lambda repo: {"items": P.ask_items(repo)})
    before = len(P.ask_items(tmp_path))
    assert W.reopen("ask:directions-in-quests", "the cure did not hold in game", repo=tmp_path) == \
        ["ask:directions-in-quests:seen"]
    assert W.reopen("ask:directions-in-quests:seen", "again", redo=True, repo=tmp_path) == \
        ["ask:directions-in-quests:seen", "ask:directions-in-quests:landed", "ask:directions-in-quests:deployed"]
    W.merge("ask:directions-no-paces", "ask:directions-in-quests", "a rule of the same directions work", tmp_path)
    assert len(P.ask_items(tmp_path)) == before - 1


def test_a_proven_shape_card_is_seen_once_its_fix_is_on_the_play_machine(tmp_path, monkeypatch):
    """Owner, #128, 2026-12-15: a fix of a shape already proven in the game is done when it is deployed, unwalked."""
    g = lambda *a: subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True, text=True).stdout.strip()  # noqa: E731
    g("init", "-q")
    g("-c", "user.email=a@b", "-c", "user.name=a", "commit", "-q", "--allow-empty", "-m", "one")
    one = g("rev-parse", "HEAD")
    pile = {"items": [{"id": f"ask:{x}:{s}", "category": "ask", "what": x, **({"check": True} if s != "landed" else {})}
                      for x in ("p", "n") for s in ("landed", "deployed", "seen")]}
    monkeypatch.setattr(W.P, "load_pile", lambda repo: pile)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/work-status.jsonl").write_text("".join(json.dumps(r) + "\n" for r in [
        {"item": "ask:p", "state": "proven", "by": "quest-build", "evidence": "x", "at": "2026-01-01T00:00:00Z"},
        {"item": "ask:p:landed", "state": "done", "evidence": one[:9], "at": "2026-01-01T00:00:00Z"},
        {"item": "ask:n:landed", "state": "done", "evidence": one[:9], "at": "2026-01-01T00:00:00Z"}]))
    marked, _ = W.mark_deployed(one, tmp_path)
    assert sorted(marked) == ["ask:n:deployed", "ask:p:deployed", "ask:p:seen"]
