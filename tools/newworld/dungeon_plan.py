"""A dungeon's plan as data: the drawing of it, and the proof that it can be played to its end.

    ~/.argonia/venv/bin/python -m tools.newworld.dungeon_plan check FILE.json      every dungeon in the file; exits 1 if one fails
    ~/.argonia/venv/bin/python -m tools.newworld.dungeon_plan draw FILE.json DIR   one SVG for each

A file is {"dungeons": [...]}. Each dungeon has `levels` (what is drawn, in metres, x to the east and y to the south) and may have
`start`, `exit`, `goal`, `state`, `links`, `acts` and `needed` (what is played):

    "levels": [{"name": "...", "rooms": [[no, x, y, w, h] or [no, cx, cy, r]], "ways": [[[x, y], [x, y]]], "marks": [[kind, x, y]]}]
    "state":  {"water": "high", "keys": 0}
    "links":  [[a, b, {condition}], [a, b, {condition}, "oneway", "why it can only go one way"], [a, b, {condition}, "climb"]]
    "acts":   [{"at": room, "do": name, "if": {condition}, "set": {name: value}, "add": {"keys": 1}, "once": true}]
    a condition is {name: value, name: [values], name: {"min": n}}

The player walks every link and does every act in every order. Three things are proved: the goal can be reached; it can still be reached from every
state that play can get into (so nobody is ever trapped, and no order of keys or levers ruins the game); and each act named in `needed`
cannot be left out (so nothing goes round it). A "climb" is a way from a to b that is built to be too high, and that somebody with potions and patience gets up anyway. When there is one the dungeon is played
a second time with every climb open, in every order. From each state a climber can get into, the goal has to be reachable **without another climb**, because the potion is
drunk; and `needed` is asked only of a player who doesn't climb, because breaking the order that way is allowed. It is only as true as its links: write each from what the machinery does, never from the answer that
was meant, and give an act to each creature the puzzle needs being killed.

`fights` names the acts that somebody may be too weak for: the boss, each miniboss and anybody else who has to be beaten ([] if there are none).
With it a fourth thing is proved: from every state the player can walk back out to the open air without one of those, so that they can go and get
stronger. `outside` is the room or rooms that count as out ([...]; the start if it isn't given). `locked` is the room or rooms that shut on
purpose while a fight is on ([...]): whoever is too weak for that one dies there and loads a save, so being in there isn't a fault. It knows nothing of swimming or strength, or of a wall that anybody can climb: a way that those open is written as an ordinary link.

`boxes` proves that the building fits together: [[name, x, y, w, h, floor, top], ...] for every room, shaft and passage of every level, in metres, all measured from
one corner of the building and one height. `top` is the highest point of the ceiling. Two of them must have at least half a metre of wall, floor or rock between them, unless
`open` names the pair ([[name, name], ...]) because they're one space or a doorway, stair or hole joins them. A dungeon with more than one level fails without them (the guide's worked examples are marked `example` and are let off). The check also prints the rooms that the quickest way to the end never enters: write every fall and every
push off an edge as a link, and look at what it skips."""
import json
import sys
from pathlib import Path

KINDS = {"foe": "enemy", "hid": "hidden enemy", "trap": "trap", "work": "lever or wheel", "stair": "stair or lift", "ore": "ore", "key": "key or found item", "prize": "prize", "bed": "bed"}


def meets(cond, s):
    for k, want in (cond or {}).items():
        have = s[k]
        if isinstance(want, dict):
            if have < want["min"]:
                return False
        elif have not in (want if isinstance(want, list) else [want]):
            return False
    return True


def climbs(d, at, s, done):
    """Where a determined climber gets to from here, by the walls that are built to stop them."""
    for a, b, cond, *how in d["links"]:
        if a == at and "climb" in how and meets(cond, s):
            yield b, s, done


