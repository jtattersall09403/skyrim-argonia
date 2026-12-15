from tools.newworld import page_notes as pn

PAGE = ('<html><head><title>t</title></head><body><h1>Sheet</h1><h2>Round 3</h2><p>Some words.</p>'
        '<figure><img data-pn-id="r3-menu" src="a.png"><figcaption>Menu one</figcaption></figure>'
        '<figure><img src="b.png"></figure><figure><img src="c.png"></figure>'
        '<table><tr><th>x</th></tr><tr><td><img src="d.png"><div class=n>City</div></td></tr></table></body></html>')


def test_inject_adds_widget_ids_and_cards():
    out = pn.inject(PAGE, "test", "r3", "A sheet.")
    assert '<meta name="pn-page" content="test">' in out and 'name="claude:search"' in out
    assert 'data-pn-card="r3-menu"' in out                      # a figure takes its picture's id
    assert out.count('data-pn-card="round-3/figure') == 2        # unnamed figures get distinct ids
    assert 'data-pn-card="round-3/figure-2"' in out
    assert 'data-pn-card="row/city"' in out                      # a table row takes its label
    assert 'data-pn-id="row/city#1"' in out
    body = out.split('<script>')[0]
    ids = [s.split('"')[1] for s in body.split('data-pn-id=')[1:]]
    assert len(ids) == len(set(ids)) == 4
    assert out.rstrip().endswith("</body></html>") and "Page notes" in out


def test_inject_is_idempotent():
    once = pn.inject(PAGE, "test", "r3")
    assert pn.inject(once, "test", "r3") == once


def test_inject_makes_paragraphs_cards():
    out = pn.inject(PAGE, "test", "r3")
    assert 'data-pn-card="round-3/p-some-words" data-pn-kind="p"' in out


def test_show_prints_verdict():
    b = {"id": "b1", "status": "submitted", "notes": [
        {"kind": "card", "card": "refs/x", "label": "Tikal", "note": "", "verdict": "up"},
        {"kind": "text", "quote": "words", "section": "s", "label": None, "note": "too dark", "verdict": "down"},
        {"kind": "image", "image": "a#1", "label": "a", "note": "fine", "verdict": None}]}
    out = pn.show(b, pn.HERE.parents[1])
    assert "THUMB UP" in out and "THUMB DOWN too dark" in out and "(refs/x)" in out and "] fine" in out


def test_kit_trials_builder_puts_owner_refs_first(tmp_path, monkeypatch):
    import json
    from PIL import Image
    from tools.newworld.design_pages import kit_trials as kt
    (tmp_path / "refs/owner").mkdir(parents=True)
    Image.new("RGB", (40, 30)).save(tmp_path / "refs/owner/owner-01.webp")
    man = tmp_path / "m.json"
    man.write_text(json.dumps({"owner": [{"file": "owner/owner-01.webp", "title": "A xanmeer", "why": "mass",
                                          "author": "him", "licence": "", "source_url": ""}], "headings": [], "gathered": []}))
    monkeypatch.setattr(kt, "REFS", tmp_path / "refs")
    monkeypatch.setattr(kt, "MANIFEST", man)
    live = ('<html><head><meta name="claude:search" content="x"><style></style></head><body><nav><p>Stopped 15 December 2026, '
            'unfinished. 3 pictures. Click any picture to open it large</p><a href="#ref-moebius">M</a>'
            '<a href="#ref-morrowind">Mw</a></nav><section id="ref-moebius"><h2>Reference: Moebius</h2>'
            '<figure><img src="i/1.jpg"><figcaption>a</figcaption></figure></section><section id="ref-morrowind">'
            '<h2>Reference: Morrowind</h2></section></body></html>')
    out = kt.build(live, tmp_path / "out")
    assert (tmp_path / "out/r/owner/owner-01.jpg").exists()
    assert "ref-morrowind" not in out and out.index('id="ref-owner"') < out.index('id="ref-moebius"')
    assert 'name="pn-page" content="kit-trials"' in out and "Press a thumb" in out
    sty = {"form": "Terraced stone towns.", "builds": "Stone towns.", "materials": "Quarried stone.", "grounding": "EXTRAPOLATED"}
    regs = {"regions": [
        {"id": "arnesian-jungle", "name": "Arnesian Jungle", "style": sty, "places": 9, "kits_held": ["xanmeer-tileset"],
         "place_kinds": [{"id": "city", "label": "City", "count": 2}], "pictures": False, "concept_art": False,
         "kit_trials": True, "cultures": [{"id": "sky-blue", "name": "The Stone-Sleepers", "places": 3, "style": {
             "form": "Mesoamerican stone.", "grounding": "OWNER", "source": 'owner, chat: "Mayan/Aztec style" (x)'}}]},
        {"id": "murkwood", "name": "Murkwood", "style": sty, "places": 0, "cultures": [{"id": "a", "name": "Same",
                                                                                         "style": sty}],
         "own_places": [{"id": "thorn", "name": "Thorn", "kind": "City", "style": {
             "form": "Ayleid stone under Dunmer and Imperial rebuilding.", "grounding": "LORE"}}]}]}
    out = kt.build(live, tmp_path / "out2", regs)
    assert out.index('id="regions"') < out.index('id="ref-owner"') and out.count('class="rg"') == 2
    assert 'data-pn-card="region/murkwood"' in out and "No pictures, concept art or kits for this region yet" in out
    assert 'href="#kit-pieces"' in out and "Pictures and kit trials so far: Arnesian Jungle." in out
    assert "The owner\'s own words: \u201cMayan/Aztec style\u201d" in out and "Our reading" in out
    assert 'data-pn-card="place/thorn"' in out and "Places that build their own way" in out
    assert "Ayleid stone under Dunmer" in out and out.count('class="rg-o"') == 1
    assert out.count('class="rg-c"') == 1  # a people's style only where it differs from the region's
