import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tooling"))
import dead_paths  # noqa: E402


def tree(tmp_path, files, allow=""):
    for rel, text in files.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    (tmp_path / "tooling").mkdir(exist_ok=True)
    (tmp_path / "tooling/dead_paths_allow.txt").write_text(allow)
    return dead_paths.dead(sorted(files), tmp_path)


def test_names_a_missing_path_in_a_comment_and_a_docstring(tmp_path):
    out = tree(tmp_path, {
        "tools/a.py": '"""See docs/gone.md."""\nx = "docs/not_a_comment.md"  # and docs/also_gone.md\n',
        "docs/here.md": "kept",
    })
    assert out == ["tools/a.py: docs/also_gone.md", "tools/a.py: docs/gone.md"]


def test_a_present_path_a_glob_and_a_dotted_name_are_fine(tmp_path):
    assert tree(tmp_path, {"docs/here.md": "x", "tools/a.py": "# docs/here.md, tools/*.py, tools/mod.func\n"}) == []


def test_docs_are_read_whole_but_history_is_not(tmp_path):
    out = tree(tmp_path, {"docs/x.md": "see docs/gone.md", "docs/archive/y.md": "see docs/gone.md",
                          "docs/research/z.md": "see docs/gone.md"})
    assert out == ["docs/x.md: docs/gone.md"]


def test_the_allow_list_by_path_and_by_file(tmp_path):
    files = {"tools/a.py": "# docs/g.md and out/x\n# plugin/refs/\n", "tools/b.py": "# docs/g.md\n"}
    assert tree(tmp_path, files, "plugin/refs/\ntools/a.py::docs/g.md\n") == ["tools/b.py: docs/g.md"]


def test_the_repo_has_no_dead_paths():
    assert dead_paths.dead(dead_paths.files_of(False)) == []


def test_no_two_test_files_share_a_name():
    """The deploy check collects both test folders in one run, and pytest takes two files of one name for one module:
    on 2026-12-26 it stopped at the second test_tick_readings.py and ran no slow test at all."""
    from collections import Counter
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    n = Counter(f.name for d in ("tooling/tests", "tools/tests") for f in (root / d).glob("test_*.py"))
    assert [k for k, v in n.items() if v > 1] == []
