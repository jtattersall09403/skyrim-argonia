"""The record prose linter: fields listed by key, the mechanical record bans, and only changed fields judged."""
from tools.newworld import prose_lint as P


def test_fields_keys_every_prose_field():
    doc = {"records": [{"id": "jal-veesa", "summary": "A town.", "held_by": "Its elders",
                        "notes": [{"aspect": "faith", "text": "A Hist stands here."}],
                        "gives": [{"kind": "trader", "detail": "Fish."}], "terrain_needs": [{"why": "Water."}]}]}
    keys = dict(P.fields("x.json", doc))
    assert keys == {"x.json|jal-veesa|summary": "A town.", "x.json|jal-veesa|held_by": "Its elders",
                    "x.json|jal-veesa|note:faith": "A Hist stands here.", "x.json|jal-veesa|give:trader:0": "Fish.",
                    "x.json|jal-veesa|terrain_need:0": "Water."}


def test_record_bans_are_mechanical_and_scoped():
    lint = P._lint()
    hard, _ = lint.record_hits("No one fishes the pool. You can hire a boat.")
    assert any(h.startswith("B39") for h in hard) and any(h.startswith("B40") for h in hard)
    hard, _ = lint.record_hits("The village is nestled among the reeds.")
    assert any(h.startswith("B37") for h in hard)
    assert lint.record_hits("They fish rather than farm.")[0] == []          # once is allowed
    assert any(h.startswith("B41") for h in lint.record_hits("They fish rather than farm, instead of raiding.")[0])
    assert lint.record_hits("The pool is not fished. Boatmen at the jetty take passengers for a fare.")[0] == []


def test_only_changed_fields_are_judged(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(P, "all_fields", lambda root=P.ROOT: {"a|b|summary": "No one comes.", "a|c|summary": "Someone waits."})
    monkeypatch.setattr(P, "base_fields", lambda base: {"a|b|summary": "No one comes."})
    assert P.main(["--base", "x"]) == 1
    out = capsys.readouterr().out
    assert "a|c|summary" in out and "a|b|summary" not in out
    monkeypatch.setattr(P, "base_fields", lambda base: {"a|b|summary": "No one comes.", "a|c|summary": "Someone waits."})
    assert P.main(["--base", "x"]) == 0
