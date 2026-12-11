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
