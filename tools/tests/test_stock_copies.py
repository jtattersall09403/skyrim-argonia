"""Every record the places plugin copies from a base (a named container, door, jewel, key or book) is read through
Stock.Source, which knows the pieces of other mods that were copied into the plugin first. 2026-12-25: "The Giant's Eye"
of Ysan, a King of the Murkmire ring under our name, was looked for in the files on disk, and no places plugin with
Ysan in it could be written."""
import re
from pathlib import Path

STOCK = Path(__file__).resolve().parents[2] / "tools/ArgoniaPlaces/Build/Stock.cs"


def test_every_base_that_stock_copies_is_read_through_source():
    code = STOCK.read_text(encoding="utf-8")
    body, helper = code.split("static T Source<T>", 1)
    assert not re.findall(r"People\.Cache\.Resolve<", body)
    assert "ctx.Fc.Copies.TryGetValue(from" in helper
    assert len(re.findall(r"Source<I\w+Getter>\(ctx,", body)) == 5
