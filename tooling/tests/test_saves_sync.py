"""The saves push runs every five minutes beside the game (infra/gpu-box/saves-sync.ps1): with no save changed it ends
before anything is loaded or listed, and it never loads the AWSPowerShell module (42 processor seconds)."""
import re
from pathlib import Path

BOX = Path(__file__).resolve().parents[2] / "infra" / "gpu-box"
SYNC = (BOX / "saves-sync.ps1").read_text()
CODE = "\n".join(ln for ln in SYNC.splitlines() if not ln.lstrip().startswith("#"))


def test_a_push_with_no_save_changed_ends_before_it_loads_or_lists_anything():
    stop = CODE.index("-eq $sig) { exit 0 }")
    for costly in ("Add-Type", "LoadFrom", "ListObjectsV2", "stream-activity.ps1", "ReadLines"):
        assert stop < CODE.index(costly), costly
    assert "LastWriteTimeUtc.Ticks" in CODE[:stop] and "$($_.Length)" in CODE[:stop]   # name, time and size
    assert "-not $SeedBefore -and -not $Deliberate" in CODE[:stop]                      # an asked-for push always runs


def test_the_module_and_its_cmdlets_are_never_loaded():
    assert not re.search(r"Import-Module|(Get|Read|Write)-S3Object", CODE)


def test_the_mark_is_written_only_after_the_whole_push():
    marks = [m.start() for m in re.finditer(r"WriteAllText\(\$Synced", CODE)]
    assert len(marks) == 2 and marks[1] > CODE.rindex("$xfer.Upload(")
    assert marks[0] > CODE.index("WriteAllLines(\"$AgentList.new\"")     # an agent's files listed first


def test_the_agents_list_holds_each_standing_file_once():
    assert "Add-Content $AgentList" not in CODE and "$live.Contains($l)" in CODE


def test_every_push_of_the_mods_carries_the_script():
    assert re.search(r'for f in \([^)]*"saves-sync\.ps1"\):', (BOX / "stack.py").read_text())
