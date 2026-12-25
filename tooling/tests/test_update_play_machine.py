"""tooling/update_play_machine.sh: the one command that puts what is ready on main onto the play machine."""
import subprocess
from pathlib import Path

SH = Path(__file__).resolve().parents[1] / "update_play_machine.sh"


def test_it_parses_and_its_help_says_the_order_in_plain_words():
    assert subprocess.run(["bash", "-n", str(SH)]).returncode == 0
    out = subprocess.run(["bash", str(SH), "--help"], capture_output=True, text=True).stdout
    for words in ("watching", "ready version", "mods", "world file and its map", "far landscape", "builds nothing"):
        assert words in out
    for coined in ("seal", " lay ", "preflight"):
        assert coined not in out.lower()


def test_it_copies_the_ready_version_whole():
    """No build of its own when a version is ready; the mods go before the places; nothing copies part of a batch."""
    s = SH.read_text()
    assert "--preflight" not in s and 'places_deploy.sh" --seal="$build"' in s
    assert s.index("stack.py push") < s.index('--seal="$build" 2>&1')
    assert "walk_queue" not in s


def test_it_copies_the_commit_it_pinned_and_never_writes_the_world_file():
    """2026-12-10: the update's map step wrote the map into the world file after the checks read it, a patch run rewrote
    it beside the update, and the places' copy refused after the world file had gone; a landing during its pass moved
    the tip it compared against. Now: the commit pinned at the start is checked and copied; the world file is sent as
    the checks read it, found whole under the world's lock first, and nothing writes it here."""
    s = SH.read_text()
    assert "map-only" not in s and "nwmap apply" not in s
    assert "READY_PIN=$tip" in s
    i = s.index('--world read --gb 0')
    assert s.index("seal_whole.py", i) < s.index("lod.sh\" send", i) < s.index('--seal="$build" 2>&1')


def test_what_the_checks_owe_is_said_first_and_never_stops_it():
    """Owner, 2026-12-08: "no tool refuses an update". A lesson, a unit test or a map marker owed is a loud line."""
    s = SH.read_text()
    f = s[s.index("finish() {"):s.index("exit \"$1\"; }")]
    assert f.index("OWED") < f.index('"${summary[@]}"')
    assert '.get("owed", [])' in s


def _git(*a):
    return subprocess.run(["git", "-C", str(SH.parents[1]), *a], capture_output=True, text=True).stdout


