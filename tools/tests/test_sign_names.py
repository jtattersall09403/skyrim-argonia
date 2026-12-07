"""Every sign and banner the places build writes shows its name alone under the crosshair: ArgoniaSignNames quiets an
activator of the places plugin whose model sits in one of its folders (skse/ArgoniaSignNames/core/signnames.h)."""
import re
from pathlib import Path

from tools.places import build, own_bases

ROOT = Path(__file__).resolve().parents[2]
HEADER = (ROOT / "skse/ArgoniaSignNames/core/signnames.h").read_text()
FOLDERS = re.findall(r'"([^"]+)"', HEADER.split("kSignFolders{", 1)[1].split("}", 1)[0])


def _quieted(model: str) -> bool:
    m = model.replace("\\", "/").lower()
    m = m[7:] if m.startswith("meshes/") else m
    return any(m.startswith(f) for f in FOLDERS)


def test_plugin_named_in_the_header_is_the_places_plugin():
    assert f'kPlacesPlugin = "{build.PLUGIN}"' in HEADER


def test_every_sign_and_banner_model_is_quieted():
    models = [t["model"] for t in [*own_bases.SIGNS.values(), *own_bases.BANNERS.values()]]
    assert models
    loose = [m for m in models if not _quieted(m)]
    assert not loose, f"sign or banner models outside ArgoniaSignNames' folders: {loose[:5]}"


def test_the_harvest_activators_are_left_alone():
    assert not [h for h in own_bases.HARVESTS.values() if _quieted(h["model"])]


def test_every_palette_banner_and_sign_shows_its_name():
    """Each banner and sign of the palette has a name for the crosshair, and its placed model is quieted (no
    'Activate'); a household's hanging that is no sign is marked `dressing`."""
    import json
    pal = json.loads((ROOT / "newworld/sources/art/sign-palette.json").read_text())["pieces"]
    assert not [p["key"] for p in pal if not p.get("shown_name") and not p.get("dressing")]
    assert all(own_bases.shown_name(k) for k in own_bases.BANNERS)
    from tools.places.draft import io
    if not io.CATALOGUE.exists():
        return
    loose = [k for k in own_bases.NAMED if (m := own_bases.named_model(k)) and not _quieted(m[0])]
    assert not loose, f"palette signs whose model ArgoniaSignNames does not quiet: {loose[:5]}"


def test_a_faction_banner_shows_the_faction():
    assert own_bases.shown_name("ArgoniaOwn.esp:00D015") == "Banner of the Sisei-Xul"
    assert own_bases.shown_name("ArgoniaOwn.esp:00D243") == "General trader"
