"""The upscale step covers every texture a model uses and refuses a copy that is not the same picture made larger (a
capture sheet sent in place of the texture drew the Root house flat grey)."""
import base64
import io
import json

import pytest

np = pytest.importorskip("numpy")
Image = pytest.importorskip("PIL.Image")
from tools.newart import upscale  # noqa: E402


def _uri(im) -> str:
    b = io.BytesIO(); im.save(b, "PNG"); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def _model(tmp_path):
    rng = np.random.default_rng(1)
    col = Image.fromarray((rng.random((64, 64, 3)) * 255).astype(np.uint8)).resize((128, 128))
    nrm = np.zeros((128, 128, 3), np.uint8); nrm[..., 0] = np.linspace(100, 160, 128)[None, :]; nrm[..., 1] = np.linspace(100, 160, 128)[:, None]; nrm[..., 2] = 250
    g = {"images": [{"uri": _uri(col)}, {"uri": _uri(Image.fromarray(nrm))}], "textures": [{"source": 0}, {"source": 1}],
         "materials": [{"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}, "normalTexture": {"index": 1}}]}
    m = tmp_path / "m.gltf.json"; m.write_text(json.dumps(g)); return m, col


def test_every_texture_is_planned_and_a_true_upscale_passes(tmp_path):
    m, col = _model(tmp_path); out = tmp_path / "up"
    p = upscale.plan(m, out)
    assert [(r["image"], r["role"], r["send"]) for r in p["textures"]] == [(0, "colour", True), (1, "normal", False)]
    col.resize((512, 512), Image.LANCZOS).save(out / "0.colour.up.png")
    r = upscale.apply(m, out, tmp_path / "new.gltf.json")
    assert [c["ok"] for c in r["checks"]] == [True, True]
    assert len(json.loads((tmp_path / "new.gltf.json").read_text())["images"]) == 2


def test_a_missing_copy_or_another_picture_is_refused(tmp_path):
    m, col = _model(tmp_path); out = tmp_path / "up"; upscale.plan(m, out)
    with pytest.raises(SystemExit, match="no upscaled copy"):
        upscale.apply(m, out, tmp_path / "new.gltf.json")
    sheet = Image.fromarray((np.random.default_rng(9).random((128, 300, 3)) * 255).astype(np.uint8)).resize((1200, 512))
    sheet.save(out / "0.colour.up.png")
    with pytest.raises(SystemExit, match="not the same picture"):
        upscale.apply(m, out, tmp_path / "new.gltf.json")