def moves(d, at, s, done, without=None):
    for a, b, cond, *how in d["links"]:
        if how and how[0] not in ("oneway", "climb"):
            raise ValueError(f"link {a} to {b}: '{how[0]}' isn't oneway or climb")
        if "climb" not in how and meets(cond, s):
            if a == at:
                yield b, s, done
            elif b == at and not how:
                yield a, s, done
    for a in d["acts"]:
        if a["at"] == at and a["do"] != without and a["do"] not in done and meets(a.get("if"), s):
            t = s | a.get("set", {})
            for k, n in a.get("add", {}).items():
                t[k] += n
            yield at, t, done | {a["do"]} if a.get("once") else done


def explore(d, without=None, climbing=False):
    """Every state that play can reach, each with the states it leads to. With `climbing`, the states a determined climber
    reaches are there too, but no climb is among the ways on: a climber has to be able to finish without a second one."""
    first = (d["start"], d["state"], frozenset())
    ident = lambda n: (n[0], tuple(sorted(n[1].items())), n[2])
    seen, todo, nexts = {ident(first): first}, [first], {}
    while todo:
        n = todo.pop()
        nexts[ident(n)] = out = []
        for m in moves(d, *n, without):
            out.append(ident(m))
            if ident(m) not in seen:
                seen[ident(m)] = m
                todo.append(m)
        for m in climbs(d, *n) if climbing else ():
            if ident(m) not in seen:
                seen[ident(m)] = m
                todo.append(m)
    return nexts


def finishing(d, nexts, ends=None):
    """The states from which the goal, or one of `ends`, can still be reached."""
    back = {}
    for a, bs in nexts.items():
        for b in bs:
            back.setdefault(b, []).append(a)
    ok = {n for n in nexts if n[0] in (ends or [d["goal"]])}
    todo = list(ok)
    while todo:
        for a in back.get(todo.pop(), []):
            if a not in ok:
                ok.add(a)
                todo.append(a)
    return ok


ROCK = 0.5


def clashes(d):
    """Rooms that run into each other, or have less than half a metre between them, once every level is put in one building."""
    bs, joined = d.get("boxes", []), {frozenset(map(str, pair)) for pair in d.get("open", [])}
    out = []
    names = [str(b[0]) for b in bs]
    out += [f"'open' names {n}, and there's no such box" for n in sorted({n for pair in joined for n in pair} - set(names))]
    for i, a in enumerate(bs):
        for b in bs[i + 1:]:
            if a[0] == b[0] or frozenset((str(a[0]), str(b[0]))) in joined:
                continue
            gaps = [max(a[1] - b[1] - b[3], b[1] - a[1] - a[3]), max(a[2] - b[2] - b[4], b[2] - a[2] - a[4]), max(a[5] - b[6], b[5] - a[6])]
            if max(gaps) < ROCK - 1e-9:
                out.append(f"{a[0]} and {b[0]} " + ("run into each other" if max(gaps) < 0 else f"have only {max(gaps):.1f} m between them"))
    return out


def skipped(d):
    """The rooms that the quickest way to the end never enters."""
    first = (d["start"], d["state"], frozenset())
    ident = lambda n: (n[0], tuple(sorted(n[1].items())), n[2])
    came, todo = {ident(first): None}, [first]
    for n in todo:
        if n[0] == d["goal"]:
            at, seen = ident(n), set()
            while at:
                seen.add(at[0])
                at = came[at]
            rooms = {x for link in d["links"] for x in link[:2]}
            return sorted(rooms - seen, key=str)
        for m in moves(d, *n):
            if ident(m) not in came:
                came[ident(m)] = ident(n)
                todo.append(m)
    return []


def shut_in(d):
    """The states with no way back out to the open air for somebody who can't win another of the dungeon's fights."""
    nexts, calm = explore(d), set()
    weak = d | {"acts": [a for a in d["acts"] if a["do"] not in d["fights"]]}
    for at, state, done in nexts:
        for to, s, after in moves(weak, at, dict(state), done):
            calm.add(((at, state, done), (to, tuple(sorted(s.items())), after)))
    ways = {n: [] for n in nexts}
    for a, b in calm:
        ways[a].append(b)
    ok = finishing(d, ways, d.get("outside", [d["start"]]))
    return sorted((n for n in nexts if n not in ok and n[0] not in d.get("locked", [])), key=str)


