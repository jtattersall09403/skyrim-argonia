"""The Atlas page's script parses. A second `const WS` (the worldspaces beside the water's scale) was a syntax error
that stopped the whole script: the page showed its shell, a dark map and nothing else. Also the page is a whole HTML
document (the artifact host wants <!DOCTYPE html> first, and utf-8 said)."""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

PAGE = Path(__file__).resolve().parents[1] / "newworld" / "map_page.html"


def test_the_pages_script_parses(tmp_path):
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")
    scripts = re.findall(r"<script>(.*?)</script>", PAGE.read_text(), re.S)
    assert scripts
    for i, s in enumerate(scripts):
        p = tmp_path / f"s{i}.js"
        p.write_text(s)
        r = subprocess.run([node, "--check", str(p)], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-600:]


def test_the_page_is_a_whole_document():
    head = PAGE.read_text()[:200]
    assert head.startswith("<!DOCTYPE html>") and 'charset="utf-8"' in head


def test_atlas_films_download_through_the_downloads_capability():
    from pathlib import Path
    page = (Path(__file__).resolve().parents[1] / "newworld" / "map_page.html").read_text()
    assert 'claude.use("downloads")' in page and "data-film=" in page and " download=" not in page
