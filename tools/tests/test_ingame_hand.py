"""tools/ingame: hand.sh passes one action with parameter names bare and values quoted for PowerShell, refuses while a
person is connected to the play machine, and brings back every still with the game's state line beside it and burnt
into a caption; state.py's caption and refusal; look.py's arguments, facing and refusal. The game answers below are
written in ArgoniaHandState's format (skse/ArgoniaHandState/core/handstate.h json())."""
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

from tools.ingame import look, state

REPO = Path(__file__).resolve().parents[2]
HAND = REPO / "tools/ingame/hand.sh"

GOOD = {"pos": [-75985.0, 40211.5, 362.0], "facing": {"x": 4.0, "z": 90.0}, "camera": [-75985, 40211, 482],
        "camera_to_head": 0.0, "hour": 13.5, "first_person": True, "loading": False, "console": False, "menu": False,
        "cells_attached": True, "settled": True, "close_hits": 0, "inside": False, "pressed": False, "done": 7,
        "cell": "ANW_JalVeesa01 0A01C2F0", "worldspace": "ArgoniaNewWorld 0A000D62", "weather": "ANW_BarsaebicaFair 0A080B28",
        "why": ""}
UNDER_EAVE = {**GOOD, "first_person": False, "camera_to_head": 22.0, "pressed": True,
              "why": "the camera is pressed against the player's body (it fades out)"}
IN_TREE = {**GOOD, "close_hits": 6, "inside": True, "why": "the camera is walled in on 6 of 6 sides"}


PLUGIN_SHA, WORLD_SHA = "a" * 64, "b" * 64   # what the fake game's Data holds


def fake_run(tmp_path, clients="", answer=None):
    log = tmp_path / "calls.log"
    run = tmp_path / "run.sh"
    jpg = tmp_path / "frame.jpg"
    Image.new("RGB", (64, 36), (40, 80, 40)).save(jpg)
    ans = tmp_path / "answer.json"
    ans.write_text(json.dumps(answer if answer is not None else {"state": GOOD, "wait": "settled"}))
    # the machine's side of hand_move.ps1: one call a move, its args logged as the job it runs
    log.touch()
    run.write_text(f"""#!/usr/bin/env bash
case "$1" in
  ps) case "$2" in
        *hand_move.ps1*) b=$(sed -n "s/.*-A '\\([^']*\\)'.*/\\1/p" <<<"$2")
          printf 'HANDMOVE\\r\\n'
          if [ -n "{clients}" ]; then printf 'STREAMING {clients}\\r\\n'; exit 0; fi
          echo "desktop & C:\\argonia\\infra\\hand.ps1$(base64 -d <<<"$b")" >> {log}
          printf 'STAMP ArgoniaNWPlaces.esp {PLUGIN_SHA.upper()}\\r\\nSTAMP ArgoniaNewWorld.esm {WORLD_SHA.upper()}\\r\\n'
          printf 'JSON %s\\r\\nJPG %s\\r\\n' "$(base64 -w0 {ans})" "$(base64 -w0 {jpg})" ;;
        *) echo "$*" >> {log} ;;
      esac ;;
  *) echo "$*" >> {log} ;;
esac
""")
    run.chmod(run.stat().st_mode | stat.S_IEXEC)
    return run, log


def call(tmp_path, run, *args):
    env = dict(os.environ, HAND_RUN=str(run), HAND_DIR=str(tmp_path / "shots"), HAND_PY=sys.executable)
    return subprocess.run(["bash", str(HAND), *args], env=env, capture_output=True, text=True)


def test_names_bare_values_quoted_and_still_numbered(tmp_path):
    run, log = fake_run(tmp_path)
    r = call(tmp_path, run, "gate", "-Keys", "DOWN,ENTER", "-Console", "player.setpos x -75985|tcl", "-Settle", "2")
    assert r.returncode == 0, r.stderr
    desktop = [l for l in log.read_text().splitlines() if l.startswith("desktop")][0]
    assert "hand.ps1 -Keys 'DOWN,ENTER' -Console 'player.setpos x -75985|tcl' -Settle '2'" in desktop
    assert r.stdout.strip().endswith("001-gate.jpg")
    r2 = call(tmp_path, run, "next", "-Keys", "W")
    assert r2.stdout.strip().endswith("002-next.jpg")


def test_quote_in_value_is_doubled(tmp_path):
    run, log = fake_run(tmp_path)
    call(tmp_path, run, "say", "-Type", "it's")
    assert "-Type 'it''s'" in log.read_text()


