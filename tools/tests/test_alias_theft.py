"""The theft trigger (ARG_AliasEffects On 7) as Bethesda's TGRNTPlayer: OnItemAdded on the player's alias, the stat
Items Stolen risen since the quest started; never the tracked-stats event, which no vanilla alias script receives."""
import re
from pathlib import Path

PSC = (Path(__file__).resolve().parents[2] / "papyrus/ARG_AliasEffects.psc").read_text()


def _event(name: str) -> str:
    m = re.search(rf"^Event {name}\(.*?^EndEvent", PSC, re.S | re.M)
    assert m, name
    return m.group(0)


def test_theft_counts_stolen_at_start_and_runs_on_item_added():
    assert 'Stolen = Game.QueryStat("Items Stolen")' in _event("OnInit")
    added = _event("OnItemAdded")
    assert "On == 7" in added and 'Game.QueryStat("Items Stolen") > Stolen' in added and "ARG_Effects.Run" in added


def test_no_tracked_stats_registration():
    assert "RegisterForTrackedStatsEvent" not in PSC and "OnTrackedStatsEvent" not in PSC
