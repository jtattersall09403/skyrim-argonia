"""Directions the Morrowind way: the brief's words for distance, the route's shape, and the lint ban on
counts (B13). Whether a told route is true is checked by the reviewing agent, never here."""
import re
from pathlib import Path

import yaml

from tools.argonia_world import talk_route as tr

SRC = ("talk_route: speaker 00AC8E:Black Marsh.esm (0, 0); waypoints: 0A1B2C:Black Marsh.esm the burnt-out house "
       "(500, 900); 0A1B2D:Black Marsh North.esp Lilmoth Dock (900, 900); legs: shore 400@45 | walk 190@0 | "
       "walk 135@315; target 082193:Black Marsh North.esp (1200, 600)")
BANS = Path(__file__).resolve().parents[2] / ".claude/skills/dialogue-write/bans.yaml"


def test_bands_follow_the_measured_length():
    assert [tr.band(m) for m in (30, 100, 400, 1500, 5000)] == ["near", "short", "fair", "long", "far"]


def test_brief_text_carries_no_count():
    assert tr.in_words("Walk north-east about 129 paces, and the fire is there.") == \
        "Walk north-east a short way, and the fire is there."
    assert tr.in_words("A gleamblossom grows about 40 m south of here.") == "A gleamblossom grows just south of here."
    assert not re.search(r"\d", tr.in_words("Follow the shore 900 m west, then 300 paces north."))


def test_shape_names_legs_anchors_and_bands():
    assert tr.shape(SRC) == ("3 legs (shore, walk, walk); distance fair, short, short; anchors: the burnt-out house, "
                             "Lilmoth Dock")


def test_lint_b13_matches_the_check():
    ban = next(b for b in yaml.safe_load(BANS.read_text()) if b["id"].startswith("B13"))
    for line, hit in [("three hundred paces east", True), ("about 129 paces", True), ("a few paces", True),
                      ("forty yards past the dock", True), ("up the steps to the temple", False),
                      ("two houses south", False), ("a short way north", False)]:
        assert bool(re.search(ban["detect"], line)) is hit, line
        assert bool(tr.COUNT.search(line)) is hit, line


def test_renames_need_no_retired_bmv_mapfix_file():
    """The BM&V plugin content is retired (58f7a55ca) and MapFix.cs with it; a route's names come from our world's
    name_place edits alone, so renames() never reads that file."""
    class W:
        def rows(self, kind):
            class E:
                kind = "name_place"
                description = "BM&V's 'Docks' named Soulrest"
            return [E()]
    assert tr.renames(W()) == {"Docks": "Soulrest"}
