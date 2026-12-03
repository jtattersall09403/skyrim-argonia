"""Quest things in the studio (docs/design/place-studio.md, "Quest things"), in headless Chromium against a real studio
server on Helstrom: each is drawn, a tap on it selects it (over a villager beside it), a drag with the mouse or a
finger moves it, and the move is stored on the server as a quest.edit of its spot in the autosave and drawn there;
its label is plain words, never an id.
Run: ~/.argonia/venv/bin/python -m pytest -q -s tools/places/studio/web/test/test_quest_things.py"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_offline import PID, Server, pw  # noqa: E402  (the same scratch server)

from tools.browser_slots import browser_slot  # noqa: E402

LOG_TOOL = """() => { const t = studio.quests.tool; window.__qlog = [];
  for (const k of ['down', 'move', 'up', 'cancel', 'tap']) { const f = t[k]; t[k] = (e) => { const r = f(e); window.__qlog.push(k + (k === 'move' ? '' : `:${JSON.stringify(r ?? null)}`)); return r; }; } }"""


@pytest.fixture(scope="module")
def server():
    s = Server()
    s.start()
    yield s
    s.stop()


def screen(page, qid, dz=40):
    return page.evaluate("""([id, dz]) => { const m = studio.quests.markers.get(id), v = studio.ours.view, r = v.el.getBoundingClientRect();
        const q = v.toScreen([m.userData.at[0], m.userData.at[1], m.userData.at[2] + dz]); return { x: r.left + q.x, y: r.top + q.y, shown: m.visible }; }""", [qid, dz])


def drag(page, how, a, dx, dy):
    if how == "mouse":
        page.mouse.move(a["x"], a["y"])
        page.mouse.down()
        for i in range(1, 13):
            page.mouse.move(a["x"] + dx * i / 12, a["y"] + dy * i / 12)
            page.wait_for_timeout(30)
        page.mouse.up()
        return
    cdp = page.context.new_cdp_session(page)
    pt = lambda x, y: [{"x": x, "y": y, "id": 1, "radiusX": 4, "radiusY": 4, "force": 1}]   # noqa: E731
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": pt(a["x"], a["y"])})
    for i in range(1, 13):
        page.wait_for_timeout(30)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": pt(a["x"] + dx * i / 12, a["y"] + dy * i / 12)})
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


@pytest.mark.parametrize("how", ["mouse", "touch"])
def test_a_quest_thing_is_seen_picked_and_dragged(server, how):
    with browser_slot("studio browser test"), pw.sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = b.new_context(viewport={"width": 1280, "height": 800} if how == "mouse" else {"width": 1180, "height": 820},
                            has_touch=how == "touch", is_mobile=False)
        page = ctx.new_page()
        page.add_init_script("try { localStorage.setItem('studio.intro.v1', '1'); } catch (e) {}")
        page.goto(f"{server.url}/?place={PID}")
        page.wait_for_function("window.studio && studio.ready && studio.log && studio.quests.data", timeout=600000, polling=500)
        # the start sheet, if the place has saved work, may come a moment later: started from the draft whenever it shows
        page.wait_for_timeout(3000)
        page.wait_for_function("""() => { const b = [...document.querySelectorAll('#start button')].find((x) => /builder's draft/.test(x.textContent));
            if (b) b.click(); return document.getElementById('start').hidden && studio.place; }""", timeout=60000, polling=500)
        page.wait_for_timeout(2000)
        it = page.evaluate("""() => { const it = studio.quests.items().find((i) => !i.place_person && studio.quests.spot(i) && (studio.quests.spot(i).space || 'exterior') === 'exterior');
            studio.quests.show(it.id); studio.quests.sel = null; studio.quests.refresh(); return { id: it.id, name: it.name, about: it.about }; }""")
        assert it["name"] and not it["name"].startswith(("npc.", "thing.", "marker.")) and it["about"]
        page.wait_for_timeout(3000)
        a = screen(page, it["id"])
        assert a["shown"]
        page.evaluate("studio.tools.use('select')")
        if how == "mouse":
            page.mouse.click(a["x"], a["y"])
        else:
            print("under the tap:", page.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return e ? `${e.tagName}.${e.getAttribute('class')}` : null; }", [a["x"], a["y"]]))
            drag(page, "touch", a, 0, 0)   # a finger down and up on the spot
        page.wait_for_function(f"studio.quests.sel === {it['id']!r}", timeout=30000, polling=300)
        labels = page.evaluate("[...document.querySelectorAll('.quest-layer text')].map((t) => t.textContent)")
        assert labels and not any(x.startswith(("npc.", "thing.", "marker.", "quest.")) for x in labels)
        before = page.evaluate(f"[...studio.quests.spot(studio.quests.item({it['id']!r})).pos]")
        page.wait_for_timeout(2000)   # the panel opened beside the view: framed again, clear of the view's bars
        page.evaluate(f"studio.quests.show({it['id']!r})")
        page.wait_for_timeout(2000)
        a = screen(page, it["id"])
        page.screenshot(path=f"/home/ubuntu/.argonia/scratch/studio-sync/qdrag-{how}.png", timeout=180000)
        assert page.evaluate("([x, y]) => document.elementFromPoint(x, y)?.tagName === 'CANVAS' || !!document.elementFromPoint(x, y)?.closest('.canvas-holder')", [a["x"], a["y"]])
        page.evaluate(LOG_TOOL)
        print(how, "under the drag:", page.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return e ? `${e.tagName}#${e.id}.${e.getAttribute('class')}` : null; }", [a["x"], a["y"]]),
              "tool:", page.evaluate("studio.tools.current"), "at", a)
        drag(page, how, a, 90, 35)
        page.wait_for_timeout(2000)
        print(how, "tool calls:", page.evaluate("window.__qlog"), "ops:", page.evaluate("studio.log.applied().map((o) => o.op)"))
        page.wait_for_function("studio.log.applied().some((o) => o.op === 'quest.edit')", timeout=30000, polling=500)
        page.wait_for_function("document.getElementById('save-state').dataset.state === 'saved'", timeout=60000, polling=500)
        after = page.evaluate(f"[...studio.quests.spot(studio.quests.item({it['id']!r})).pos]")
        assert after[:2] != before[:2]
        drawn = page.evaluate(f"studio.quests.markers.get({it['id']!r}).userData.at")
        assert [round(v, 2) for v in drawn[:2]] == [round(v, 2) for v in after[:2]]
        auto = server.get(f"/api/place/{PID}/saves/autosave")
        ops = [o for o in auto["ops"] if o["op"] in ("quest.edit", "quest.add") and o["quest"]["id"] == it["id"]]
        assert ops and ops[-1]["quest"]["pos"][:2] == [round(v, 2) for v in after[:2]]
        b.close()
