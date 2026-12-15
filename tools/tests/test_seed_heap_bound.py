"""The quests seed stays inside its heap bound (2026-12-15, #128 item 58): a world is looked up by key, never by
enumerating every world of every plugin, and an unbounded rerun is booked as its own admission kind so it never sets the
bounded run's charge."""
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / "ArgoniaPlugin"


def test_world_override_looks_up_one_world():
    src = (PLUGIN / "Overrides.cs").read_text()
    assert "Survey.WorldWinner(mods, wk)" in src
    assert "Winners<IWorldspaceGetter>" not in src


def test_unbounded_rerun_is_its_own_kind():
    sh = (PLUGIN / "plugin.sh").read_text()
    assert '${UNBOUND:+ unbounded}' in sh
    assert 'UNBOUND=1 run "" "$@"' in sh
