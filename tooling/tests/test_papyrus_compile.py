"""Every script under papyrus/ compiles, and a broken one fails with its line (tooling/papyrus_compile.py).

Skipped where the compiler or the game's script sources are not in place (only the build machine has them)."""
from pathlib import Path

import pytest

from tooling import papyrus_compile as pc

REPO = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.skipif(bool(pc.ready()), reason=pc.ready() or "ready")


def test_our_scripts_compile():
    rc, msg = pc.compile_dirs([REPO / "papyrus"])
    assert rc == 0, msg


def test_a_broken_script_fails_with_its_line(tmp_path):
    src = (REPO / "papyrus" / "ARG_LineEffects.psc").read_text().replace("ARG_Effects.Run(", "ARG_Effects.Runn(", 1)
    (tmp_path / "ARG_LineEffects.psc").write_text(src)
    (tmp_path / "ARG_Effects.psc").write_text((REPO / "papyrus" / "ARG_Effects.psc").read_text())
    (tmp_path / "ARG_AliasEffects.psc").write_text((REPO / "papyrus" / "ARG_AliasEffects.psc").read_text())   # a timer's Arm
    rc, msg = pc.compile_dirs([tmp_path])
    assert rc == 1
    assert "ARG_LineEffects.psc (17," in msg
