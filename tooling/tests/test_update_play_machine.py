"""tooling/update_play_machine.sh: the one command that puts what is ready on main onto the play machine."""
import subprocess
from pathlib import Path

SH = Path(__file__).resolve().parents[1] / "update_play_machine.sh"


def test_it_parses_and_its_help_says_the_order_in_plain_words():
    assert subprocess.run(["bash", "-n", str(SH)]).returncode == 0
    out = subprocess.run(["bash", str(SH), "--help"], capture_output=True, text=True).stdout
    for words in ("watching", "ready version", "mods", "world file and its map", "far landscape", "builds nothing"):
        assert words in out
    for coined in ("seal", " lay ", "preflight"):
        assert coined not in out.lower()


def test_it_copies_the_ready_version_whole():
    """No build of its own when a version is ready; the mods go before the places; nothing copies part of a batch."""
    s = SH.read_text()
    assert "--preflight" not in s and 'places_deploy.sh" --seal="$build"' in s
    assert s.index("stack.py push") < s.index('--seal="$build" 2>&1')
    assert "walk_queue" not in s


def test_it_copies_the_commit_it_pinned_and_never_writes_the_world_file():
    """2026-12-10: the update's map step wrote the map into the world file after the checks read it, a patch run rewrote
    it beside the update, and the places' copy refused after the world file had gone; a landing during its pass moved
    the tip it compared against. Now: the commit pinned at the start is checked and copied; the world file is sent as
    the checks read it, found whole under the world's lock first, and nothing writes it here."""
    s = SH.read_text()
    assert "map-only" not in s and "nwmap apply" not in s
    assert "READY_PIN=$tip" in s
    i = s.index('--world read --gb 0')
    assert s.index("seal_whole.py", i) < s.index("lod.sh\" send", i) < s.index('--seal="$build" 2>&1')


def test_what_the_checks_owe_is_said_first_and_never_stops_it():
    """Owner, 2026-12-08: "no tool refuses an update". A lesson, a unit test or a map marker owed is a loud line."""
    s = SH.read_text()
    f = s[s.index("finish() {"):s.index("exit \"$1\"; }")]
    assert f.index("OWED") < f.index('"${summary[@]}"')
    assert '.get("owed", [])' in s
