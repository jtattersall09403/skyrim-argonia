"""The soundscape's preview mixes (tools/newworld/soundscape_mix.py): every region and period has a mix, the variants
are there, a mix's key moves when and only when what goes into it moves, and the hours of a descriptor are read as
Skyrim's windows."""
import copy

from tools.newworld import soundscape as S
from tools.newworld import soundscape_mix as X


def test_every_region_and_period_and_the_variants_are_planned():
    ms = X.mixes()
    names = {m["name"] for m in ms}
    regions = {r for r in __import__("json").loads(S.REGIONS_FILE.read_text())["regions"]}
    assert {f"{r}-{p}" for r in regions for p in S.ORDER} <= names
    assert {f"alarm-{v}" for v in X.ALARM} <= names and {f"{r}-day-rain" for r in X.RAIN} <= names
    assert all(m["entries"] for m in ms)


def test_the_key_moves_only_with_what_goes_in():
    m = next(m for m in X.mixes() if m["name"] == "tulmek-washes-night")
    files = {e["src"]: [["a.wav", 10]] for e in m["entries"]}
    k = X.key(m, files)
    assert X.key(copy.deepcopy(m), copy.deepcopy(files)) == k                     # deterministic
    other = dict(files); other[m["entries"][0]["src"]] = [["a.wav", 11]]
    assert X.key(m, other) != k                                                   # a source file changed
    m2 = copy.deepcopy(m); m2["entries"][0]["chance"] = 0.5
    assert X.key(m2, files) != k                                                  # the spec changed
    n = next(n for n in X.mixes() if n["name"] == "murkwood-night")
    assert X.key(n, {e["src"]: [["a.wav", 10]] for e in n["entries"]}) != k        # another region


def test_hours_read_as_skyrims_windows():
    assert X.hours_of("LessThanOrEqualTo5 GreaterThanOrEqualTo22") == (22.0, 5.0)
    assert X.overlaps((22.0, 5.0), "night") and not X.overlaps((22.0, 5.0), "day")
    assert X.overlaps((11.0, 19.0), "evening") and not X.overlaps((11.0, 19.0), "dawn")
    assert X.hours_of("") is None


def test_rain_variant_takes_the_rainy_entries():
    dry = {e["src"] for e in X.entries("murkwood", "day")}
    wet = {e["src"] for e in X.entries("murkwood", "day", rain=True)}
    assert any("Drizzle" in s for s in wet) and not any("Drizzle" in s for s in dry)
