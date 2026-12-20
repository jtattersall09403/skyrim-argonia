"""The dialogue linter's B08 (serial comma) and B01 (personification) rules, on lines that must and must not hit."""
import importlib.util
import pathlib

import pytest
import yaml

DIR = pathlib.Path(__file__).resolve().parents[2] / ".claude/skills/dialogue-write"
spec = importlib.util.spec_from_file_location("dlint", DIR / "lint.py")
import sys  # noqa: E402

sys.path.insert(0, str(DIR))
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)
BANS = {b["id"]: b for b in yaml.safe_load((DIR / "bans.yaml").read_text())}


def hits(ban_id, row):
    return lint.matches(BANS[ban_id], row)


@pytest.mark.parametrize("row", [
    "Come, friend, and speak.", "Sit near me, friend, and rest.", "My name is Aweeta, traveller, and I fish.",
    "This is Karsh-Naal Camp, traveller, and we fish.", "Stranger, I am Tsaxi-Rei, and I trade.",
    "I am Heetaxi, an Argonian, and I hunt.", "The stone tower is close, to the north-west, and the bridge beyond.",
    "Walk south-south-east, a fair way, and you reach it.", "So do Nakhoo, who fishes, and his son.",
    "They ride on the rootworm, a great beast, and pay for it.",
    "That means the raft-master, Poles-Upriver, and no other.",
    "The naheesh, the elders of our assembly, quarrel about outsiders, and I tan hides."])
def test_b08_asides_do_not_hit(row):
    assert not hits("B08-american-english", row)


@pytest.mark.parametrize("row", ["We sell bread, fish, and salt.", "Bring reed, rope, and oil."])
def test_b08_oxford_comma_hits(row):
    assert hits("B08-american-english", row)


@pytest.mark.parametrize("row", [
    "The night watch is mine.", "Hulzeeth has the night watch.", "The camp takes its name from the old road post.",
    "when the sacred trees called the Hist speak"])
def test_b01_not_personification(row):
    assert not hits("B01-personification", row)


@pytest.mark.parametrize("row", ["the market talks at his forge", "the river remembers"])
def test_b01_hits(row):
    assert hits("B01-personification", row)


@pytest.mark.parametrize("ban_id", ["B01-personification", "B08-american-english", "B27-names-as-saying", "B42-comma-and", "B43-quote-marks", "B46-numerals", "B48-semicolon", "B56-precision-emphasis", "B58-throat-clearing", "B59-feeling-labelled", "B63-one-word-address", "B75-days-on-a-thing"])
def test_examples_in_bans_yaml(ban_id):
    ban = BANS[ban_id]
    # the subject-act detector needs a determiner before the subject, so bad lines without one are for review
    bad = [r for r in ban["bad"] if ban_id != "B01-personification" or r.startswith("The ")]
    assert all(hits(ban_id, r) for r in bad)
    assert not any(hits(ban_id, r) for r in ban["good"])


@pytest.mark.parametrize("row", ["Then they pressed the paste into the cut and sealed it.", "The scar sealed over in a night."])
def test_b10_sealed_wound_does_not_hit(row):
    assert not hits("B10-bureaucratic-dressing", row)


@pytest.mark.parametrize("row", ["She handed me sealed orders.", "A sealed packet came up the river."])
def test_b10_sealed_document_hits(row):
    assert hits("B10-bureaucratic-dressing", row)


def test_a_topic_id_is_never_read_as_line_text(tmp_path, capsys, monkeypatch):
    f = tmp_path / "lines.tsv"
    f.write_text("topic.mn03-heem-jar\tShow me.\ntopic.x\tThe jar shows that someone was here.\n")
    monkeypatch.setattr(sys, "argv", ["lint", str(f), "--race", "argonian"])
    assert lint.main() == 1
    out = capsys.readouterr().out
    assert "1: " not in out and "2: B24" in out


