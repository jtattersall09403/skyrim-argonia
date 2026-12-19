"""Argonia.esp's key reads the tool files its build reaches (tooling/argonia_seed_files.py): a file no reached type
names leaves the key; a file a reached type names, any non-C# file and the dispatch are keyed; a hidden way in keys all."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tooling"))
import argonia_seed_files as asf  # noqa: E402


def tree(tmp, **files):
    for n, s in files.items():
        (tmp / n).write_text(s)
    return {Path(p).name for p in _rel(tmp)}


def _rel(tmp):
    asf_root = asf.ROOT
    asf.ROOT = tmp.parent
    try:
        return asf.reached(tmp)
    finally:
        asf.ROOT = asf_root


def test_closure(tmp_path):
    t = tmp_path / "tool"
    t.mkdir()
    got = tree(t, **{"Fixup.cs": "static class Fixup { void R() { Helper.Go(); } }",
                     "Seq.cs": "static class Seq { }", "Program.cs": "class Program { void M() { Quests.Run(); } }",
                     "Helper.cs": "static class Helper { void Go() { Deep.X(); } }", "Deep.cs": "class Deep { }",
                     "Quests.cs": "class Quests { // Helper named in a comment\n string s = \"Deep\"; }",
                     "plugin.sh": "", "data.json": "{}"})
    assert got == {"Fixup.cs", "Seq.cs", "Program.cs", "Helper.cs", "Deep.cs", "plugin.sh", "data.json"}
    (t / "Quests.cs").write_text("static class Quests { public static void Y(this Deep d) { } }")
    assert "Quests.cs" in {Path(p).name for p in _rel(t)}   # an extension method: every file keyed


def test_real_tree_keeps_the_build_and_leaves_studies():
    got = {Path(p).name for p in asf.reached()}
    assert {"Fixup.cs", "Seq.cs", "Program.cs", "plugin.sh", "ArgoniaPlugin.csproj", "shutdown.json"} <= got
    assert "CaptiveStudy.cs" not in got and "SeedForms.cs" not in got
