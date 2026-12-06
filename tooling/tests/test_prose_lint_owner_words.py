"""B27 ("names" as a verb of saying) and B28 (process words in owner-facing text) in the prose linter."""
import importlib.util
import pathlib
import re

import pytest
import yaml

SKILL = pathlib.Path(__file__).resolve().parents[2] / ".claude" / "skills" / "dialogue-write"
spec = importlib.util.spec_from_file_location("dialogue_lint_owner", SKILL / "lint.py")
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)
BANS = {b["id"]: b for b in yaml.safe_load((SKILL / "bans.yaml").read_text())}


@pytest.mark.parametrize("ban", ["B27-names-as-saying", "B28-process-words"])
def test_bad_hit_good_pass(ban):
    rx = re.compile(lint.pattern(BANS[ban]))
    assert all(rx.search(r) for r in BANS[ban]["bad"])
    assert not any(rx.search(r) for r in BANS[ban]["good"])


@pytest.mark.parametrize("row", [
    "The note names the fault.", "The villain is named in scene two.", "Naming the antagonist is the hard part.",
    "It was named as the cause."])
def test_b27_hits(row):
    assert lint.matches(BANS["B27-names-as-saying"], row)


@pytest.mark.parametrize("row", [
    "Her name is Tsaxi-Rei.", "The names the tribes use differ.", "A boatman named Aweeta waits.",
    "The inn is named Hist's Rest.", "It is named after the river."])
def test_b27_clean(row):
    assert not lint.matches(BANS["B27-names-as-saying"], row)


def test_owner_text_warnings_cover_both():
    w = lint.owner_text_warnings("The post names the fault.\nIt landed before the deploy.")
    assert any("B27" in x for x in w) and sum("B28" in x for x in w) == 2


def test_b28_only_with_flag():
    assert BANS["B28-process-words"]["scope"] == "owner-facing"


def test_b28_build_means_game_files():
    w = lint.owner_text_warnings("The checked build is ready.")
    assert sum("B28" in x for x in w) == 1
    assert not any("B28" in x for x in lint.owner_text_warnings("The checked game files are ready."))