def test_refuses_when_a_client_is_connected(tmp_path):
    run, log = fake_run(tmp_path, clients="moonlight-web")
    r = call(tmp_path, run, "x", "-Keys", "ENTER")
    assert r.returncode == 3 and "refused" in r.stderr
    assert "desktop" not in log.read_text()


def test_every_still_has_its_state_beside_it_and_a_caption_strip(tmp_path):
    run, _ = fake_run(tmp_path)
    r = call(tmp_path, run, "door", "-Keys", "W")
    still = Path(r.stdout.strip())
    side = json.loads(still.with_suffix(".json").read_text())
    assert side["state"]["cell"].startswith("ANW_JalVeesa01") and side["refused"] is None
    assert "hour 13:30" in side["caption"] and "first person" in side["caption"]
    assert Image.open(still).size[1] > 36                       # the strip under the frame
    assert not list(still.parent.glob("*.answer"))


def test_a_move_that_brings_back_no_still_fails_with_the_machines_log_and_leaves_no_empty_files(tmp_path):
    run, _ = fake_run(tmp_path)
    lines = [("          printf 'LOG TERMINATING ERROR: unknown key ESCAPE\\r\\n' ;;" if "JPG %s" in ln else ln)
             for ln in run.read_text().splitlines()]
    run.write_text("\n".join(lines) + "\n")
    r = call(tmp_path, run, "menu", "-Keys", "ESCAPE")
    assert r.returncode == 1
    assert "no still" in r.stderr and "unknown key ESCAPE" in r.stderr
    assert not list((tmp_path / "shots").glob("*"))


def test_every_still_is_stamped_with_the_hashes_the_game_holds(tmp_path):
    run, log = fake_run(tmp_path)
    still = Path(call(tmp_path, run, "gate", "-Keys", "W").stdout.strip())
    side = json.loads(still.with_suffix(".json").read_text())
    assert side["stamp"] == {"plugin": PLUGIN_SHA, "world": WORLD_SHA, "proof": None}
    assert log.read_text().count("desktop") == 1   # one remote call for the move, its stamp and its still


def test_a_game_that_cannot_be_hashed_leaves_the_stamp_empty(tmp_path):
    run, _ = fake_run(tmp_path)
    run.write_text(run.read_text().replace("STAMP Argonia", "NOSTAMP Argonia"))
    still = Path(call(tmp_path, run, "gate", "-Keys", "W").stdout.strip())
    assert json.loads(still.with_suffix(".json").read_text())["stamp"] == {"plugin": None, "world": None, "proof": None}


def test_caption_and_refusal_read_the_games_answer():
    assert state.refusal({"state": GOOD, "wait": "settled"}) is None
    assert "pressed against the player's own body" in state.refusal({"state": UNDER_EAVE, "wait": "settled"})
    assert "inside something" in state.refusal({"state": IN_TREE, "wait": "settled"})
    assert "did not settle" in state.refusal({"state": GOOD, "wait": "not settled"})
    assert "not loaded" in state.refusal({"state": None})
    assert "loading" in state.refusal({"state": {**GOOD, "cells_attached": False}, "wait": "settled"})
    assert "weather ANW_BarsaebicaFair" in state.caption({"state": GOOD})


def test_reads_say_the_lock_owner_and_music_the_eye_cannot_see():
    door = {**GOOD, "music": "MUSTownDay 0A0123AB", "cell_music": "", "acoustic": "AXMHouseSmall 0001F2C1",
            "cell_owner": "ANWHelstromFaction 0A0000F1",
            "ref": {"id": "selected 0A0456CD", "found": True, "locked": True, "lock_level": 3,
                    "owner": "Hulzeeth 1B028092", "cell_owner": ""}}
    line = state.reads({"state": door})
    assert "music MUSTownDay 0A0123AB" in line and "cell music none" in line and "acoustic AXMHouseSmall" in line
    assert "ref selected 0A0456CD: locked, expert, owner Hulzeeth 1B028092, its cell's owner none" in line
    assert "ref 00ABCDEF: not found" in state.reads({"state": {**GOOD, "ref": {"id": "00ABCDEF", "found": False}}})
    assert state.reads({"state": None}) == ""
    assert "ref " not in state.reads({"state": GOOD})


