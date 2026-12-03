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


def test_a_look_is_taken_at_midday_unless_asked():
    import subprocess
    import sys
    run = lambda *a: subprocess.run([sys.executable, "-m", "tools.ingame.look", "--dry", *a, "--", "jal-veesa",  # noqa: E731
                                     "0,0,0", "100,0,0"], capture_output=True, text=True).stdout
    assert "|hour=12 " in run() and "hour=" not in run("--hour", "-1")
