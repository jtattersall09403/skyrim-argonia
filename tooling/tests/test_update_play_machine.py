"""tooling/update_play_machine.sh: the one command that puts what is ready on main onto the play machine."""
import subprocess
from pathlib import Path

SH = Path(__file__).resolve().parents[1] / "update_play_machine.sh"


def test_it_parses_and_its_help_says_the_order_in_plain_words():
    assert subprocess.run(["bash", "-n", str(SH)]).returncode == 0
    out = subprocess.run(["bash", str(SH), "--help"], capture_output=True, text=True).stdout
    for words in ("watching", "ready version", "mods", "world map", "far landscape", "builds nothing"):
        assert words in out
    for coined in ("seal", " lay ", "preflight"):
        assert coined not in out.lower()


def test_it_copies_the_ready_version_and_never_a_walk_s_missing_change():
    """No build of its own when a version is ready; a walk needing a commit not in it stops before any copy."""
    s = SH.read_text()
    assert "--preflight" not in s and 'places_deploy.sh" --seal="$build"' in s
    assert s.index("merge-base --is-ancestor") < s.index('stack.py" push') < s.index('--seal="$build" 2>&1')
