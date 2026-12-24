"""A place's navmesh build leaves no input rasters behind (tools/navmesh/__main__.drop_inputs, called by
tools/places/build.py exterior_navmesh once the mesh is joined to the world's)."""
import inspect

from tools.navmesh import __main__ as nav


def test_only_the_rasters_go(tmp_path):
    d = tmp_path / "place"
    (d / "in/objects").mkdir(parents=True)
    for n in ("in/height.f32", "in/water.f32", "in/flags.u8", "in/cells.json", "in/objects/probe.npy", "build.json"):
        (d / n).write_text("x")
    nav.drop_inputs(d)
    assert sorted(str(p.relative_to(d)) for p in d.rglob("*") if p.is_file()) == ["build.json", "in/cells.json", "in/objects/probe.npy"]


def test_a_places_build_drops_them():
    from tools.places import build
    s = inspect.getsource(build.exterior_navmesh)
    assert s.index("nav.build(") < s.index("nav.drop_inputs(out)")