def _frame(w, h, compass):
    """A dark game view, with the compass rim's gold drawn where the HUD puts it when `compass`."""
    im = Image.new("RGB", (w, h), (30, 30, 32))
    if compass:
        y = round(620 * h / 720)
        for x in range(round(1112 * w / 1280), round(1160 * w / 1280)):
            for dy in (-1, 0, 1):
                im.putpixel((x, y + dy), (196, 150, 70))
    return im


def test_a_still_with_the_hud_hidden_says_its_prompt_is_unreadable_never_none(tmp_path):
    """F134: the Boatmen's Lodge's door read 'prompt none' in a game whose HUD was gone (16665) and its prompt with
    the HUD up (16689), one stand: a HUD-less still never stands as a door with no prompt."""
    assert state.hud_shown(_frame(1280, 720, True)) and not state.hud_shown(_frame(1280, 720, False))
    assert state.hud_shown(_frame(1920, 1080, True)) and not state.hud_shown(_frame(1920, 1080, False))
    at_door = {**GOOD, "crosshair": None}
    assert "prompt unreadable: the HUD is hidden or a dialogue is open" in state.reads({"state": at_door, "hud": False})
    assert "prompt unreadable: the HUD is hidden (" in state.reads({"state": {**at_door, "dialogue": False}, "hud": False})
    assert "prompt none" in state.reads({"state": at_door, "hud": True})
    assert "prompt none" in state.reads({"state": {**at_door, "menu": True}, "hud": False})   # a menu hides it rightly
    assert "prompt Open / The Boatmen's Lodge" in state.reads(
        {"state": {**GOOD, "crosshair": "Open\nThe Boatmen's Lodge"}, "hud": True})
    still = tmp_path / "1-x.jpg"
    _frame(1280, 720, False).save(still)
    side = state.burn(still, {"state": at_door, "wait": "settled"})
    rec = json.loads(side.read_text())
    assert rec["hud"] is False and "prompt unreadable" in rec["reads"]


def test_a_dialogue_still_never_reads_the_hud_hidden():
    """19445 (walk 7, Sesk's talk open): the game hides the compass in dialogue, and the state line of the day read
    "menu": false; the reads sent the walker on a false HUD trial. The fields below are 19445's record as taken."""
    s19445 = {"console": False, "menu": False, "crosshair": None, "loading": False, "cells_attached": True,
              "pointer": {"ref": "1D011BCA", "base": "1D011BC3", "picked": True},
              "ref": {"id": "1D029A18 1D029A18", "found": True, "locked": False, "lock_level": -1, "owner": "",
                      "cell_owner": ""}}
    r = state.reads({"state": s19445, "hud": False})
    assert "the HUD is hidden (" not in r and "HUD is hidden or a dialogue is open" in r
    talk = state.reads({"state": {**s19445, "dialogue": True, "map": False}, "hud": False})   # hand-mouse-skse.patch
    assert "prompt none" in talk and "unreadable" not in talk
    assert "prompt none" in state.reads({"state": {**s19445, "dialogue": False, "map": True}, "hud": False})
    assert "the HUD is hidden (" in state.reads({"state": {**s19445, "dialogue": False, "map": False}, "hud": False})


def test_look_faces_the_target_and_seats_on_the_surface_under_the_spot():
    known = {"jal-veesa.KW6A8AR0": [100.0, 0.0, 300.0], "jal-veesa.MARKET": [100.0, 500.0, 300.0]}
    src, has_z = look.where("KW6A8AR0", "jal-veesa", known)
    dst, _ = look.where("MARKET", "jal-veesa", known)
    assert src == [100.0, 0.0, 300.0] and has_z
    pitch, heading = look.facing(src, dst)
    assert heading == 0.0 and pitch == pytest.approx(13.5, abs=0.1)      # north, a little down to the door
    assert look.facing([0, 0, 0], [-10, 0, 120])[1] == 270.0                # west
    c = look.command(src, has_z, dst)
    assert c.startswith("pos=100.0,0.0,460.0|drop=1|angle=") and c.endswith("view=first")
    p, has = look.where("5,6", "jal-veesa", known)
    assert p == [5.0, 6.0, 0.0] and not has and look.command(p, has, dst, third=True).startswith(f"pos=5.0,6.0,{look.SKY:.1f}")
    with pytest.raises(ValueError):
        look.where("NOPE", "jal-veesa", known)
    with pytest.raises(ValueError):
        look.where("1,2,3,4", "jal-veesa", known)


