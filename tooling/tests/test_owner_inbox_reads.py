"""The inbox's reads of GitHub: free where nothing changed, silent once the hour is spent, a failure never his words."""
import json
import sys
import time
import types
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import owner_inbox as oi  # noqa: E402
import tick_readings as T  # noqa: E402


def _gh(monkeypatch, tmp_path, answers):
    asked = []
    monkeypatch.setattr(oi, "GITHUB", tmp_path / "github")

    def run(argv, **kw):
        asked.append(argv)
        code, head, body = answers(argv)
        return types.SimpleNamespace(returncode=0 if code == 200 else 1, stderr="" if code in (200, 304) else body,
                                     stdout=f"HTTP/2.0 {code} X\r\n{head}\r\n\r\n{body}")
    monkeypatch.setattr(oi.subprocess, "run", run)
    return asked


def test_an_unchanged_page_is_asked_for_by_its_tag_and_read_from_the_copy(monkeypatch, tmp_path):
    asked = _gh(monkeypatch, tmp_path, lambda a: (304, "", "") if any("If-None-Match: W/abc" in x for x in a)
                else (200, "Etag: W/abc", json.dumps([{"n": 1}])))
    assert oi.api("repos/x/issues?per_page=100", paginate=True) == [{"n": 1}] == oi.api("repos/x/issues?per_page=100", paginate=True)
    assert len(asked) == 2 and "If-None-Match: W/abc" in asked[1]


def test_every_page_is_read(monkeypatch, tmp_path):
    _gh(monkeypatch, tmp_path, lambda a: (200, "", json.dumps([3] if a[2].endswith("&page=2") else [1, 2])))
    assert oi.api("repos/x/issues?per_page=2", paginate=True) == [1, 2, 3]


def test_a_spent_hour_is_not_asked_again_before_its_reset(monkeypatch, tmp_path):
    asked = _gh(monkeypatch, tmp_path, lambda a: (403, f"X-RateLimit-Remaining: 0\r\nX-RateLimit-Reset: {time.time() + 900:.0f}",
                                                  "API rate limit exceeded"))
    for _ in range(3):
        with pytest.raises(SystemExit, match="could not read GitHub"):
            oi.api("repos/x/issues")
    assert len(asked) == 1


def test_the_hook_reads_nothing_where_no_lead_has_read_the_inbox(monkeypatch, tmp_path):
    asked = _gh(monkeypatch, tmp_path, lambda a: (200, "", "[]"))
    monkeypatch.setattr(oi, "READ_MARK", tmp_path / "state" / "inbox-read")
    oi.hook()
    assert not asked


def test_the_watch_says_only_what_no_reply_of_ours_follows(monkeypatch, tmp_path, capsys):
    def c(n, at, body):
        return {"issue_url": f"x/{n}", "created_at": at, "body": body, "user": {"login": oi.OWNER}, "html_url": f"u{n}{at}"}
    said = [c(1, "2999-01-01T01:00:00Z", "first"), c(1, "2999-01-01T02:00:00Z", oi.AGENT_MARK), c(2, "2999-01-01T03:00:00Z", "second")]
    monkeypatch.setattr(oi, "api", lambda path, **k: said if "/comments" in path else [] if "?" in path
                        else {"title": "t", "labels": [], "user": {"login": oi.OWNER}})
    oi.watch(every=None)
    out = capsys.readouterr().out
    assert "second" in out and "first" not in out


def test_an_inbox_that_cannot_be_read_is_never_called_his_words(monkeypatch):
    monkeypatch.setattr(T, "run", lambda argv, **k: (1, "could not read GitHub: spent") if "--unread" in argv else (0, "items"))
    lines, owed, _ = T.duty_inbox()
    assert "could not read" in lines[0] and "could not be read" in owed[0] and not any("the owner wrote" in x for x in owed)
