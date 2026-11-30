"""mods/texture-aliases.json: every alias names a file its row's staged record holds, so the stack's lay_aliases cannot
stop on a typo at stage time (infra/gpu-box/stack.py lay_aliases raises on a source the row lacks)."""
import json
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
STAGED = Path.home() / ".argonia/stack/staged"


def test_every_alias_source_is_staged():
    table = json.loads((REPO / "mods/texture-aliases.json").read_text())["aliases"]
    rows = {mod for mod, _src in table.values()}
    if not all((STAGED / f"{r}.files.json").exists() for r in rows):
        pytest.skip("no staged records on this machine")
    held = {r: {p.lower().replace("/", "\\") for p in json.loads((STAGED / f"{r}.files.json").read_text())} for r in rows}
    missing = [f"{dst} <- {mod}:{src}" for dst, (mod, src) in table.items() if src.lower() not in held[mod]]
    assert not missing, missing


def test_no_alias_points_at_itself_or_twice():
    table = json.loads((REPO / "mods/texture-aliases.json").read_text())["aliases"]
    assert all(dst.lower() != src.lower() for dst, (_m, src) in table.items())
    assert len({k.lower() for k in table}) == len(table)