def test_look_refuses_a_still_from_inside_something(tmp_path, monkeypatch):
    run, log = fake_run(tmp_path, answer={"state": IN_TREE, "wait": "settled"})
    monkeypatch.setenv("HAND_RUN", str(run)); monkeypatch.setenv("HAND_DIR", str(tmp_path / "shots"))
    monkeypatch.setenv("HAND_PY", sys.executable)
    monkeypatch.setattr(look, "refs", lambda place: {"p.a": [0.0, 0.0, 0.0], "p.b": [0.0, 100.0, 0.0]})
    assert look.main(["p", "a", "b"]) == 4
    desktop = [l for l in log.read_text().splitlines() if l.startswith("desktop")][0]
    assert "-Cmd 'pos=0.0,0.0,160.0|drop=1|angle=" in desktop and "-Wait" in desktop
    assert look.main(["p", "a", "b", "--dry"]) == 0


def test_a_still_after_a_wait_is_kept_only_when_two_stills_match():
    from tools.ingame import state
    base = {"state": {"cell": "ANWHelstrom"}, "wait": "settled"}
    assert state.refusal({**base, "stable": 1.2}) is None
    assert "still changing" in state.refusal({**base, "stable": 9.0})
    assert state.refusal({**base, "stable": None}) is None          # no wait asked: one still
    ps1 = (Path(__file__).resolve().parents[2] / "infra" / "gpu-box" / "hand.ps1").read_text()
    assert f"[double]$StillMatch = {state.STILL_MATCH:g}" in ps1 and "Start-Sleep 2; Grab $Out" in ps1


def test_an_unsettled_still_is_kept_under_its_own_name_and_said_loudly(tmp_path):
    run, _ = fake_run(tmp_path, answer={"state": GOOD, "wait": "settled", "stable": 8.5})
    r = call(tmp_path, run, "rain", "-Cmd", "pos=1,2,3", "-Wait")
    still = Path(r.stdout.strip())
    assert r.returncode == 0 and still.name == "001-rain-unsettled.jpg" and still.exists()
    assert "UNSETTLED STILL" in r.stderr and still.with_suffix(".json").exists()
    assert not (still.parent / "001-rain.jpg").exists()


def test_a_deleted_still_never_has_its_number_reused(tmp_path):
    run, _ = fake_run(tmp_path)
    first = Path(call(tmp_path, run, "a", "-Keys", "W").stdout.strip())
    second = Path(call(tmp_path, run, "b", "-Keys", "W").stdout.strip())
    first.unlink()
    third = Path(call(tmp_path, run, "c", "-Keys", "W").stdout.strip())
    assert second.name.startswith("002-") and third.name.startswith("003-")


def test_console_closed_only_when_the_plugin_says_it_is_open():
    # a coc's load closes the console by itself; a blind second press opened it again over every later still
    src = Path(__file__).parents[2].joinpath("infra/gpu-box/hand.ps1").read_text(encoding="utf-8")
    assert src.index("function State") < src.index("if ($Console)")
    assert "if (-not $st -or $st.console) { Press 'TILDE'" in src


def test_inv_closes_the_console_after_its_still():
    src = Path(__file__).parents[1].joinpath("ingame/hand.sh").read_text()
    a = src.index('if [ "${1:-}" = inv ]')
    assert "-KeepConsole" in src[a:a + 400] and "-Keys TILDE" in src[a:a + 400]


def test_pointer_falls_back_to_the_selected_ref():
    src = Path(__file__).parents[2].joinpath("skse/ArgoniaHandState/src/main.cpp").read_text()
    assert "if (!r) { r = RE::Console::GetSelectedRef(); s.pointer_picked = static_cast<bool>(r); }" in src


def test_a_machine_without_the_move_script_is_sent_it_once(tmp_path):
    run, log = fake_run(tmp_path)
    flag = tmp_path / "sent"
    run.write_text(run.read_text().replace("*hand_move.ps1*)", f"*hand_move.ps1*) [ -e {flag} ] || exit 1;", 1)
                   .replace('\n  *) echo "$*" >> ', f'\n  put) touch {flag}; echo "$*" >> {log} ;;\n  *) echo "$*" >> ', 1))
    r = call(tmp_path, run, "gate", "-Keys", "W")
    assert r.returncode == 0, r.stderr
    assert "hand_move.ps1" in log.read_text() and Path(r.stdout.strip()).exists()


