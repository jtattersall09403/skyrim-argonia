"""Our traders' own "What have you got for sale?" (tools/ArgoniaPlaces/Build/ServiceTalk.cs): one line of ours under
our own copy of Skyrim's services topic in our words, for our barter faction inside the vendor's hours, never Random,
carrying the vanilla line's barter fragment; Skyrim's Random barter lines showed the topic in only some conversations
for our people. Read on Skyrim.esm (the build VM)."""
import json
import os
import subprocess
from pathlib import Path

import pytest

from tools.places import build

SKYRIM = Path(os.environ.get("ARGONIA_DATA") or Path.home() / "games/skyrimse/Data") / "Skyrim.esm"


@pytest.mark.skipif(not SKYRIM.exists() or not (Path.home() / ".dotnet/dotnet").exists(), reason="needs Skyrim.esm and dotnet (the build VM)")
def test_one_sale_line_of_ours_for_our_traders(tmp_path):
    build.build_tool()
    r = subprocess.run(["dotnet", str(build.TOOL), "servicetalktest", str(tmp_path),
                        str(Path(build.__file__).parent / "service_talk.json")], env=build.DOTNET_ENV,
                       capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stderr[-2000:]
    infos = [json.loads(x) for x in (tmp_path / "infos.jsonl").read_text().splitlines() if x.strip()]
    sale = [i for i in infos if i["topic"]["edid"] == "ANP_ServiceTalkOfferServicesTopic"]
    assert len(sale) == 1
    line = sale[0]
    words = json.loads((Path(build.__file__).parent / "service_talk.json").read_text())
    assert line["topic"]["prompt"] == words["prompt"] and line["topic"]["quest"] == "ANP_ServiceTalk"
    assert [x["text"] for x in line["responses"]] == [words["answer"]]
    assert [c["fn"] for c in line["conditions"]] == ["GetInFaction", "GetOffersServicesNow"]
    assert line["conditions"][0]["args"] == ["ANP_ServiceTalkBarterFaction"]
    assert "Random" not in (line["flags"] or "")
    assert line.get("script")   # the vanilla line's fragment that opens the barter menu

    train = [i for i in infos if i["topic"]["edid"] == "ANP_ServiceTalkOffersTrainingTopic"]
    assert len(train) >= 18   # one per skill Skyrim trains
    for i in train:
        assert [c["args"][0] for c in i["conditions"]][0] == "ANP_ServiceTalkTrainFaction"
        assert "Random" not in (i["flags"] or "") and len(i["conditions"]) == 2   # the skill's own JobTrainer<Skill>Faction
        assert [x["text"] for x in i["responses"]] == [words["train_answer"]]
        assert i["prompt"] and i["prompt"].startswith(words["train_prompt"].split("{")[0])   # our words, never "Empty"
    assert len({i["conditions"][1]["args"][0] for i in train}) == len(train)


@pytest.mark.skipif(not SKYRIM.exists() or not (Path.home() / ".dotnet/dotnet").exists(), reason="needs Skyrim.esm and dotnet (the build VM)")
def test_a_class_teaches_in_the_games_skill_order():
    """Skyrim's trainer classes read 0 (One-handed) to 17 (Enchanting); ours are written the same (ServiceTalk.Teaches),
    never as the skill's actor value number (Smithing 10, which the game teaches as Alchemy)."""
    build.build_tool()
    r = subprocess.run(["dotnet", str(build.TOOL), "classtest"], env=build.DOTNET_ENV, capture_output=True, text=True, timeout=900)
    raw = {e: int(t) for e, t, _m in (x.split("\t") for x in r.stdout.splitlines() if x.count("\t") == 2)}
    assert raw["TrainerSmithingExpert"] == 4 and raw["TrainerAlchemyExpert"] == 10 and raw["TrainerEnchantingMaster"] == 17
