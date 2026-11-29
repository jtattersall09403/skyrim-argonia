"""B14 to B17 and B19 in the dialogue linter: place-occupying hold, fighting a place, bare passive, bare sale."""
import importlib.util
import pathlib
import re

import yaml

SKILL = pathlib.Path(__file__).resolve().parents[2] / ".claude" / "skills" / "dialogue-write"
spec = importlib.util.spec_from_file_location("dialogue_lint", SKILL / "lint.py")
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)
BANS = {b["id"]: b for b in yaml.safe_load((SKILL / "bans.yaml").read_text())}


def rx(ban_id):
    return re.compile(lint.pattern(BANS[ban_id]))


CASES = {
    "B14-hold-place": (
        ["Unbound scouts hold the cave.", "The Collector's men held the old tower.", "They keep the vault.",
         "whose garrisons keep the old Imperial forts", "Legionaries kept the river crossing."],
        ["They hold the line.", "She held a grudge.", "They keep the peace.", "Keep the old coin."],
    ),
    "B19-im-to": (
        ["I'm to go to Vosh-Leera.", "Now i’m to wait.", "I am to go."],
        ["I should go to Vosh-Leera.", "Dralin told me that I should wait.", "Tim to go."],
    ),
    "B15-fight-place": (
        ["The player fights the yard and the hall.", "She kills the gate.", "You sneak past the camp."],
        ["The player fights the guards in the yard.", "He cleared the road of bandits."],
    ),
    "B16-passive-actor": (
        ["They are fought, or passed.", "The guard was killed by the player."],
        ["The player fights them.", "The ship was built in Lilmoth."],
    ),
    "B17-sold-bare": (
        ["The company sold the course of the best ship.", "He sold them.", "I would sell that."],
        ["He sold the privateers the ship's course for gold.", "She sells it at market for ten drakes."],
    ),
}


def test_flags_and_leaves():
    for ban_id, (flagged, clean) in CASES.items():
        r = rx(ban_id)
        assert not [s for s in flagged if not r.search(s)], (ban_id, "missed")
        assert not [s for s in clean if r.search(s)], (ban_id, "noisy")


def test_hold_place_has_a_cap_and_others_are_warn_or_hard():
    assert BANS["B14-hold-place"]["max_per_file"] == 2
    assert BANS["B16-passive-actor"]["severity"] == "warn"
    assert BANS["B17-sold-bare"]["severity"] == "warn"
    assert "severity" not in BANS["B15-fight-place"]


def test_im_to_warns_above_one_per_record(tmp_path, capsys, monkeypatch):
    assert BANS["B19-im-to"]["max_per_file"] == 1 and BANS["B19-im-to"]["severity"] == "warn"
    f = tmp_path / "journal.txt"
    f.write_text("I'm to go east.\nI was told to wait.\n")
    monkeypatch.setattr("sys.argv", ["lint.py", str(f), "--race", "imperial"])
    assert lint.main() == 0 and "B19" not in capsys.readouterr().out.split("review by hand")[0]
    f.write_text("I'm to go east.\nI'm to wait.\n")
    assert lint.main() == 0 and "warn B19-im-to: 2 in the file" in capsys.readouterr().out


def test_what_clause_and_colon_result():
    """B20 (a vague "what" clause for a nameable thing) and B21 (a colon handing a sentence to its own result)."""
    what, colon = rx("B20-what-clause"), rx("B21-colon-result")
    for s in ["They farm what grows.", "We eat what the river brings.", "The camp takes what it can.",
              "They live on what the marsh gives.", "My stock is whatever the boats bring in.",
              "Salvagers strip what is left."]:
        assert what.search(s), s
    for s in ["I know what you did.", "Tell me what you have seen.", "What do you want?",
              "They farm marsh rice and saltrice."]:
        assert not what.search(s), s
    for s in ["Activate the door: it opens.", "Pull the lever: the gate rises.", "Remember this: they do not forgive.",
              "It is a simple rule: you pay.", "Visitor, he is a nag: he reports every key I lose."]:
        assert colon.search(s), s
    for s in ["Activate the door and it opens.", "Pull the lever. The gate rises.",
              "Still to add: the roofless hall, the broken columns and the shrine.",
              "Two interiors, including: the cellar and the hall."]:
        assert not colon.search(s), s
    for ban in ("B20-what-clause", "B21-colon-result"):
        r = rx(ban)
        assert all(r.search(s) for s in BANS[ban]["bad"]) and not any(r.search(s) for s in BANS[ban]["good"]), ban


def test_a_menu_of_approaches_in_a_journal_is_flagged():
    r = rx("B22-approach-menu")
    b = BANS["B22-approach-menu"]
    assert all(r.search(s) for s in b["bad"]) and not any(r.search(s) for s in b["good"])
    assert r.search("I can sneak to the cage past the guards at the fire, or fight them first.")
    assert not r.search("The hide on the far bank is guarded; I need the note from it.")
    assert b["severity"] == "warn"


def test_one_mention_of_another_route_is_not_a_menu():
    r = rx("B22-approach-menu")
    for s in ["Ah-Zish spoke of an old adit into the lower galleries.",
              "Someone spoke of an old way in through the cellars.",
              "The captain said a trapdoor in the yard opens into the guardroom."]:
        assert not r.search(s), s
    assert r.search("I can go in by the trapdoor and sneak past, or fight my way through the gate.")
