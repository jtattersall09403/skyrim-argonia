"""A place's goods reach its band, not merely its ceiling (owner, 2026-12-09)."""
from tools.places.stock import spread

SC = {"traders": {"reach": {"P5": {"tier": "T5", "sellers": 2}, "P3": {"tier": "T3", "sellers": 1}}},
      "security_reach": {"P5": "S5"}}


def stock(list_tiers, store):
    return {"traders": [{"person": f"p{i}", "items": [{"item": f"I{t}"}]} for i, t in enumerate(list_tiers)],
            "containers": [{"security": store, "tier": "T5", "items": [{"item": "I5"}]}]}


def test_a_capital_reaches_its_top_at_several_sellers_and_owes_a_vault():
    tiers = {f"I{t}": t for t in range(1, 6)}
    ok = spread.shortfalls("cap", stock([5, 5, 2], "S5"), SC, "P5", tiers)
    assert ok == []
    short = spread.shortfalls("cap", stock([3, 2], "S3"), SC, "P5", tiers)
    assert len(short) == 2 and "reach T3" in short[0][1] and "owes one at S5" in short[1][1]
    assert "1 seller(s)" in spread.shortfalls("cap", stock([5, 3], "S5"), SC, "P5", tiers)[0][1]
    assert spread.shortfalls("town", stock([3], "S2"), SC, "P3", tiers) == []
