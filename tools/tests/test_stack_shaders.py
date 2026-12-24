"""A shader that cannot compile is found twice: before anything reaches the play machine (an include no staged mod
holds) and at the start check, from Community Shaders' own log of that start."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "infra" / "gpu-box"))
import stack  # noqa: E402

FOG = r"shaders\exponentialheightfog\volumetricfoglightscatteringcs.hlsl"
SKY = r"shaders\skylighting\skylighting.hlsli"
# real lines of the play machine's log, 2026-12-23
LOG = r"""[18:09:54.959] [1884 ] [I] CommunityShaders v1-9-1-0
[18:16:07.659] [1884 ] [W] Shader compilation failed:

C:\Program Files (x86)\Steam\steamapps\common\Skyrim Special Edition\Data\Shaders\ExponentialHeightFog\VolumetricFogLightScatteringCS.hlsl(24,10-40): error X1507: failed to open source file: 'Skylighting/Skylighting.hlsli'

[18:16:08.100] [3688 ] [W] Failed to dispatch message to devbench
[18:16:08.101] [1884 ] [W] Precipitation RainParticles: invalid texture path 'Effects\FXRaindrops.dds', must end with '.dds'
""".splitlines()


def gaps(texts):
    return stack.shader_gaps({k: ["m", "h"] for k in texts}, lambda row, k: texts[k])


def test_an_include_no_mod_lays_is_a_fault_and_names_the_shader_and_the_file():
    fog = '#include "Common/Math.hlsli"\n#include "Skylighting/Skylighting.hlsli"\n'
    texts = {FOG: fog, r"shaders\common\math.hlsli": ""}
    always, maybe = gaps(texts)
    assert always == [f"m: {FOG} line 2 includes 'Skylighting/Skylighting.hlsli', which no laid mod holds"] and not maybe
    assert gaps({**texts, SKY: ""}) == ([], [])


def test_a_condition_is_said_and_a_guard_a_comment_or_a_neighbour_is_no_miss():
    text = ('#ifndef __X__\n#define __X__\n/* #include "a.hlsli"\n*/\n// #include "b.hlsli"\n#include "near.hlsli"\n'
            '#if defined(IBL)\n#\tinclude "IBL/IBL.hlsli"\n#endif\n#include "gone.hlsli"\n#endif\n')
    always, maybe = gaps({r"shaders\x\x.hlsli": text, r"shaders\x\near.hlsli": ""})
    assert [a.split(" includes ")[0] for a in always] == [r"m: shaders\x\x.hlsli line 10"]
    assert len(maybe) == 1 and "IBL/IBL.hlsli" in maybe[0] and "#if defined(IBL)" in maybe[0]


def test_the_start_check_reads_the_logs_real_failing_lines_and_nothing_else():
    ps = (ROOT / "infra/gpu-box/stack.ps1").read_text()
    pat = re.search(r"-LiteralPath \$csLog -Pattern '([^']+)'", ps).group(1)
    cut = re.search(r"-replace '([^']+)', ''\) \}?|-replace '(\^\\\[[^']+)', ''", ps)
    cut = cut.group(1) or cut.group(2)
    hit = [re.sub(cut, "", ln) for ln in LOG if re.search(pat, ln, re.I)]   # Select-String is case-blind
    assert len(hit) == 2 and hit[0] == "[W] Shader compilation failed:" and hit[1].endswith("'Skylighting/Skylighting.hlsli'")
    assert "$skse\\CommunityShaders.log\" -EA SilentlyContinue" in ps   # an older start's log is never read as this one's


GOOD = ("MAIN-MENU OK\nplugin CommunityShaders.dll (00000001 Community Shaders 01090010) loaded correctly (handle 1)\n")


@pytest.mark.parametrize("tail,bad", [
    ("SHADER LOG: 0 lines of a failed compile\n", None),
    ("SHADER LOG: 2 lines of a failed compile\nSHADER FAIL: 1 x X.hlsl(24,10-40): error X1507: failed to open source "
     "file: 'Skylighting/Skylighting.hlsli'\n", "Skylighting/Skylighting.hlsli"),
    ("SHADER LOG: none written by this start\n", "none written"),
])
def test_a_start_with_a_failing_shader_fails_and_says_which(monkeypatch, tail, bad):
    monkeypatch.setattr(stack, "check_laid_scripts", lambda names: None)
    monkeypatch.setattr(stack, "run", lambda *a, **k: GOOD + tail)
    a = type("A", (), {"world": "NewWorld", "coc": None})()
    if bad is None:
        return stack.cmd_menu(a)
    with pytest.raises(SystemExit, match=re.escape(bad)):
        stack.cmd_menu(a)


def test_the_row_lays_the_one_include_and_never_switches_the_feature_on():
    row = next(m for m in json.loads((ROOT / "mods/dependencies.json").read_text())["mods"]
               if m["id"] == "cs-skylighting-include")
    assert row["profile"] == "newworld" and not row.get("files")
    assert list(row["pick_to"].values()) == row["pick"] == ["Shaders/Skylighting/Skylighting.hlsli"]


def test_every_update_that_copies_mods_says_a_missing_include():
    up = (ROOT / "tooling/update_play_machine.sh").read_text()
    assert len(re.findall(r"^\s+includes_said$", up, re.M)) == 2
    body = up[up.index("includes_said() {"):].splitlines()[0]
    assert "say \"WARNING" in body and "exit" not in body and "finish" not in body   # said, never a refusal


def test_a_new_pack_of_ours_is_charged_what_it_writes(tmp_path, monkeypatch):
    monkeypatch.setattr(stack, "MODS", tmp_path / "mods")
    monkeypatch.setattr(stack, "MO2", tmp_path / "MO2")
    m = {"id": "music", "source": {"built": "music"}, "sha256": "ab" * 32, "size_kb": 1}
    (tmp_path / "mods").mkdir()
    assert stack.update_need(m) == 3 * 1024                      # fetched, unpacked, copied
    (tmp_path / "mods/built-music.tar").write_bytes(b"x")
    old = tmp_path / "MO2/mods/music/music"
    old.mkdir(parents=True)
    (old / "a.wav").write_bytes(b"0" * 1000)
    assert stack.update_need(m) == 2 * 1024 - 1000               # here already, its old copy deleted first
    assert stack.stage_need({"source": {"nexus": "x"}}, 10) == 30


def test_a_pack_under_its_old_name_is_taken_up_not_copied(tmp_path, monkeypatch):
    import hashlib
    monkeypatch.setattr(stack, "MODS", tmp_path)
    (tmp_path / "built-music.tar").write_bytes(b"pack")
    m = {"id": "music", "source": {"built": "music"}, "sha256": hashlib.sha256(b"pack").hexdigest(), "size_kb": 1}
    path, how = stack.fetch_one(m, "")
    assert how == "have" and path.read_bytes() == b"pack" and not (tmp_path / "built-music.tar").exists()
