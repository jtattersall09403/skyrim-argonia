"""owner_inbox: the items ledger and its verbs, with a stub in place of GitHub (nothing is posted)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import owner_inbox as oi  # noqa: E402

OWNER = oi.OWNER
BOT = "github-actions[bot]"


class Hub:
    """A stand-in GitHub: issues with comments; posts are recorded, never sent."""

    def __init__(self):
        self.issues = {108: {"number": 108, "title": "Major set", "user": {"login": OWNER}, "body": "x",
                             "labels": [], "comments": 1},
                       94: {"number": 94, "title": "Art call", "user": {"login": BOT}, "body": "y",
                            "labels": [], "comments": 1},
                       63: {"number": 63, "title": "Logs call", "user": {"login": BOT}, "body": "z",
                            "labels": [], "comments": 0}}
        self.comments = {108: [], 94: [{"id": 9401, "user": {"login": OWNER}, "body": "approve", "created_at": "t"}],
                         63: []}
        self.posted = []

    def api(self, path, method="GET", fields=None, paginate=False):
        if path.startswith(f"repos/{oi.REPO}/issues/comments/"):
            cid = int(path.rsplit("/", 1)[1])
            for cs in self.comments.values():
                for c in cs:
                    if c["id"] == cid:
                        return c
            return {}
        if "/comments" in path:
            return self.comments[int(path.split("/issues/")[1].split("/")[0])]
        if path.startswith(f"repos/{oi.REPO}/issues?state=open"):
            return list(self.issues.values())
        raise AssertionError(path)

    def comment(self, number, body, op="comment"):
        self.posted.append(("comment", number, body))
        return f"https://x/issues/{number}#c{len(self.posted)}"

    def post(self, kind, title, body, part):
        self.posted.append(("issue", title, body))
        return "https://x/issues/999"


@pytest.fixture
def hub(tmp_path, monkeypatch):
    h = Hub()
    monkeypatch.setenv("OWNER_ITEMS", str(tmp_path / "owner-items.jsonl"))
    monkeypatch.setattr(oi, "api", h.api)
    monkeypatch.setattr(oi, "comment", h.comment)
    monkeypatch.setattr(oi, "post", h.post)
    monkeypatch.setattr(oi, "landed", lambda sha: sha == "abc123")
    return h


def run(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["owner_inbox.py", *args])
    oi.main()


def body(tmp_path, text="what was done; where to see it; nothing still open"):
    f = tmp_path / "b.md"
    f.write_text(text)
    return str(f)


def add(monkeypatch, issue=108, cid=1, text="the boat", state=None):
    run(monkeypatch, "--item-add", str(issue), "--comment-id", str(cid), "--item", text,
        *(["--state", state] if state else []))


def test_item_add_and_items(hub, monkeypatch, capsys):
    hub.comments[108].append({"id": 1, "user": {"login": OWNER}, "body": "b", "created_at": "2026-11-30T15:06:55Z"})
    add(monkeypatch)
    add(monkeypatch, text="the hide", state="doing")
    rows = oi.load()
    assert [(r["k"], r["state"], r["date"]) for r in rows] == [(1, "open", "2026-11-30"), (2, "doing", "2026-11-30")]
    capsys.readouterr()
    run(monkeypatch, "--items", "108")
    out = capsys.readouterr().out
    assert "#108 item 1 [open]: the boat" in out and "#108 item 2 [doing]: the hide" in out


def test_item_add_splits_the_comment_by_default(hub, monkeypatch):
    hub.comments[108].append({"id": 3, "user": {"login": OWNER}, "created_at": "2026-11-30T15:06:55Z",
                              "body": "# Places\n* The boat clipping\n* The hide at Hist-Deek Fen"})
    run(monkeypatch, "--item-add", "108", "--comment-id", "3")
    assert [r["item"] for r in oi.load()] == ["The boat clipping", "The hide at Hist-Deek Fen"]


def test_item_state_never_sets_done(hub, monkeypatch):
    add(monkeypatch)
    run(monkeypatch, "--item-state", "108", "--item", "1", "--state", "doing", "--note", "north side of the pier")
    assert oi.load()[0]["state"] == "doing" and oi.load()[0]["note"] == "north side of the pier"
    with pytest.raises(SystemExit):
        run(monkeypatch, "--item-state", "108", "--item", "1", "--state", "done")


def test_multi_point():
    assert oi.multi_point("- one\n- two")
    assert oi.multi_point("# Music\nx\n# Text\ny")
    assert oi.multi_point("a\n\nb\n\nc")
    assert not oi.multi_point("Yes, close this when done")


def test_ack_refuses_multi_point_without_items(hub, monkeypatch, tmp_path):
    hub.comments[108] = [{"id": 5, "user": {"login": BOT}, "body": f"ok {oi.ACK_MARK} {oi.AGENT_MARK}"},
                         {"id": 7, "user": {"login": OWNER}, "body": "* the boat\n* the hide"}]
    with pytest.raises(SystemExit, match="7"):
        run(monkeypatch, "--ack", "108", "--body-file", body(tmp_path))
    assert hub.posted == []
    add(monkeypatch, cid=7)
    run(monkeypatch, "--ack", "108", "--body-file", body(tmp_path))
    assert hub.posted[0][0] == "comment" and oi.ACK_MARK in hub.posted[0][2]
    assert any(r.get("kind") == "ack" for r in oi.load())


def test_ack_ignores_comments_before_the_last_ack(hub, monkeypatch, tmp_path):
    hub.comments[108] = [{"id": 7, "user": {"login": OWNER}, "body": "* a\n* b"},
                         {"id": 8, "user": {"login": BOT}, "body": f"ok {oi.ACK_MARK} {oi.AGENT_MARK}"},
                         {"id": 9, "user": {"login": OWNER}, "body": "one more thing"}]
    run(monkeypatch, "--ack", "108", "--body-file", body(tmp_path))
    assert len(hub.posted) == 1


def test_confirm_posts_on_the_issue_and_marks_done(hub, monkeypatch, tmp_path):
    add(monkeypatch)
    run(monkeypatch, "--confirm", "108", "--item", "1", "--commit", "abc123", "--body-file", body(tmp_path), "--guard-ok", "a test")
    kind, number, text = hub.posted[0]
    assert (kind, number) == ("comment", 108) and "the boat" in text and "abc123" in text
    r = oi.load()[0]
    assert r["state"] == "done" and r["commit"] == "abc123" and r["confirm"].endswith("#c1")


def test_confirm_refuses_unlanded_commit(hub, monkeypatch, tmp_path):
    add(monkeypatch)
    with pytest.raises(SystemExit, match="not on origin/main"):
        run(monkeypatch, "--confirm", "108", "--item", "1", "--commit", "nothere", "--body-file", body(tmp_path), "--guard-ok", "a test")
    assert hub.posted == [] and oi.load()[0]["state"] == "open"


def test_post_refuses_without_a_home_and_lists_owner_issues(hub, monkeypatch, tmp_path):
    with pytest.raises(SystemExit) as e:
        run(monkeypatch, "--post", "check", "--title", "T", "--body-file", body(tmp_path))
    msg = str(e.value)
    assert "#108 Major set" in msg and "#94 Art call" in msg and "#63" not in msg
    assert hub.posted == []


def test_post_on_comments_and_never_opens(hub, monkeypatch, tmp_path):
    run(monkeypatch, "--post", "check", "--title", "The sheet", "--body-file", body(tmp_path), "--on", "94")
    assert hub.posted == [("comment", 94, "**The sheet**\n\nwhat was done; where to see it; nothing still open")]


def test_post_new_topic_opens(hub, monkeypatch, tmp_path):
    run(monkeypatch, "--post", "call", "--title", "T", "--body-file", body(tmp_path), "--new-topic", "nothing covers it")
    assert hub.posted[0][0] == "issue"


def test_done_refused_while_items_open(hub, monkeypatch):
    add(monkeypatch)
    with pytest.raises(SystemExit, match="not done"):
        run(monkeypatch, "--done", "108", "--commit", "abc123")


def test_hook_reports_no_confirmation_owed(hub, monkeypatch, tmp_path, capsys):
    """Confirmation comes once, at the close (owner, 2026-12-11): a done item asks nothing of the hook."""
    monkeypatch.setattr(oi, "READ_MARK", tmp_path / "state" / "inbox-read")
    monkeypatch.setattr(oi, "owner_items", lambda since: [])
    monkeypatch.setattr(oi, "pending", lambda: [])
    add(monkeypatch, state="done")
    capsys.readouterr()
    oi.hook()
    assert capsys.readouterr().out == ""


def test_stop_check_lists_and_never_refuses(hub, monkeypatch, capsys):
    add(monkeypatch, text="the hide", state="doing")
    assert oi.stop_check() == 0
    assert "still doing: #108 item 1: the hide" in capsys.readouterr().out
    add(monkeypatch, text="the chest", state="done")
    assert oi.stop_check() == 0


def test_stop_check_puts_an_issue_waiting_only_for_its_closing_comment_first(hub, monkeypatch, capsys, tmp_path):
    """#132: on the play machine for a day, finished for eight, and he was never told."""
    status = tmp_path / "status.jsonl"
    monkeypatch.setenv("WORK_STATUS", str(status))
    add(monkeypatch, text="the hide", state="doing")
    up = {"item": "ask:i108-1:deployed", "state": "done"}
    status.write_text(json.dumps({"item": "ask:i108-1:landed", "state": "done"}) + "\n")
    oi.stop_check()
    assert "CONFIRM NOW" not in capsys.readouterr().out          # landed, not on the machine yet
    status.write_text(json.dumps(up) + "\n")
    oi.stop_check()
    assert capsys.readouterr().out.startswith("CONFIRM NOW: #108")
    status.write_text(json.dumps(up) + "\n" + json.dumps({**up, "state": "open"}) + "\n")
    oi.stop_check()
    assert "CONFIRM NOW" not in capsys.readouterr().out          # reopened since
    status.write_text(json.dumps(up) + "\n")
    add(monkeypatch, text="the chest", state="open")
    oi.stop_check()
    assert "CONFIRM NOW" not in capsys.readouterr().out          # another item of the issue is still in work


