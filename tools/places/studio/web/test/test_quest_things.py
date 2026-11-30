"""Quest things in the studio (docs/design/place-studio.md, "Quest things"), in headless Chromium against a real studio
server on Helstrom: each is drawn, a tap on it selects it, a drag moves it, and the move is stored on the server as a
quest.edit of its spot in the autosave; its label is plain words, never an id.
Run: ~/.argonia/venv/bin/python -m pytest -q -s tools/places/studio/web/test/test_quest_things.py"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_offline import PID, Server, pw  # noqa: E402  (the same scratch server)


@pytest.fixture(scope="module")
def server():
    s = Server()
    s.start()
    yield s
    s.stop()


def test_a_quest_thing_is_seen_picked_and_moved(server):
    with pw.sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        page = b.new_page(viewport={"width": 1280, "height": 800})
        page.add_init_script("try { localStorage.setItem('studio.intro.v1', '1'); } catch (e) {}")
        page.goto(f"{server.url}/?place={PID}")
        page.wait_for_function("window.studio && studio.ready && studio.log && studio.quests.data", timeout=600000, polling=500)
        page.evaluate("() => { const b = [...document.querySelectorAll('#start button')].find((x) => /builder's draft/.test(x.textContent)); if (b) b.click(); }")
        page.wait_for_function("document.getElementById('start').hidden", timeout=60000, polling=500)
        # the first outdoor quest thing with a spot that is the quest's own (not one of the place's people)
        it = page.evaluate("""() => { const it = studio.quests.items().find((i) => !i.place_person && studio.quests.spot(i) && (studio.quests.spot(i).space || 'exterior') === 'exterior');
            studio.quests.show(it.id); studio.quests.sel = null; studio.quests.refresh(); return { id: it.id, name: it.name, about: it.about }; }""")
        assert it["name"] and not it["name"].startswith(("npc.", "thing.", "marker.")) and it["about"]
        page.wait_for_timeout(3000)
        at = page.evaluate("""(id) => { const m = studio.quests.markers.get(id), v = studio.ours.view, r = v.el.getBoundingClientRect();
            const q = v.toScreen([m.userData.at[0], m.userData.at[1], m.userData.at[2] + 40]); return { x: r.left + q.x, y: r.top + q.y, shown: m.visible }; }""", it["id"])
        assert at["shown"]
        page.evaluate("studio.tools.use('select')")
        print("at", at, "on top:", page.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return e ? `${e.tagName}#${e.id}.${e.className}` : null; }", [at["x"], at["y"]]),
              "pick:", page.evaluate("""(id) => { const m = studio.quests.markers.get(id), v = studio.ours.view; const q = v.toScreen([m.userData.at[0], m.userData.at[1], m.userData.at[2] + 40]);
                  return studio.quests.pick({ view: v, x: q.x, y: q.y }); }""", it["id"]))
        page.mouse.click(at["x"], at["y"])
        page.wait_for_timeout(2000)
        print("tool", page.evaluate("studio.tools.current"), "sel", page.evaluate("studio.quests.sel"), "people sel", page.evaluate("String(studio.people?.sel)"))
        page.wait_for_function(f"studio.quests.sel === {it['id']!r}", timeout=30000, polling=300)
        labels = page.evaluate("[...document.querySelectorAll('.quest-layer text')].map((t) => t.textContent)")
        assert labels and not any(l.startswith(("npc.", "thing.", "marker.", "quest.")) for l in labels)
        before = page.evaluate(f"[...studio.quests.spot(studio.quests.item({it['id']!r})).pos]")
        page.wait_for_timeout(2000)   # the panel opened beside the view: where the thing stands on screen now
        at = page.evaluate("""(id) => { const m = studio.quests.markers.get(id), v = studio.ours.view, r = v.el.getBoundingClientRect();
            const q = v.toScreen([m.userData.at[0], m.userData.at[1], m.userData.at[2] + 40]); return { x: r.left + q.x, y: r.top + q.y }; }""", it["id"])
        # moved as the owner does on the tablet: Move to a tap in its card, then a tap on the ground beside it
        page.evaluate("() => [...document.querySelectorAll('#panel-body .quest-item.sel button')].find((b) => b.textContent === 'Move to a tap').click()")
        page.wait_for_timeout(500)
        page.mouse.click(at["x"] + 80, at["y"] + 30)
        page.wait_for_timeout(3000)
        print("after drag: ops", page.evaluate("studio.log.applied().map((o) => o.op)"), "state", page.evaluate("document.getElementById('save-state').dataset.state"))
        page.wait_for_function("document.getElementById('save-state').dataset.state === 'saved'", timeout=60000, polling=500)
        after = page.evaluate(f"[...studio.quests.spot(studio.quests.item({it['id']!r})).pos]")
        assert after[:2] != before[:2]
        auto = server.get(f"/api/place/{PID}/saves/autosave")
        ops = [o for o in auto["ops"] if o["op"] in ("quest.edit", "quest.add") and o["quest"]["id"] == it["id"]]
        assert ops and ops[-1]["quest"]["pos"][:2] == [round(v, 2) for v in after[:2]]
        b.close()