def test_a_console_clear_is_dropped_as_the_game_has_none():
    """Helstrom walk 4: 'clr' typed in the console answered 'Script command "clr" not found'."""
    from pathlib import Path
    src = Path(__file__).parents[2].joinpath("infra/gpu-box/hand.ps1").read_text()
    assert "@('clr', 'cls', 'clear')" in src and "continue" in src


def _ps1():
    return Path(__file__).parents[2].joinpath("infra/gpu-box/hand.ps1").read_text(encoding="utf-8")


def test_an_extended_key_goes_as_its_scancode_with_the_extended_flag():
    """Helstrom's settings check: the journal ignored the arrow keys. They were sent as scancode 0xC8 (the DirectInput
    code itself, no key); the up arrow is scancode 0x48 with the extended flag (E0 48)."""
    import re
    src = _ps1()
    table = {k: int(v, 16) for k, v in re.findall(r"\b([A-Z0-9]+) = 0x([0-9A-F]+)", src[src.index("$sc = @{"):src.index("$sc.ESCAPE")])}
    assert "if (s >= 0x80) { f |= 1; s &= 0x7F; }" in src
    def sent(code):
        return (code & 0x7F, True) if code >= 0x80 else (code, False)
    assert {k: sent(table[k]) for k in ("UP", "DOWN", "LEFT", "RIGHT")} == {
        "UP": (0x48, True), "DOWN": (0x50, True), "LEFT": (0x4B, True), "RIGHT": (0x4D, True)}
    assert sent(table["ENTER"]) == (0x1C, False) and sent(table["ESC"]) == (0x01, False)
    assert all(v < 0x100 for v in table.values()), "every key is a DirectInput code, one byte"


def test_a_menu_is_clicked_by_moving_its_own_cursor():
    """A menu's cursor follows the mouse's relative movement, never the Windows cursor that 'pick' sets: 'menu,x,y'
    pushes it into the top-left corner, moves it by x,y and clicks there."""
    src = _ps1()
    a = src.index("elseif ($Mouse -like 'menu,*')")
    body = src[a:src.index("elseif ($Mouse -like 'wheel,*')")]
    assert "[Hand]::Move(-100, -100)" in body and "[Hand]::Click()" in body and "SetCursorPos" not in body


def test_a_still_with_the_head_in_view_puts_first_person_back_and_is_taken_again_once():
    """2026-12-10: after a dialogue and a barter closed, still 13845 read camera to head 1.6 (true first person 4.8) and
    the player's own head filled the right of the view; `hand.sh first` put it back."""
    src = HAND.read_text()
    tail = src[src.index("camera sits inside the player's own head"):]
    assert '"$0" first >&2 && exec env HAND_HEAD_RETRY=1 "$0" "$label-again"' in tail
    assert 'if [ -z "${HAND_HEAD_RETRY:-}" ]' in src   # once, never a loop


def test_console_lines_are_typed_in_lower_case_into_a_console_opened_only_when_closed():
    """2026-12-10: a capital O opened Open Animation Replacer's window over the console (startstate's
    'player.modav OneHanded 5' not taken); a console left open by -KeepConsole was closed by the next -Console and the
    line typed into the game."""
    ps = (REPO / "infra/gpu-box/hand.ps1").read_text()
    block = ps[ps.index("if ($Console) {"):ps.index("if ($Mouse -eq 'click')")]
    assert "TypeText $line.Trim().ToLowerInvariant()" in block
    assert "if (-not ($st0 -and $st0.console)) { Press 'TILDE'" in block


def test_stand_moves_once_and_takes_a_still_per_heading(tmp_path):
    run, log = fake_run(tmp_path)
    r = call(tmp_path, run, "stand", "hut", "--at", "player.setpos x 10|player.setpos y 20|player.setpos z 5",
             "--face", "90,180")
    assert r.returncode == 0, r.stderr
    desk = [ln for ln in log.read_text().splitlines() if ln.startswith("desktop")]
    assert len(desk) == 2 and "setpos x 10" in desk[0] and "setangle z 90" in desk[0]
    assert "setpos" not in desk[1] and "setangle z 180" in desk[1]
    outs = r.stdout.split()
    assert len(outs) == 2 and outs[0].endswith("001-hut-h90.jpg") and outs[1].endswith("002-hut-h180.jpg")


