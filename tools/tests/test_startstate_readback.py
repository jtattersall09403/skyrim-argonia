"""A start state is used only once it reads back whole (2026-12-09: `setstage ARG_MN02 90` was cut by a mod window
taking the typing; MN02 stayed at 0 and a wrong message at MN04 25 was read as a quest fault)."""
import json

from tools.questform import startstate as S

LINES = ["setstage ARG_MN01 90", "setstage ARG_MN02 90", "player.modav OneHanded 5", "player.additem a 2"]


def _world(tmp_path, drop_first_time: set):
    """A fake hand.sh: console lines take unless dropped the first time; state calls write a still and its state."""
    game = {"stages": {"ARG_MN01": 0, "ARG_MN02": 0}, "items": {"0000000A": 0}, "avs": {"OneHanded": 15}}
    typed = []

    def run(cmd):
        label, args = cmd[1], cmd[2:]
        if args[0] == "-Console":
            ln = args[1]
            typed.append(ln)
            if ln in drop_first_time and typed.count(ln) == 1:
                return ""
            if m := S.SET.match(ln):
                game["stages"][m[1]] = int(m[2])
            elif m := S.ADD.match(ln):
                game["items"]["0000000A"] += int(m[2])
            elif m := S.MOD.match(ln):
                game["avs"][m[1]] += int(m[2])
            return ""
        still = tmp_path / f"{label}.jpg"
        still.with_suffix(".json").write_text(json.dumps({"state": json.loads(json.dumps(game))}))
        return f"{still}\n"
    return run, typed


def test_a_line_cut_once_is_typed_again_and_the_state_reads_back_whole(tmp_path):
    run, typed = _world(tmp_path, {"setstage ARG_MN02 90"})
    assert S.apply(LINES, run) == []
    assert typed.count("setstage ARG_MN02 90") == 2


def test_a_line_that_never_takes_is_named(tmp_path):
    run, _ = _world(tmp_path, set())
    bad_run, typed = _world(tmp_path, set())

    def never(cmd):   # the MN02 line never reaches the game
        if cmd[2:3] == ["-Console"] and cmd[3] == "setstage ARG_MN02 90":
            typed.append(cmd[3])
            return ""
        return bad_run(cmd)
    assert S.apply(LINES, never) == ["setstage ARG_MN02 90"]


def test_what_each_line_sets_is_read_from_it():
    st, it, av = S.expected(LINES)
    assert st == {"ARG_MN01": 90, "ARG_MN02": 90} and it == {"0000000A": 2} and av == {"OneHanded": 5}
