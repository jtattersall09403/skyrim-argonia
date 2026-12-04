"""A look with no height stands the player on the place's ground there, never drops them from the sky (a drop from the
sky into cells not yet loaded fell through the world and killed the player)."""

from tools.ingame import look


class FakeGround:
    def has(self, x, y): return abs(x) < 1000
    def height(self, x, y): return -25.0
    def water(self, x, y): return 0.0


def test_no_height_takes_the_ground_or_water_top(monkeypatch):
    import tools.places.seat as seat
    monkeypatch.setattr(seat, "ground_for", lambda place: FakeGround())
    assert look.ground_z("helstrom", 10, 10) == 0.0          # the water's top over a sunk bed
    assert look.ground_z("helstrom", 5000, 10) is None       # off the place's ground


def test_main_casts_from_over_the_ground_not_the_sky(monkeypatch, capsys):
    monkeypatch.setattr(look, "ground_z", lambda place, x, y: 100.0)
    assert look.main(["helstrom", "10,20", "30,40,50", "--dry"]) == 0
    out = capsys.readouterr().out
    assert f"pos=10.0,20.0,{100.0 + look.OVER:.1f}" in out and str(look.SKY) not in out


def test_from_stand_takes_the_studios_stand_not_an_offset(monkeypatch, capsys):
    """Ashgate Landing: a fixed 300,300 offset stood a still in a water channel and others behind tent walls; `stand`
    asks the studio, whose stand is on the walking mesh with the subject in sight, and faces the subject's centre."""
    import json
    import types
    seen = {}

    def run(cmd, **kw):
        seen["cmd"] = cmd
        return types.SimpleNamespace(stdout=json.dumps({"ok": True, "stand": [-133474.0, 152373.3, 294.5],
                                                        "subject": [-134140.0, 152300.0, 79.5]}), stderr="")
    monkeypatch.setattr(look.subprocess, "run", run)
    feet, centre = look.studio_stand("outpost-m13-m65", "LOOK001PLACE")
    assert seen["cmd"][-5:] == ["look", "outpost-m13-m65", "stand", "--for", "LOOK001PLACE"]
    assert feet == [-133474.0, 152373.3, 294.5 - look.EYE] and centre == [-134140.0, 152300.0, 79.5]
    monkeypatch.setattr(look, "studio_stand", lambda place, at: (feet, centre))
    assert look.main(["outpost-m13-m65", "stand", "LOOK001PLACE", "--dry"]) == 0
    out = capsys.readouterr().out
    assert f"pos=-133474.0,152373.3,{294.5 - look.EYE + look.OVER:.1f}" in out
    assert "angle=" in out and ",263." in out   # faced west, at the subject


def test_from_stand_refuses_when_the_studio_has_none(monkeypatch, capsys):
    import json
    import types
    monkeypatch.setattr(look.subprocess, "run", lambda cmd, **kw: types.SimpleNamespace(
        stdout=json.dumps({"ok": True, "stand": None, "why": "no stand of 80 read had half the subject in view"}), stderr=""))
    assert look.main(["outpost-m13-m65", "stand", "LOOK001PLACE", "--dry"]) == 2
    assert "half the subject" in capsys.readouterr().err


def test_a_refusal_twice_running_stops_the_walk(tmp_path):
    """Reed-Sill 823-825: three stills of a frozen test cell behind an open console, each refused the same way and the
    walk went on; the second same refusal stops it, a settled look in between clears it."""
    last = tmp_path / "last"
    why = "the game did not settle after the move; a menu or the console was open"
    assert not look.repeated(why, last)
    assert look.repeated(why + " (again)", last)
    look.repeated(None, last)
    assert not look.repeated(why, last)
    assert not look.repeated("the camera is inside something", last)


def test_a_look_is_taken_at_midday_unless_asked():
    import subprocess
    import sys
    run = lambda *a: subprocess.run([sys.executable, "-m", "tools.ingame.look", "--dry", *a, "--", "jal-veesa",  # noqa: E731
                                     "0,0,0", "100,0,0"], capture_output=True, text=True).stdout
    assert "|hour=12 " in run() and "hour=" not in run("--hour", "-1")


def test_a_look_from_feet_of_unknown_height_is_never_pitched_from_z_0(monkeypatch, capsys):
    """Karsh-Naal 868 and 903: a look from x,y with the ground unread pitched from z 0 at a fire on ground 217, 23
    degrees up, and the fire fell out of the frame; feet of unknown height look level at the subject."""
    monkeypatch.setattr(look, "ground_z", lambda place, x, y: None)
    assert look.main(["--dry", "--", "tribal-camp-m2-m68", "-43700,127330", "-43700,127560,217"]) == 0
    out = capsys.readouterr().out
    assert "angle=0.0,0.0" in out


def test_ground_z_without_numpy_asks_the_studios_python(monkeypatch):
    import builtins
    real = builtins.__import__

    def no_seat(name, *a, **kw):
        if name == "tools.places" and a and a[2] and "seat" in a[2]:
            raise ImportError("No module named 'numpy'")
        return real(name, *a, **kw)
    monkeypatch.setattr(builtins, "__import__", no_seat)
    monkeypatch.setattr(look, "_ground_z_in_venv", lambda place, x, y: 228.5)
    assert look.ground_z("tribal-camp-m2-m68", -43700, 127330) == 228.5