def _fast_dry(tmp_path, machine_key):
    """--fast --dry-run on a fixture state: the last update's mod list is this commit's, no ready version of it."""
    import os
    repo = SH.parents[1]
    tip = _git("rev-parse", "HEAD").strip()
    (tmp_path / "play-machine-deps.json").write_text(_git("show", f"{tip}:mods/dependencies.json"))
    key = subprocess.run(["python3", str(repo / "infra/gpu-box/skse_source.py"), "key", tip], capture_output=True,
                         text=True).stdout.strip()
    env = {**os.environ, "ARGONIA_MAIN": str(repo), "ARGONIA_STATE": str(tmp_path), "FAST_TIP": tip,
           "FAST_MACHINE_SKSE_KEY": key if machine_key else "0000", "FAST_MACHINE_STATE": "stopped"}
    r = subprocess.run(["bash", str(SH), "--fast", "--dry-run"], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def test_fast_dry_run_lists_the_fast_plan_and_no_proof(tmp_path):
    """Owner, chat, 2026-12-13: a fast update on his ask: no shared test, no proof, argonia-skse alone."""
    out = _fast_dry(tmp_path, machine_key=True)
    assert "argonia-skse alone fetched, staged and pushed" in out
    assert "Settings page (mcm/)" in out and "Proofs: none" in out
    assert "the places and plugins stay as they are" in out
    for full in ("Ready version", "World file", "would check", "main menu", "Far landscape"):
        assert full not in out


def test_fast_compiles_only_when_the_machine_build_is_of_another_source(tmp_path):
    out = _fast_dry(tmp_path, machine_key=True)
    assert "compile skipped" in out or "nothing compiled" in out
    other = _fast_dry(tmp_path, machine_key=False)
    assert "compiled once" in other or "nothing compiled" in other


def test_places_go_only_with_fast():
    r = subprocess.run(["bash", str(SH), "--places=helstrom", "--dry-run"], capture_output=True, text=True)
    assert r.returncode == 2 and "only with --fast" in r.stderr


def test_fast_places_runs_only_the_chosen_checks_and_never_marks_ready():
    """Owner, #126, 2026-12-14: a fast update carries the places he names with only the checks chosen for that work."""
    fp = (SH.parent / "fast_places.sh").read_text()
    assert "--checks \"$CHECKS\"" in fp and "doors,plugin,parity" in fp and "draft check" in fp
    assert "copyable.json" in fp and "ready.json" in fp   # read for the base set, never written
    assert "> \"$state/copyable.json\"" not in fp and "seal_make" not in fp   # no pruning of the base set
    s = SH.read_text()
    assert "PLACES_NO_PROOF=1" in s and "fast_places.sh" in s
    assert "SKIPPED for the places" in s


def test_fast_places_stops_on_an_unknown_place(tmp_path):
    import os
    env = {**os.environ, "ARGONIA_MAIN": str(SH.parents[1]), "ARGONIA_STATE": str(tmp_path)}
    r = subprocess.run(["bash", str(SH.parent / "fast_places.sh"), "x", "no-such-place", "--dry-run"],
                       capture_output=True, text=True, env=env)
    assert r.returncode == 1 and "no place no-such-place" in r.stderr


def test_a_fast_run_that_stops_puts_back_the_form_ids_it_gave(tmp_path):
    """Two updates of 2026-12-24 left a place's second id part behind and the next refused it."""
    import os
    fp = (SH.parent / "fast_places.sh").read_text()
    head = fp[fp.index("gen0=$(tree_generated)"):fp.index('[ -n "${places// }" ] || [ $quests = 1 ] ||')]
    assert fp.index("ids_back' EXIT") < fp.index("-m tools.places.plugin_places plan-owed")
    ids = "newworld/places/p/formids.json"
    env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", **{f"GIT_{w}_{k}": "t" for w in ("AUTHOR", "COMMITTER") for k in ("NAME", "EMAIL")}}

    def git(*a):
        subprocess.run(["git", *a], cwd=tmp_path, env=env, check=True, capture_output=True)
    (tmp_path / ids).parent.mkdir(parents=True)
    (tmp_path / "tooling").mkdir()
    (tmp_path / "tooling/level_main.py").write_bytes((SH.parent / "level_main.py").read_bytes())
    (tmp_path / ids).write_text('{"a": 1}')
    (tmp_path / "newworld/places/q").mkdir()
    (tmp_path / "newworld/places/q/formids.json").write_text("{}")
    git("init", "-q")
    git("add", "-A")
    git("commit", "-qm", "x")
    (tmp_path / "newworld/places/q/formids.json").write_text('{"another": 1}')      # there before the run: not its own
    body = f"cd {tmp_path}; . {SH.parents[1]}/infra/gpu-box/deploy_keys.sh; {head}\necho '{{}}' > {ids}; echo '{{\"a\": 1}}' > newworld/places/p/formids.1.json; exit 1"
    r = subprocess.run(["bash", "-uc", body], env=env, capture_output=True, text=True)
    assert r.returncode == 1 and r.stderr.count("set back") == 2, r.stdout + r.stderr
    assert (tmp_path / ids).read_text() == '{"a": 1}' and not (tmp_path / "newworld/places/p/formids.1.json").exists()
    assert (tmp_path / "newworld/places/q/formids.json").read_text() == '{"another": 1}'


def test_a_set_made_from_an_older_one_has_its_own_date():
    fp = (SH.parent / "fast_places.sh").read_text()
    assert fp.index('cp -a "$SEAL_DIR/$base" "$d.part"') < fp.index('touch "$d.part"') < fp.index('mv "$d.part"')


def test_fast_quests_build_with_frozen_ids_and_only_the_chosen_checks():
    """#126: --fast --quests: the seed with every form id kept, the set check, round trip and read-back alone."""
    fp = (SH.parent / "fast_places.sh").read_text()
    assert "FORMIDS_FROZEN=1 QUESTS_FAST=1" in fp and "ArgoniaQuests.esp" in fp
    pl = (SH.parents[1] / "tools/ArgoniaPlugin/plugin.sh").read_text()
    q = pl[pl.index("QUESTS_FAST=1 (the fast update"):]
    assert q.index("check --set") < q.index("seed-forms") < q.index("questform diff") < q.index("fast: seeded")
    # the other quest checks sit inside the branch the fast update skips, and the fast exit comes before any is read
    assert 'if [ -z "${QUESTS_FAST:-}" ]; then\n      many_row "$tmp/qc.txt" questcheck' in q
    assert q.index("fast: seeded") < q.index('"$py" -m tools.questform check out/questform-nw-read')
    assert q.index("fast: seeded") < q.index('many_rc "$tmp/qc.txt"')
    r = subprocess.run(["bash", str(SH), "--quests", "--dry-run"], capture_output=True, text=True)
    assert r.returncode == 2


def test_the_mods_are_recorded_as_sent_only_after_the_push():
    """2026-12-23: a run stopped during its downloads had already recorded two changed mods as on the machine, so the
    next run sent neither."""
    s = SH.read_text()
    i = s.index('"$state/play-machine-deps.json"   # only now')
    assert s.index("stack.py push --only argonia-skse") < i < s.index('tick "mods"')
    assert s.rindex("stack.py push)") < s.index('mv "$state/play-machine-deps.next"')
    assert s.count('dependencies.json" "$state/play-machine-deps.json"') == 1


def test_a_fast_update_reads_what_can_stop_it_before_it_builds():
    s = SH.read_text()
    assert s.index("/tooling/update_preflight.py") < s.index('/fast_places.sh" "$tip"')


def test_the_preflight_stops_on_a_full_disk_lost_ids_and_the_owner_watching():
    import sys
    sys.path.insert(0, str(SH.parent))
    import update_preflight as U
    gb = 1 << 30
    assert not U.mods_line([{"id": "bmv", "need": 36 * gb}], 12 * gb, 10 * gb)[0]
    assert U.mods_line([], gb, 10 * gb)[0]
    assert not U.ids_line(["newworld/places/gideon/formids.json"])[0] and U.ids_line([])[0]
    assert not U.machine_line("streaming")[0] and U.machine_line("stopped")[0]


def test_a_fast_update_stands_on_the_commit_it_took(tmp_path):
    """A landing during the run reaches neither its tree nor its set: the form ids go to main from a tree of their own."""
    import os
    s = (SH.parent / "fast_places.sh").read_text()
    u = SH.read_text()
    fast = u[u.index('if [ $fast = 1 ]; then\n  T=$SECONDS'):u.index("# 1b. the staged mods whole")]
    assert "tip=$(git rev-parse HEAD)" not in s + fast and fast.count("tip=") == 1      # read once, never again
    assert "export ARGONIA_COPY_COMMIT=$tip" in fast and fast.count("stack.py stage --ready") == 2 == fast.count("stack.py stage")
    fn = s[s.index("land_ids() {"):s.index("\nlanded=0")]
    env = {**os.environ, "HOME": str(tmp_path), "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    (tmp_path / ".argonia/wt").mkdir(parents=True)

    def sh(cmd, cwd):
        return subprocess.run(["bash", "-c", cmd], cwd=cwd, env=env, capture_output=True, text=True)
    sh("git init -q --bare o.git -b main && git clone -q o.git main && cd main && git checkout -q -b main; echo 1 > a; echo 1 > ids; git add -A;"
       "git commit -qm base; git push -q origin main; git clone -q ../o.git ../lane", tmp_path)
    main, lane = tmp_path / "main", tmp_path / "lane"
    tip = sh("git rev-parse HEAD", main).stdout.strip()
    sh("echo 2 > a; git commit -qam later; git push -q origin main", lane)
    sh("echo 2 > ids; echo 2 > ids.1", main)
    run = f"tip={tip}; places=p; {fn}\nland_ids ids ids.1; echo rc $?"
    assert "rc 0" in (got := sh(run, main)).stdout, got.stderr
    assert sh("git rev-parse HEAD", main).stdout.strip() == tip and (main / "a").read_text() == "1\n"
    assert sh("git show origin/main:a origin/main:ids origin/main:ids.1", main).stdout == "2\n2\n2\n"
    assert "rc 1" in (got := sh(run, main)).stdout and "another build gave form ids" in got.stderr
    assert not list((tmp_path / ".argonia/wt").iterdir())


def test_a_fast_update_stops_on_a_street_block_not_of_the_models_as_they_stand(tmp_path, monkeypatch):
    """2026-12-25: a kit's models made again under a fast update; 35 blocks left out with a note, the court at 21 frames a second."""
    import json
    import sys
    sys.path.insert(0, str(SH.parent))
    import update_preflight as U

    from tools.places import kit_blocks as K
    monkeypatch.setattr(U, "REPO", tmp_path)
    monkeypatch.setattr(K, "unseen", lambda rows: [])
    monkeypatch.setattr(K, "on_disk", lambda m: m != "gone.nif")
    said = []
    monkeypatch.setattr(K, "stale", lambda d, rows: list(said))
    d = tmp_path / "newworld/places/p"
    (d / "spaces/exterior").mkdir(parents=True)
    (d / "spaces/exterior/refs.jsonl").write_text('{"id": "p.1"}\n')
    (d / K.FILE).write_text(json.dumps({"blocks": [{"name": "0_0", "model": "a.nif"}]}))
    assert U.blocks_line(["p", "no-kit"])[0]
    said.append("street block 0_0 is stale: a model in it was made again after it")
    ok, text = U.blocks_line(["p"])
    assert not ok and "p: 1 (the first: street block 0_0 is stale" in text
    said.clear()
    (d / K.FILE).write_text(json.dumps({"blocks": [{"name": "0_0", "model": "gone.nif"}]}))
    assert not U.blocks_line(["p"])[0]
    fp = (SH.parent / "fast_places.sh").read_text()
    assert fp.index("tools.places refresh $places") < fp.index("update_preflight.py --blocks $places || stop") < fp.index('mv "$d.part"')
