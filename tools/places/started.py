"""Every function that has started in this process since the place tools were first imported (tools/places/__init__.py).

The kept rows (tools/places/draft/rowcache.py) leave out a function that has never run: nothing a row reads can have come
from it. Python 3.13 shows that in a function's own bytecode; 3.12, the build machine's, does not, so it is watched here
from the start. Each function is seen once and then switched off, so it costs nothing after its first call."""
import sys

EVER: set = set()        # (file, function) of each that started
BEFORE: set = set()      # the files loaded before the watch began: what ran of them is not known
on = False
_ONCE = getattr(getattr(sys, "monitoring", None), "DISABLE", None)      # switch the event off for this function
_TOOL = 3                # a sys.monitoring tool id of our own; rowcache has 4


def _start(code, _offset, ever=EVER, once=_ONCE):      # its own names: a module's are gone while Python shuts down
    ever.add((code.co_filename, code.co_qualname.split(".<locals>")[0]))
    return once


def watch() -> None:
    global on
    mon = getattr(sys, "monitoring", None)
    if on or mon is None or mon.get_tool(_TOOL) is not None:
        return
    BEFORE.update(f for m in list(sys.modules.values()) if isinstance(f := getattr(m, "__file__", None), str))
    mon.use_tool_id(_TOOL, "argonia started")
    mon.register_callback(_TOOL, mon.events.PY_START, _start)
    mon.set_events(_TOOL, mon.events.PY_START)
    on = True
