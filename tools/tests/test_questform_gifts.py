from tools.questform import gifts


def form(results, stage_results=()):
    return {"quest": {"id": "quest.t"},
            "stages": [{"number": 10, "results": []}, {"number": 20, "results": list(stage_results)}],
            "lines": [{"id": "topic.t-a", "text": "Here, take this cuirass.", "written": True, "results": results}]}


def test_spoken_gift_with_no_give_fails():
    assert len(gifts.faults_of(form([{"do": "set_flag"}]))) == 1


def test_spoken_gift_with_give_on_the_line_passes():
    assert gifts.faults_of(form([{"do": "give_item", "item": "x", "count": 1}])) == []


def test_gift_given_by_the_stage_it_sets_passes():
    f = form([{"do": "set_stage", "stage": 20}], [{"do": "give_gold", "count": 50}])
    assert gifts.faults_of(f) == []
