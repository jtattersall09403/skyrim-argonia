"""Our generic scripts' event handlers (papyrus/*.psc) cost the game nothing they need not: the game queues a stack for
every event a script attached to a reference handles, so a handler that waits or loops piles stacks up, and an event a
cloak or a hit raises many times a second belongs only to the script of the aliases that listen for it (walk
2026-12-09: 990 suspended stacks of ARG_AliasEffects.OnMagicEffectApply on one person's three watch aliases, from the
alarm cloak's pulse, starved every other script)."""
import re
from pathlib import Path

PAPYRUS = Path(__file__).resolve().parents[2] / "papyrus"
# events the game raises over and over on a reference (an effect applied by a cloak's pulse, each hit)
FREQUENT = {"onmagiceffectapply", "onhit"}
# scripts on every alias a quest form makes (the watch's, the triggers', the waits'): none hears a frequent event
EVERY_ALIAS = {"ARG_AliasEffects", "ARG_QuestStages", "ARG_LineEffects"}


def handlers(src: str):
    """(event name, its body, the state it is in or '') for each Event of a script."""
    state = ""
    out, cur, body = [], None, []
    for ln in src.splitlines():
        t = ln.strip().split(";")[0].strip()
        low = t.lower()
        if low.startswith("state ") or low.startswith("auto state "):
            state = t.split()[-1]
        elif low == "endstate":
            state = ""
        elif low.startswith("event "):
            cur, body = re.match(r"event\s+(\w+)", t, re.I).group(1), []
        elif low == "endevent" and cur:
            out.append((cur, body, state))
            cur = None
        elif cur:
            body.append(t)
    return out


# a handler the game runs once: the opening's race menu, which waits for the menu to close (its update is single)
ONCE = {("ANW_TravelGive", "OnUpdate")}


def test_no_handler_waits_or_loops_without_a_state_gate():
    """A wait, or a loop with no bound (a While whose condition counts nothing), only in a handler that a state gates
    (GoToState first, or inside a State), so an event that comes again while it runs is dropped, never queued."""
    bad = []
    for f in sorted(PAPYRUS.glob("*.psc")):
        for ev, body, state in handlers(f.read_text(errors="replace")):
            code = [b for b in body if b]
            gated = bool(state) or bool(code) and code[0].lower().startswith("gotostate(") or (f.stem, ev) in ONCE
            waits = any(re.search(r"\bwait\s*\(", b, re.I) for b in code)
            unbounded = any(re.match(r"while\b", b, re.I) and not re.search(r"<|>|\.length|!=", b, re.I) for b in code)
            if not gated and (waits or unbounded):
                bad.append(f"{f.name} {ev}")
    assert not bad, f"an event handler that waits or loops with no state gate: {bad}"


def test_frequent_events_are_heard_only_by_the_scripts_that_listen_for_them():
    bad = []
    for f in sorted(PAPYRUS.glob("*.psc")):
        if f.stem in EVERY_ALIAS:
            bad += [f"{f.name} {ev}" for ev, _, _ in handlers(f.read_text(errors="replace")) if ev.lower() in FREQUENT]
    assert not bad, f"a script on every alias hears an event the game raises many times a second: {bad}"
    cast = handlers((PAPYRUS / "ARG_AliasCastEffects.psc").read_text())
    assert [s for ev, _, s in cast if ev == "OnMagicEffectApply"] == ["", "Busy"]