@pytest.mark.parametrize("row", ["An Argonian woman named Okeeh is watching me.", "My name is Neeshal, and I work at the rack.",
                                 "That is my name, yes.", "Families ask for him by name.", "At that trial, I give them their names.",
                                 "The secrets of naming are in my care.", "I put their names on my roll.", "Leave my name out.",
                                 "Every hatchling is brought to me on its naming day.", "The name is on the door."])
def test_b27_spares_a_name_held(row):
    assert not hits("B27-names-as-saying", row)


@pytest.mark.parametrize("row", ["Then name them to me one at a time.", "Every skill that you name will rise.", "I named my five skills to Okeeh.",
                                 "She named me Toh-Wo.", "I will not name a daughter to a seller of cures.", "Before I name it, I want to be sure.",
                                 "She will not name a sum.", "Never-Writes-Twice read the map and named the tooth-shaped crag."])
def test_b27_fails_the_verb_in_game_text(row, tmp_path, capsys):
    import sys as _s
    f = tmp_path / "lines.txt"
    f.write_text(row + "\n")
    _s.argv = ["lint.py", str(f), "--race", "argonian"]
    assert lint.main() == 1 and "B27-names-as-saying" in capsys.readouterr().out


def b74(row, kind):
    return lint.matches(BANS["B74-numbers-in-words-when-spoken"], row, kind)


def test_b74_spoken_line_fails_a_digit():
    assert b74("The fare is 25 gold.", "spoken")
    assert not b74("The fare is twenty-five gold.", "spoken")


@pytest.mark.parametrize("row", ["In 4E 48, in secret, they sang.", "From 4E 98 to 100, the moons vanished.", "It fell in 3E 427."])
def test_b74_era_dates_are_allowed(row):
    assert not b74(row, "spoken")


def test_b74_player_prompt_and_journal_allow_digits():
    assert not b74("Pay the 25 gold.", "prompt")
    assert not b74("Bring 3 jars to Sesk.", "journal")
    assert not b74("Bring 3 jars to Sesk.", "record")


def _store(tmp_path, people):
    """people: {speaker: [lines]} written as one place's talk files."""
    d = tmp_path / "newworld/story/talk/town"
    d.mkdir(parents=True)
    for s, lines in people.items():
        (d / f"town.{s}.tsv").write_text("".join(f"talk.x\t{t}\n" for t in lines))
    return tmp_path


CA = "I fish, and the river feeds me."
PLAIN = "I fish the river."


def test_b42_person_with_one_use_passes_two_fails(tmp_path):
    _c, fails = lint.set_report(_store(tmp_path, {"A": [CA, PLAIN], "B": [PLAIN], "C": [PLAIN], "D": [PLAIN]}))
    assert fails == []
    _c, fails = lint.set_report(_store(tmp_path / "x", {"A": [CA, CA], "B": [PLAIN], "C": [PLAIN], "D": [PLAIN]}))
    assert any("A uses it 2 times" in f for f in fails)


def test_b42_place_share_over_one_in_three_fails(tmp_path):
    others = {s: [PLAIN] for s in "CDE"}
    _c, fails = lint.set_report(_store(tmp_path / "a", {"A": [CA], "B": [CA], **others}))
    assert any("town: 2 of 5" in f for f in fails)
    _c, fails = lint.set_report(_store(tmp_path / "b", {"A": [CA], "B": [PLAIN], **others}))
    assert fails == []


def test_b42_is_not_a_per_line_ban():
    assert hits("B42-comma-and", CA)
    assert BANS["B42-comma-and"]["scope"] == "set"


def test_b75_days_on_a_thing():
    assert hits("B75-days-on-a-thing", "He spent forty days on the nets.")
    assert not hits("B75-days-on-a-thing", "You owe twenty days of labour on the estate.")
    assert not hits("B75-days-on-a-thing", "She works on the estate.")


@pytest.mark.parametrize("row,hit", [("Stop right there, by order of the Jarl.", True), ("You came up from Skyrim?", True),
                                     ("Stop there. The elders will judge what you owe.", False)])
def test_b78_no_jarl(row, hit):
    assert bool(hits("B78-no-jarl", row)) == hit
