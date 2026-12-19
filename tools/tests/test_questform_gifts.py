from tools.questform import gifts


def quest(grants, line):
    return ({"id": "quest.t", "stages": [{"id": 10}], "topics": [
        {"id": "topic.t-a", "stages": [10], "intent": "Sesk.", "grants": grants}]},
        {"topic.t-a": {"infos": [{"lines": [line]}]}})


def test_spoken_gift_with_no_give_fails():
    q, ln = quest([{"setFlag": ["f", True]}], "Here, take this cuirass.")
    assert len(gifts.faults_of(q, ln)) == 1


def test_spoken_gift_with_give_passes():
    q, ln = quest([{"giveItem": ["x:y.esm", 1]}], "Here, take this cuirass.")
    assert gifts.faults_of(q, ln) == []


def test_gift_given_by_stage_passes():
    q, ln = quest([], "Take this.")
    q["stages"][0]["onEnter"] = [{"giveGold": 50}]
    assert gifts.faults_of(q, ln) == []