def test_stand_refuses_two_stands_or_a_list(tmp_path):
    run, log = fake_run(tmp_path)
    for at, face in [("coc A|coc B", "0"), ("player.setpos x 1|player.setpos x 2", "0"), ("coc A", "0,90,180,270,45")]:
        r = call(tmp_path, run, "stand", "s", "--at", at, "--face", face)
        assert r.returncode == 2 and "refused" in r.stderr
    assert "desktop" not in log.read_text()


def test_a_filmed_move_that_leaves_a_menu_open_parks_its_pointer(tmp_path):
    """showcase-20261211b: the game's own menu pointer stood over talk and wares in 20 of 70 frames (the recorder
    never draws the Windows cursor): a filmed move whose still shows a menu open pushes it into the corner."""
    st = tmp_path / "st"
    (st / "walkfilm" / "w1").mkdir(parents=True)
    (st / "walkfilm" / "current").write_text("w1")
    # walk 7 (notes-walk7, 18044-18048): a park in a dialogue turned the camera to pitch 90 onto the player's body, so
    # the dialogue and the map are never parked; nor is a menu a plugin too old to say which it is
    cases = ((dict(menu=True, dialogue=False, map=False), True), (dict(menu=False, dialogue=False, map=False), False),
             (dict(menu=True, dialogue=True, map=False), False), (dict(menu=True, dialogue=False, map=True), False),
             (dict(menu=True), False))
    for fields, parks in cases:
        run, log = fake_run(tmp_path, answer={"state": {**GOOD, **fields}, "wait": "settled"})
        log.write_text("")
        env = dict(os.environ, HAND_RUN=str(run), HAND_DIR=str(tmp_path / "shots"), HAND_PY=sys.executable,
                   ARGONIA_STILLS=str(st))
        r = subprocess.run(["bash", str(HAND), "talk", "-Keys", "E"], env=env, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        assert ("-Mouse 'park'" in log.read_text()) is parks


def test_held_and_right_mouse_buttons_go_through_sendinput_with_the_right_flags(tmp_path):
    """walk 7 (18545-18550): a 60 ms click never swung a sword; a bow, a power attack and a block need a held button."""
    src = _ps1()
    assert "public static void Hold(uint down, uint up, int ms)" in src
    assert "elseif ($Mouse -match '^hold:(\\d+)$') { [Hand]::Hold(2, 4, [int]$Matches[1]) }" in src
    assert "elseif ($Mouse -eq 'rclick') { [Hand]::Hold(8, 16, 60) }" in src
    assert "elseif ($Mouse -match '^rhold:(\\d+)$') { [Hand]::Hold(8, 16, [int]$Matches[1]) }" in src
    # every new branch comes before the bare dx,dy move, which would read 'hold:1500' as a turn
    assert src.index("'rhold:") < src.index("elseif ($Mouse) {")
    run, log = fake_run(tmp_path)
    for m in ("hold:1500", "rclick", "rhold:2000"):
        assert call(tmp_path, run, "act", "-Mouse", m).returncode == 0
        assert f"-Mouse '{m}'" in log.read_text()


@pytest.mark.parametrize("fields,retries", [(dict(menu=True), False), (dict(console=True), False), ({}, True)])
def test_the_head_in_view_retry_never_runs_with_a_menu_open(tmp_path, fields, retries):
    """walk 7 (17991-18006): the retry's view=first closed the dialogue and swallowed the topic picked."""
    head = {**GOOD, "camera": [-75985.0, 40211.5, 482], "camera_to_head": 1.6, **fields}
    run, log = fake_run(tmp_path, answer={"state": head, "wait": "settled"})
    r = call(tmp_path, run, "pick", "-Keys", "E")
    assert ("view=first" in log.read_text()) is retries, r.stderr
    assert ("no retry" in r.stderr) is (not retries)


def test_a_jump_with_collision_off_is_refused_until_tcl_is_sent_again(tmp_path):
    run, _ = fake_run(tmp_path)
    assert call(tmp_path, run, "up", "-Console", "cow W 1 2|TCL|player.setpos z 900").returncode == 0
    r = call(tmp_path, run, "jump", "-Console", "cow W 3 4")
    assert r.returncode == 2 and "collision is off" in r.stderr
    assert call(tmp_path, run, "move", "-Console", "player.setpos x 5").returncode == 0
    assert call(tmp_path, run, "back", "-Console", "tcl|coc Riverwood").returncode == 0
    assert call(tmp_path, run, "jump", "-Console", "cow W 3 4").returncode == 0
