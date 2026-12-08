"""The place writer's memory: a record is looked up by its type, never through an index of every record."""
import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "ArgoniaPlaces" / "Build"


def test_the_writer_never_resolves_a_record_untyped():
    # an untyped link-cache lookup indexes every record of every master on its first call (a write 3.6 to 2.1 GB
    # when a shrine's lookup of a key no master holds stopped doing it); C.Typed is the one place that may fall back
    for name in ("Write.cs", "People.cs", "Shrine.cs", "Own.cs", "Stock.cs", "Boat.cs"):
        text = (SRC / name).read_text()
        assert not re.search(r"Resolve<I(Skyrim)?MajorRecordGetter>", text), name


def test_a_shrine_source_outside_the_masters_goes_to_its_plugin_index():
    text = (SRC / "Shrine.cs").read_text()
    assert "Write.Masters.Any" in text and "ctx.Fc.InFile" in text
