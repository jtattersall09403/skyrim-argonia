"""The owner's start skips the whole-folder check only on a written key, and everything that writes into Data clears
it (no pwsh on the build VM: the script's text is read)."""
import pathlib
import re

GB = pathlib.Path(__file__).resolve().parents[2] / "infra" / "gpu-box"
STACK = (GB / "stack.ps1").read_text(encoding="utf-8")


def case(name):
    m = re.search(r"^  '?%s'? \{\n(.*?)^  \}\n" % re.escape(name), STACK, re.M | re.S)
    assert m, name
    return m.group(1)


def test_braces_balance():
    code = re.sub(r"'[^'\n]*'|#[^\n]*", "", STACK)
    assert code.count("{") == code.count("}")


def test_on_clears_first_and_writes_last():
    on = case("on")
    assert on.index("Clear-LayKey") < on.index("EnumerateFiles")
    assert on.rindex("laid-key") > on.index('Set-Content "$State\\world"')
    assert on.index("Get-LayKey") > on.index("mode-on")


def test_every_other_writer_of_data_clears_the_key():
    for c in ("off", "pandora", "nemesis"):
        assert "Clear-LayKey" in case(c), c
    play = STACK[STACK.index("'play-vanilla', 'play-modded', 'play-newworld'"):]
    assert re.search(r"\$Bench -or \$BenchScenes -or \$BenchWorld -or \$Shaders\) \{ Clear-LayKey", play)
    assert "laid-key" in (GB / "deploy.sh").read_text()
    lod = (GB / "lod.ps1").read_text(encoding="utf-8")
    assert lod.count("laid-key") >= 2 and "function Link-Into-Data" in lod


def test_skip_only_for_the_owners_newworld_start_with_equal_key():
    play = STACK[STACK.index("$playKey ="):]
    head = play[: play.index("\n      else {")]
    for flag in ("$Hand", "$Proof", "$Bench", "$BenchScenes", "$BenchWorld", "$Shaders"):
        assert flag in head
    assert "play-newworld" in head and "-eq (Get-Content" in head
    assert "& $PSCommandPath on" in play[: play.index("if ($Bench -and")]


def test_key_names_the_flags():
    fn = STACK[STACK.index("function Get-LayKey"):STACK.index("function Clear-LayKey")]
    assert "hand=" in fn and "proof=" in fn and "$World" in fn
