"""Place talk into ARG_Talk (Talk.cs) and who is kept mortal (Mortality.Watched): `ArgoniaPlugin talk --selftest` builds the
fixture store tools/tests/fixtures/talk_place and reads the written plugin back; `mortal --selftest` checks that a person
placed in our places from each source mod is watched and a source mod's own-world person is not (no game data)."""

import json
import os
import subprocess
from pathlib import Path

import pytest

from tools.argonia_world import talk_place

REPO = Path(__file__).resolve().parents[2]
DOTNET = Path.home() / ".dotnet"
OUT = REPO / "build" / "tests" / "ArgoniaPlugin"


def test_store_prompts_cover_every_topic_a_brief_asks_for():
    prompts = json.loads((REPO / "newworld/story/talk/topics.json").read_text())
    assert set(talk_place.TOPICS) <= set(prompts)
    fixture = json.loads((REPO / "tools/tests/fixtures/talk_place/talk/topics.json").read_text())
    assert set(talk_place.TOPICS) <= set(fixture)


@pytest.fixture(scope="module")
def env():
    if not DOTNET.exists():
        pytest.skip("~/.dotnet is absent")
    e = {**os.environ, "DOTNET_ROOT": str(DOTNET), "PATH": f"{DOTNET}:{os.environ['PATH']}",
         "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1"}
    b = subprocess.run(["dotnet", "build", "-c", "Release", "-o", str(OUT), "tools/ArgoniaPlugin"],
                       cwd=REPO, env=e, capture_output=True, text=True)
    assert b.returncode == 0, b.stdout[-2000:]
    return e


@pytest.mark.parametrize("cmd,passed", [("talk", "talk selftest: PASS"), ("talkreach", "talkreach selftest: PASS"), ("mortal", "mortal selftest: PASS"), ("coreholds", "core holds selftest: PASS")])
def test_selftest(env, cmd, passed):
    r = subprocess.run(["dotnet", str(OUT / "ArgoniaPlugin.dll"), cmd, "--selftest"], cwd=REPO, env=env,
                       capture_output=True, text=True)
    assert r.returncode == 0 and passed in r.stdout, r.stdout + r.stderr
