"""The dialogue reader (tools/ArgoniaPlaces/Build/Dialogue.cs) on a tiny synthetic plugin, and the Skyrim group split."""
import json
import subprocess
import sys
from pathlib import Path

from tools.places import build as PB

SKILL = Path(__file__).resolve().parents[2] / ".claude" / "skills" / "dialogue-write"


def test_an_info_keeps_its_topic_speaker_condition_and_responses_in_order_and_splits_into_a_greeting_row(tmp_path):
    PB.build_tool()
    r = subprocess.run(["dotnet", str(PB.TOOL), "dialtest", str(tmp_path)], env=PB.DOTNET_ENV, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    row = json.loads((tmp_path / "infos.jsonl").read_text().splitlines()[0])
    assert row["topic"]["subtype"] == "Hello" and row["topic"]["quest"] == "TestQuest"
    assert row["conditions"][0]["fn"] == "GetIsID" and row["conditions"][0]["args"] == ["TestSpeaker"]
    assert [x["text"] for x in row["responses"]] == ["First line.", "Second line."]
    out = tmp_path / "groups"
    s = subprocess.run([sys.executable, str(SKILL / "skyrim_split.py"), str(tmp_path), str(out)], capture_output=True, text=True)
    assert s.returncode == 0, s.stderr
    lines = (out / "greetings-any.txt").read_text().splitlines()
    assert lines[1].endswith("| [1] First line. [2] Second line.") and "| greeting |" in lines[1] and "Test Speaker" in lines[1]
