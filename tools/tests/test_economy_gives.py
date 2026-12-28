"""A place's economy line and its gives must say the same: what the line sells, teaches or finds is a give."""
from tools.newworld import economy_gives as E


def rec(line, *gives):
    return {"notes": [{"aspect": "economy", "text": line}], "gives": [{"kind": k, "detail": d} for k, d in gives]}


def test_a_promise_with_no_give_fails():
    assert E.faults(rec("The widow sells bows of black cypress.", ("trader-innkeeper", "the widow, who sells eel stew")))
    assert E.faults(rec("The smith teaches Smithing.", ("trader-blacksmith", "the smith sells steel")))
    assert E.faults(rec("Divers sell pearls.", ("harvest-rare", "pearls under the fall")))


def test_a_seller_of_a_dropped_trade_fails():
    assert E.faults(rec("The glazer's minerals burn when thrown.", ("trader-general", "a rice farmer, who sells nets and mats")))


def test_agreeing_places_pass():
    assert not E.faults(rec("The widow sells bows of black cypress.", ("trader-fletcher", "the widow, who sells cypress bows")))
    assert not E.faults(rec("Smugglers sell wraxu bones in Soulrest.", ("treasure", "the smugglers' sack of wraxu bones")))


def test_every_place_agrees_or_is_owed(capsys):
    assert E.main([]) == 0, capsys.readouterr().out
