"""A wander or meal stop centred on furniture another person works at in the same hours is refused by the draft check."""
from tools.places.draft.check import shared_seat_faults

KNEEL = {"id": "p.KNEEL", "kind": "furniture"}


def person(name, kind, start, hours, at):
    return {"name": name, "routine": [{"start": start, "hours": hours, "kind": kind, "at": at}]}


def test_a_wander_on_a_worked_kneel_is_refused():
    folk = [person("Heem-Jasa", "work", 8, 12, {"space": "exterior", "ref": "p.KNEEL", "radius": 256}),
            person("Paa-shei", "wander", 10, 3, {"space": "exterior", "ref": "p.KNEEL", "radius": 256})]
    bad = shared_seat_faults(folk, [KNEEL])
    assert len(bad) == 1 and "Paa-shei" in bad[0] and "Heem-Jasa" in bad[0]


def test_a_wander_beside_it_or_at_other_hours_passes():
    work = person("Heem-Jasa", "work", 8, 12, {"space": "exterior", "ref": "p.KNEEL", "radius": 256})
    beside = person("Paa-shei", "wander", 10, 3, {"space": "exterior", "pos": [0, 160, 0], "radius": 64})
    later = person("Paa-shei", "wander", 21, 2, {"space": "exterior", "ref": "p.KNEEL", "radius": 256})
    assert shared_seat_faults([work, beside], [KNEEL]) == []
    assert shared_seat_faults([work, later], [KNEEL]) == []
