"""The seller lint fails a trader row whose goods are of no use and passes one that names useful goods."""
from tools.newworld import seller_lint as S


def test_ysan_plain_wares_fail():
    assert S.fault("trader-general", "stone, lime, salt, rope and cloth; 750 gold")


def test_vague_rows_fail():
    assert S.fault("trader-blacksmith", "the harbour smith")
    assert S.fault("trader-innkeeper", "the quay tavern")


def test_useful_rows_pass():
    assert S.fault("trader-general", "hide armour and hunting bows, iron tools, with the landing's cut stone") is None
    assert S.fault("trader-innkeeper", "fish stew, rice and ale") is None
    assert S.fault("trader-spells", "Illusion to Adept: Muffle, Calm") is None


def test_non_traders_ignored():
    assert S.fault("cooking-pot", "landing cook-fire") is None


def test_every_record_passes():
    assert [r for r in S.rows() if S.fault(r[3], r[4])] == []