def faults(d):
    if "start" not in d:
        return clashes(d)
    nexts, out = explore(d), clashes(d)
    if "boxes" not in d and len(d.get("levels", [])) > 1 and not d.get("example"):
        out.append("there's more than one level and no `boxes`, so nothing shows that the floors fit together")
    ok = finishing(d, nexts)
    if not ok:
        return [*out, "the end can't be reached"]
    lost = sorted((n for n in nexts if n not in ok), key=str)
    if lost:
        out.append(f"{len(lost)} of {len(nexts)} states can never finish, the first at {lost[0][0]} with {dict(lost[0][1])}")
    elif any("climb" in link[3:] for link in d["links"]):
        nexts = explore(d, climbing=True)
        ok = finishing(d, nexts)
        lost = sorted((n for n in nexts if n not in ok), key=str)
        if lost:
            out.append(f"somebody who climbs can be left with no way to finish, in {len(lost)} of {len(nexts)} states, the first at {lost[0][0]} with {dict(lost[0][1])}")
    for name in d.get("fights", []):
        if not any(a["do"] == name for a in d["acts"]):
            out.append(f"'fights' names '{name}', and it isn't an act")
    if "fights" in d and (lost := shut_in(d)):
        out.append(f"somebody too weak for a fight can't get back out, in {len(lost)} states, the first at {lost[0][0]} with {dict(lost[0][1])}")
    for name in d.get("needed", []):
        if not any(a["do"] == name for a in d["acts"]):
            out.append(f"needed act '{name}' isn't an act")
        elif finishing(d, explore(d, name)):
            out.append(f"'{name}' can be left out")
    return out


def svg(d):
    """The floors one under another, a scale bar in metres, and only the marks that the plan uses."""
    gap, y0, body, wide = 9, 0, [], 0
    boxes = []
    for lv in d["levels"]:
        rs = [(r[1] - r[3], r[2] - r[3], r[1] + r[3], r[2] + r[3]) if len(r) == 4 else (r[1], r[2], r[1] + r[3], r[2] + r[4]) for r in lv["rooms"]]
        rs += [(x, y, x, y) for w in lv.get("ways", []) for x, y in w]
        boxes.append((min(r[0] for r in rs), min(r[1] for r in rs), max(r[2] for r in rs), max(r[3] for r in rs)))
        wide = max(wide, boxes[-1][2] - boxes[-1][0])
    for lv, (x1, y1, x2, y2) in zip(d["levels"], boxes):
        dx, dy = -x1 + 2, y0 + 8 - y1
        g = [f'<text class="lv" x="2" y="{y0 + 2.6:.1f}">{lv["name"]}</text>']
        for w in lv.get("ways", []):
            g.append('<polyline class="way" points="%s"/>' % " ".join(f"{x + dx:g},{y + dy:g}" for x, y in w))
        for r in lv["rooms"]:
            if len(r) == 4:
                g.append(f'<circle class="rm" cx="{r[1] + dx:g}" cy="{r[2] + dy:g}" r="{r[3]:g}"/>')
            else:
                g.append(f'<rect class="rm" x="{r[1] + dx:g}" y="{r[2] + dy:g}" width="{r[3]:g}" height="{r[4]:g}"/>')
        for r in lv["rooms"]:
            at = (r[1] + r[3] * .75, r[2] - r[3] * .75 - .6) if len(r) == 4 else (r[1] + .2, r[2] - .8)
            if str(r[0])[-1:].isalpha():   # a niche or a side room: drawn, not numbered
                continue
            g.append(f'<text class="no" x="{at[0] + dx:g}" y="{at[1] + dy:g}">{r[0]}</text>')
        for kind, x, y in lv.get("marks", []):
            g.append(mark(kind, x + dx, y + dy))
        body += g
        y0 += y2 - y1 + 8 + gap
    used = [k for k in KINDS if any(m[0] == k for lv in d["levels"] for m in lv.get("marks", []))]
    wide = max(wide + 4, 64)
    x, y = 2.0, y0
    for k in used:
        w = 4 + len(KINDS[k]) * 1.25
        if x + w > wide:
            x, y = 2.0, y + 4
        body.append(mark(k, x + 1, y - .8) + f'<text class="ky" x="{x + 3:g}" y="{y:g}">{KINDS[k]}</text>')
        x += w + 1
    y += 5
    body.append(f'<path class="bar" d="M2 {y - 1.4:g}v1.4h10v-1.4"/><text class="ky" x="14" y="{y:g}">10 metres</text>')
    style = ('<style>.rm{fill:var(--bg,#fff);stroke:var(--ink,#14211e);stroke-width:.5}.way{fill:none;stroke:var(--rock,#8fa596);stroke-width:2.2}'
             'text{font-family:var(--sans,sans-serif);fill:var(--ink,#14211e)}.lv{font-size:2.7px;font-weight:700}.no{font-size:2.6px;font-weight:700}'
             '.ky{font-size:2.3px}.f{fill:var(--hot,#a83a16)}.h{fill:var(--bg,#fff);stroke:var(--hot,#a83a16);stroke-width:.5}.k{fill:var(--ink,#14211e)}'
             '.s{fill:none;stroke:var(--ink,#14211e);stroke-width:.4}.bar{fill:none;stroke:var(--ink,#14211e);stroke-width:.4}</style>')
    return (f'<svg class="plan" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wide:g} {y + 2:g}" role="img" aria-label="Plan of {d["name"]}">'
            f'{style}{"".join(body)}</svg>')


