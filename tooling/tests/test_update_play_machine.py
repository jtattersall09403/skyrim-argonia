"""tooling/update_play_machine.sh: the one command that puts what is ready on main onto the play machine."""
import subprocess
from pathlib import Path

SH = Path(__file__).resolve().parents[1] / "update_play_machine.sh"


def test_it_parses_and_its_help_says_the_order_in_plain_words():
    assert subprocess.run(["bash", "-n", str(SH)]).returncode == 0
    out = subprocess.run(["bash", str(SH), "--help"], capture_output=True, text=True).stdout
    for words in ("streaming", "build check", "mods", "world map", "far landscape", "changes nothing"):
        assert words in out
    for coined in ("seal", " lay ", "preflight"):
        assert coined not in out.lower()


def test_a_red_build_check_changes_nothing_on_the_machine():
    """The copy runs only after the build check passed: a failure ends the run before any machine step."""
    s = SH.read_text()
    check = s.index('places_deploy.sh" --preflight')
    assert s.index("finish 1", check) < s.index('stack.py" push') < s.index('bash "$gpu/places_deploy.sh" 2>&1')
