"""tools/game_units.py: distances printed and written as game units with their metres, 70 to a metre."""
import re
from pathlib import Path

from tools import game_units as G

ROOT = Path(__file__).resolve().parents[2]
# the walk and place tools an agent reads a distance from
READ_BY_AGENTS = ["tools/places/reach.py", "tools/places/look/playwalk.py", "tools/places/look/capture.py",
                  "tools/places/look/geom.py", "tools/places/look/verbs.py", "tools/places/check.py",
                  "tools/places/door_reach.py", "tools/places/footing.py", "tools/places/hands.py", "tools/places/site.py",
                  "tools/ingame/stand_check.py", "tools/ingame/fault_origin.py", "tools/ingame/wildlife.py",
                  "tools/ingame/walklist.py", "tools/ingame/faults.py", "tools/ingame/walkfilm.py"]


def test_a_distance_is_said_as_both():
    assert G.say(3186) == "3,186 units (45.5 m)"
    assert G.say(12) == "12 units (0.17 m)"
    assert G.say(-40, signed=True) == "-40 units (-0.57 m)"
    assert G.say(G.CELL_UNITS) == "4,096 units (58.5 m)"


def test_the_wildlife_finding_is_refused_with_its_conversion():
    """2026-12-10, F127: 3,186 units written as 3.2 km (it is 45 m)."""
    bad = G.lint("The game lists the nearest approach birds at 3,622 and 3,675 units; the patch laid them 3.2 km and more "
                 "from the arrival")
    assert any("3,675 units (52.5 m)" in b for b in bad)
    assert any("3.2 km" in b and "never in the head" in b for b in bad)
    assert G.lint("3,186 units (3.2 km) from the arrival") and "45.5 m" in G.lint("3,186 units (3.2 km)")[0]
    assert G.lint("the stand is 300 away from the door")


def test_a_clear_text_passes():
    for ok in ("the nearest bird is 3,186 units (45.5 m) from the arrival", "a cell is 4,096 units (58.5 m)",
               "still 15271 at 09:42, hour 9.7", "about 40 m by eye from the gate", "MN04 stage 20, 3 guards"):
        assert G.lint(ok) == [], ok


def test_no_agent_read_tool_prints_a_bare_units_figure_or_converts_by_hand():
    bare = re.compile(r":[+]?\.\d+f\} ?(u|units)\b|/ ?70(\.0)?:\.\d+f\} ?k?m\b|1 / 0\.01428")
    hits = [f"{f}:{i}: {ln.strip()[:100]}" for f in READ_BY_AGENTS
            for i, ln in enumerate((ROOT / f).read_text().splitlines(), 1) if bare.search(ln)]
    assert not hits, "print a distance with tools.game_units.say:\n" + "\n".join(hits)


def test_what_an_agent_records_is_linted():
    for f, mark in (("tools/ingame/walklist.py", 'refuse(f"{what} {doubt or \'\'}", "walklist")'),
                    ("tools/ingame/faults.py", 'refuse(f"{what} {doubt or \'\'}", "faults add")'),
                    ("tools/ingame/faults.py", 'refuse(text, "faults note")'),
                    ("tools/ingame/walkfilm.py", 'refuse(a.text, "walkfilm note")'),
                    ("tools/ingame/walkfilm.py", 'refuse(a.text, "walkfilm fault")')):
        assert mark in (ROOT / f).read_text(), (f, mark)
