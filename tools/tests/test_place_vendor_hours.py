from tools.places.people import vendor_hours


def stop(start, hours, kind="work"):
    return {"start": start, "hours": hours, "kind": kind, "at": {"space": "x"}}


def test_split_day_spans_every_work_stop():
    # Fuleeka: work 8-9, wander 9-10, work 10-15 -> trades 8 to 15, not 8 to 9
    assert vendor_hours([stop(7, 1, "eat"), stop(8, 1), stop(9, 1, "wander"), stop(10, 5), stop(15, 5, "wander")]) == (8, 15)


def test_one_stop_and_none():
    assert vendor_hours([stop(11, 5)]) == (11, 16)
    assert vendor_hours([stop(0, 8, "sleep")]) == (8, 20)


def test_stop_past_midnight_comes_last():
    assert vendor_hours([stop(18, 4), stop(22, 4)]) == (18, 2)
