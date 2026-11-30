from pathlib import Path

from tools.places import outlink


def _tree(tmp: Path):
    main = tmp / "main"
    (main / ".git" / "worktrees" / "lane").mkdir(parents=True)
    (main / "out" / "places").mkdir(parents=True)
    wt = main / ".claude" / "worktrees" / "lane"
    wt.mkdir(parents=True)
    (wt / ".git").write_text(f"gitdir: {main}/.git/worktrees/lane\n")
    return main, wt


def test_worktree_without_out_is_linked_to_main(tmp_path):
    main, wt = _tree(tmp_path)
    out = outlink.ensure(wt)
    assert out.is_symlink() and out.resolve() == (main / "out").resolve()


def test_main_tree_and_existing_out_left_alone(tmp_path):
    main, wt = _tree(tmp_path)
    assert outlink.ensure(main) == main / "out" and not (main / "out").is_symlink()
    (wt / "out").mkdir()
    outlink.ensure(wt)
    assert not (wt / "out").is_symlink()


def test_no_main_out_no_link(tmp_path):
    main, wt = _tree(tmp_path)
    (main / "out" / "places").rmdir()
    (main / "out").rmdir()
    outlink.ensure(wt)
    assert not (wt / "out").exists() and not (wt / "out").is_symlink()