def test_seeded_ledger_is_well_formed():
    rows = [json.loads(line) for line in (oi.ROOT / "docs" / "owner-items.jsonl").read_text().splitlines() if line]
    seen = set()
    for r in rows:
        if r.get("kind", "item") != "item":
            continue
        assert r["state"] in oi.STATES and r["item"] and isinstance(r["issue"], int)
        assert (r["issue"], r["k"]) not in seen
        seen.add((r["issue"], r["k"]))


def test_item_state_records_a_landed_fix_a_merge_and_a_drop(hub, monkeypatch, capsys):
    """doing with --commit (landed only) is a fix waiting for its look; merged names the item it joins; dropped
    carries his words; neither merged nor dropped is left work for --stop-check."""
    for t in ("the doors", "the doors in thin air", "the spiral"):
        add(monkeypatch, text=t)
    run(monkeypatch, "--item-state", "108", "--item", "1", "--state", "doing", "--commit", "abc123")
    assert oi.load()[0]["commit"] == "abc123"
    with pytest.raises(SystemExit):
        run(monkeypatch, "--item-state", "108", "--item", "1", "--state", "doing", "--commit", "notlanded")
    with pytest.raises(SystemExit):
        run(monkeypatch, "--item-state", "108", "--item", "2", "--state", "merged", "--note", "same doors")
    with pytest.raises(SystemExit):
        run(monkeypatch, "--item-state", "108", "--item", "2", "--state", "merged", "--into", "2", "--note", "x")
    run(monkeypatch, "--item-state", "108", "--item", "2", "--state", "merged", "--into", "1", "--note", "same doors")
    with pytest.raises(SystemExit):
        run(monkeypatch, "--item-state", "108", "--item", "3", "--state", "dropped")
    run(monkeypatch, "--item-state", "108", "--item", "3", "--state", "dropped", "--note", "'not hung' (owner)")
    rows = oi.load()
    assert rows[1]["state"] == "merged" and rows[1]["into"] == 1 and rows[2]["state"] == "dropped"
    capsys.readouterr()
    oi.stop_check()
    out = capsys.readouterr().out
    assert "item 1" in out and "item 2" not in out and "item 3" not in out
