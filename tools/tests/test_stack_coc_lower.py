"""The main menu's coc is typed in lower case: a capital is typed with Shift, and Shift with a letter can open a mod's
panel over the menu (Open Animation Replacer took `coc ANWOutpostM13M65`), so the coc never reaches the console."""
import re
from pathlib import Path

PS1 = Path(__file__).resolve().parents[2] / "infra" / "gpu-box" / "stack.ps1"


def test_coc_is_typed_lower_case():
    s = PS1.read_text()
    m = re.search(r'\$cmd = "coc ([^"]*)"', s)
    assert m, "stack.ps1 types no coc"
    assert m.group(1) == "$($Coc.ToLower())"
