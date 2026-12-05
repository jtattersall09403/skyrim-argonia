"""A landing builds a place only for a change of a file its build reads: a draft-check row's ratchet (`*_owed.json[l]`),
the promise list, the time log never make it build (a tools lane adding a row, a quest lane touching promises)."""
import subprocess

from tools.places import landing


def test_only_built_files_make_a_place_changed(tmp_path):
    def g(*a):
        subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True,
                       env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                            "GIT_COMMITTER_EMAIL": "t@t", "PATH": "/usr/bin:/bin", "HOME": str(tmp_path)})
    g("init", "-q", "-b", "main")
    pl = tmp_path / "newworld/places"
    for pid in ("a", "b", "c"):
        (pl / pid).mkdir(parents=True)
        (pl / pid / "place.json").write_text("{}")
    g("add", "-A"); g("commit", "-qm", "base"); g("branch", "base")
    (pl / "a" / "torchbugs_owed.json").write_text("[]")
    (pl / "a" / "edges_owed.jsonl").write_text("")
    (pl / "b" / "promises.jsonl").write_text("{}\n")
    (pl / "b" / "timelog.jsonl").write_text("{}\n")
    (pl / "c" / "paths.jsonl").write_text("{}\n")
    g("add", "-A"); g("commit", "-qm", "lane")
    assert landing.changed_places(tmp_path, "base") == {"c"}
