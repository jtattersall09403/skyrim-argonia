"""tooling/rulings_ledger.py: every line of every ruling source reaches a reader, and an agent's ledger has the list's own
words with a status a refresh never loses (owner, 2026-12-24: "read all of them again in full (all!)"; "something on
keeping track of them so they survive auto compactions")."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rulings_ledger as H  # noqa: E402

LIST = '''# Rulings

## 1. Every agent (1)

- **A-one** "Say it once."
  - 2026-12-01; docs/rulings-index.jsonl:1; owner, chat
  - holds the agent to: once.

## 2. Furnishing and dressing (2)

- **F-two** recorded as: "Goods rest on something."
  - 2026-12-02; docs/rulings-index.jsonl:2; owner, chat
  - holds the agent to: nothing in the air.
- **F-three** "No red boxes."
  - 2026-12-03; docs/rulings-index.jsonl:3; owner, chat
  - holds the agent to: plain stills.

## Likely being broken now

- [MEASURED] **furnishing**: F-two: a cup in the air (state/x.md).

## Read in full

- docs/owner-rulings.md 1-10
'''


def test_the_tracked_list_has_the_form():
    assert H.form(H.LIST.read_text(encoding="utf-8")) == []


def test_a_row_without_its_source_or_words_and_a_wrong_count_are_said():
    assert H.form(LIST) == []
    bad = " ".join(H.form(LIST.replace("  - 2026-12-02; docs/rulings-index.jsonl:2; owner, chat\n", "")
                          .replace('"No red boxes."', "no red boxes").replace("dressing (2)", "dressing (3)")
                          .replace("## Read in full", "## Read")))
    assert "F-two: no source line" in bad and "F-three: no words of his" in bad
    assert "2 rows" in bad and 'no section "Read in full"' in bad


def test_the_parts_hold_every_character_of_every_line():
    srcs = [("a.md", [(1, "x" * 4000), (2, ""), (3, "end")]), ("b.jsonl", [(n, f"row {n} " + "y" * 90) for n in range(1, 60)])]
    parts = H.cut(srcs, size=2000, wrap=700)
    back: dict = {}
    for text, _ in parts:
        for ln in text.splitlines():
            mark, _, said = ln.partition("|")
            back[mark.rstrip("+")] = back.get(mark.rstrip("+"), "") + said
    assert back == {f"{n}:{i}": ln for n, lines in srcs for i, ln in lines}
    assert all(len(ln) < 720 for text, _ in parts for ln in text.splitlines())


def test_a_part_not_read_to_its_last_line_is_not_covered(tmp_path):
    (tmp_path / "parts.tsv").write_text("part-01\t9\ta.md 1-2\npart-02\t9\ta.md 3-4\n")
    (tmp_path / "part-01.txt").write_text("a.md:1|x\na.md:2|y\n")
    (tmp_path / "part-02.txt").write_text("a.md:3|x\na.md:4|y\n")
    (tmp_path / "part-01.rows.md").write_text("none\nread to: a.md:2\n")
    (tmp_path / "part-02.rows.md").write_text("none\nread to: a.md:3\n")
    bad, said = H.covered(tmp_path)
    assert len(bad) == 1 and bad[0].startswith("part-02") and said == ["- a.md 1-2", "- a.md 3-4"]


def test_a_ledger_takes_his_words_and_a_second_take_keeps_what_was_settled(tmp_path):
    led = tmp_path / "lane.md"
    led.write_text("# Lane\n\nDone: x\n\n## Next\n\n- y\n")
    led.write_text(H.take(led, ["furnishing"], LIST))
    text = led.read_text()
    assert text.startswith("# Lane") and "## Next" in text and '"No red boxes."' in text and '"Say it once."' in text
    assert len(H.check(text, LIST)) == 3
    led.write_text(text.replace("  - status: owed", "  - status: met: read the stills"))
    assert H.check(led.read_text(), LIST) == []
    newer = LIST.replace('"No red boxes."', '"No red boxes at all."').replace(
        "## Likely", '- **F-four** "New."\n  - 2026-12-24; owner, chat\n  - holds the agent to: new.\n\n## Likely')
    assert any("F-four" in b for b in H.check(led.read_text(), newer))
    led.write_text(H.take(led, [], newer))
    assert sorted(b.split(":")[0] for b in H.check(led.read_text(), newer)) == ["F-four", "F-three"]
    assert led.read_text().count(H.HEADING) == 1 and "## Next" in led.read_text()


def test_an_unknown_section_is_refused_with_the_headings():
    with pytest.raises(SystemExit, match="Furnishing and dressing"):
        H.pick(LIST, ["banners"])


def test_a_place_lane_with_no_ledger_is_told_and_any_other_is_not(tmp_path, monkeypatch):
    monkeypatch.setattr(H, "STATE", tmp_path)
    monkeypatch.setattr(H, "LIST", tmp_path / "list.txt")
    (tmp_path / "list.txt").write_text(LIST)
    place = ["newworld/places/thorn/refs.jsonl"]
    assert "no state file" in H.lane_warning(place, "thorn-intake")
    assert H.lane_warning(["tooling/x.py"], "thorn-intake") == "" and H.lane_warning(place, "main") == ""
    led = tmp_path / "thorn-intake-dec24.md"
    led.write_text(H.take(led, ["2"], LIST))
    assert "3 rows to settle" in H.lane_warning(place, "thorn-intake")
    led.write_text(led.read_text().replace("status: owed", "status: met: looked"))
    assert H.lane_warning(place, "thorn-intake") == ""


def test_a_section_with_a_with_line_comes_with_the_kinds_of_agent_it_binds():
    goods = LIST.replace("## Likely", '''## 3. Music (1)

- **M-one** "Drums."
  - 2026-12-04; owner, chat
  - holds the agent to: drums.

## 4. Stock and goods (1)

With: 2

- **S-one** "Of use to the player."
  - 2026-12-05; owner, chat
  - holds the agent to: use.

## Likely''', 1)
    assert H.form(goods) == []
    assert [h for h, _ in H.pick(goods, ["furnishing"])][-1].startswith("4. Stock")
    assert not any("Stock" in h for h, _ in H.pick(goods, ["music"]))
