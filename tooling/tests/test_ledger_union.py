"""Append-only ledgers merge by union: two sides appending rows to one never conflict, in a merge or a cherry-pick."""
import os
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
LEDGERS = ["docs/owner-rulings.md", "docs/rulings-index.jsonl", "newworld/places/rulings.jsonl", "docs/owner-items.jsonl",
           "newworld/places/p1/timelog.jsonl"]


def g(env, cwd, *a):
    return subprocess.run(["git", "-C", str(cwd), *a], check=True, capture_output=True, text=True, env=env).stdout


@pytest.mark.parametrize("ledger", LEDGERS)
def test_both_sides_rows_are_kept_by_a_cherry_pick(tmp_path, ledger):
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
    g(env, tmp_path, "init", "-q", "-b", "main")
    (tmp_path / ".gitattributes").write_text((REPO / ".gitattributes").read_text())
    f = tmp_path / ledger
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("row 1\n")
    g(env, tmp_path, "add", "-A"); g(env, tmp_path, "commit", "-qm", "base")
    g(env, tmp_path, "checkout", "-qb", "lane")
    f.write_text("row 1\nlane row\n"); g(env, tmp_path, "commit", "-qam", "lane")
    g(env, tmp_path, "checkout", "-q", "main")
    f.write_text("row 1\nmain row\n"); g(env, tmp_path, "commit", "-qam", "main")
    g(env, tmp_path, "cherry-pick", "lane")
    assert set(f.read_text().splitlines()) == {"row 1", "main row", "lane row"}
