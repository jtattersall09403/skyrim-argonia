"""Every creature behaves as its author made it, changed only by its kind's override row."""
import json

from tools.newworld.verify import behaves_as_authored

AUTH = {"aggression": "Unaggressive", "confidence": "Cautious", "assistance": "HelpsNobody", "aggro_radius": "True",
        "warn": "0", "warn_or_attack": "500", "attack": "250", "ai_template": "False", "override": ""}


def copy(**k):
    return {kk: AUTH[kk] for kk in ("aggression", "confidence", "assistance", "aggro_radius", "warn", "warn_or_attack",
                                     "attack")} | k


def test_a_copy_as_authored_passes():
    assert behaves_as_authored(copy(), AUTH) == []


def test_the_writer_giving_a_fellrunner_the_deers_ring_fails():
    got = behaves_as_authored(copy(confidence="Cowardly", warn_or_attack="0", attack="1500"), AUTH)
    assert any(g.startswith("attack 1500") for g in got) and any("confidence" in g for g in got)


def test_a_stripped_ring_fails_and_an_override_row_allows_it():
    assert behaves_as_authored(copy(aggro_radius="False"), AUTH)
    ov = AUTH | {"override": json.dumps({"ring": None, "why": "x"})}
    assert behaves_as_authored(copy(aggro_radius="False"), ov) == []


def test_an_override_of_aggression_is_honoured():
    auth = AUTH | {"aggression": "VeryAggressive", "override": json.dumps({"aggression": "Unaggressive"})}
    assert behaves_as_authored(copy(), auth) == []
    assert behaves_as_authored(copy(aggression="VeryAggressive"), auth)
