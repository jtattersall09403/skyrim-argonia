"""Every plugin's YAML header (plugin/<plugin>/RecordData.yaml) reads as Spriggit's own round trip writes it: a value
quoted by hand where Spriggit writes it plain fails the round trip (`plugin.sh build`, `plugin.sh markers --check`) on
main. Measured 2026-12-15: Spriggit 0.41 wrote `Author: The Elder Scrolls Argonia` plain over a hand-quoted copy; a
value it must quote (one holding ': ' or starting with a YAML indicator) is quoted by it too."""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SPECIAL = re.compile(r"(: |\s#)|^[\s\-?:,\[\]{}#&*!|>'\"%@`]|\s$|^(true|false|null|~|yes|no|\d[\d.]*)$", re.I)


def needless_quotes(text: str) -> list[str]:
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^\s*(?:- )?[\w.]+: '([^']*)'$", line) or re.match(r'^\s*(?:- )?[\w.]+: "([^"\\]*)"$', line)
        if m and m.group(1) and not SPECIAL.search(m.group(1)):
            out.append(f"{n}: {line.strip()}")
    return out


def test_needless_quotes_found():
    assert needless_quotes("  Author: 'The Elder Scrolls Argonia'")
    assert not needless_quotes("  Author: The Elder Scrolls Argonia")
    assert not needless_quotes("  Author: 'Elder Souls: Argonia'")


def test_plugin_headers_as_spriggit_writes_them():
    bad = {p.relative_to(REPO).as_posix(): needless_quotes(p.read_text())
           for p in sorted((REPO / "plugin").glob("*/RecordData.yaml"))}
    assert not {k: v for k, v in bad.items() if v}, bad
