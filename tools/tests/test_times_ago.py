"""No line, journal entry or note dates a thing from now (owner-bar, "People and talk"; ban B81)."""
import json
import pathlib
import re

import pytest
import yaml

from tools.argonia_world import times_ago

ROOT = pathlib.Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("text", [
    "Two of the Unbound were in Gideon's market a month ago.", "A man came down here last week.",
    "I struck you from my roll this morning.", "You said so yesterday.", "I saw him the other day.",
    "She came by a few nights back.", "It is three days since he left.", "I've waited here for two days.",
    "These last few days it has been slow.",
])
def test_timed_phrases_are_found(text):
    assert times_ago.hits(text)


@pytest.mark.parametrize("text", [
    "The Dres fell long ago.", "That was two generations ago.", "He left two hundred years ago.",
    "Come back in three days.", "The record of the last week of the siege lies there.", "He came recently.",
])
def test_history_and_the_future_are_left_alone(text):
    assert not times_ago.hits(text)


def test_the_ban_the_linter_runs_finds_the_same_phrases():
    bans = yaml.safe_load((ROOT / ".claude/skills/dialogue-write/bans.yaml").read_text())
    rx = re.compile(next(b for b in bans if b["id"].startswith("B81"))["detect"])
    for text in ("a month ago", "last night", "this morning", "yesterday"):
        assert rx.search(text)
    assert not rx.search("long ago")


def test_the_tree_is_clean_and_every_allowed_text_is_still_said():
    assert times_ago.faults() == []
    for row in json.loads((ROOT / times_ago.ALLOW).read_text())["allow"]:
        assert row["why"]
        said = list(times_ago.texts(ROOT / row["file"], times_ago.mode_of(row["file"])))
        assert any(row["text"] in t for t in said), f"stale row: {row['file']}: {row['text']}"
