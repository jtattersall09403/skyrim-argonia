"""A mesh the converter could not convert now (timed out or killed on a busy machine: its retry stand-in) is answered
202 'ask again', never sent as the stand-in box the viewer would keep for the whole session as 'did not load'."""
import asyncio

import pytest

pytest.importorskip("aiohttp")


def test_a_retry_stand_in_is_answered_202(monkeypatch, tmp_path):
    from tools.places import assets
    from tools.places.studio import server
    f = tmp_path / f"abc.l0.{assets.RETRY}.glb"
    f.write_bytes(b"glTF")
    monkeypatch.setattr(server.links, "asset", lambda kind, *a: f)
    r = asyncio.run(server.asset(None, "mesh", ("clutter/common/cratesmall02.nif", 0, None, None)))
    assert r.status == 202 and r.headers["Retry-After"] == "3" and r.headers["Cache-Control"] == "no-store"
