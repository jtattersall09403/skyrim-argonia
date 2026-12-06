"""The page agents read before a change lists every place check, so it cannot fall behind the checks."""
from pathlib import Path

from tools.places.check import CHECKS

PAGE = Path(__file__).resolve().parents[2] / "docs/design/what-your-change-is-tested-on.md"


def test_every_place_check_is_on_the_page():
    s = PAGE.read_text()
    assert not [c for c in CHECKS if f"**{c}**" not in s]