def mark(kind, x, y):
    if kind == "foe":
        return f'<circle class="f" cx="{x:g}" cy="{y:g}" r=".95"/>'
    if kind == "hid":
        return f'<circle class="h" cx="{x:g}" cy="{y:g}" r=".8"/>'
    if kind == "trap":
        return f'<path class="f" d="M{x:g} {y - 1.1:g}l1.15 2h-2.3z"/>'
    if kind == "work":
        return f'<rect class="k" x="{x - .8:g}" y="{y - .8:g}" width="1.6" height="1.6"/>'
    if kind == "key":
        return f'<path class="k" d="M{x:g} {y - 1.2:g}l1.2 1.2l-1.2 1.2l-1.2 -1.2z"/>'
    if kind == "stair":
        return f'<path class="s" d="M{x - 1.1:g} {y + 1:g}v-.7h.75v-.7h.75v-.7h.75"/>'
    if kind == "ore":
        return f'<path class="s" d="M{x - .9:g} {y:g}h1.8M{x - .45:g} {y - .8:g}l.9 1.6M{x + .45:g} {y - .8:g}l-.9 1.6"/>'
    if kind == "bed":
        return f'<rect class="k" x="{x - 1.2:g}" y="{y - .5:g}" width="2.4" height="1"/>'
    return f'<path class="k" d="M{x:g} {y - 1.4:g}l.42 .95h1l-.75 .75l.3 1.1l-.97 -.6l-.97 .6l.3 -1.1l-.75 -.75h1z"/>'


def main(argv):
    do, path, *rest = argv
    bad = 0
    for d in json.loads(Path(path).read_text())["dungeons"]:
        if do == "draw":
            Path(rest[0]).mkdir(parents=True, exist_ok=True)
            Path(rest[0], d["id"] + ".svg").write_text(svg(d) + "\n")
            continue
        out = faults(d)
        bad += bool(out)
        print(d["id"], "; ".join(out) if out else "no fault" + (f", {len(explore(d, climbing=True))} states played" if "start" in d else ", drawn only"))
        if bare := [f"{a} to {b}" for a, b, _, *how in d.get("links", []) if how == ["oneway"]]:
            print("  these go one way and don't say why (a bolt or a bar is open from both sides once it's been opened):", ", ".join(bare))
        if "start" in d and (miss := skipped(d)):
            print("  the quickest way to the end never enters:", ", ".join(map(str, miss)))
    return bad and 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
