import json
import struct

from tools.newworld.ecology import critter_audit as A


class Rec:
    def __init__(self, formid, edid=None, script=None, subs=(), flags=0, props=b""):
        self.formid, self.edid, self.flags = formid, edid, flags
        self.subs = list(subs)
        if script:
            v = struct.pack("<hhH", 5, 2, 1) + struct.pack("<H", len(script)) + script.encode() + b"\0" + props
            self.subs.append(("VMAD", v))

    def sub(self, s):
        return next((d for k, d in self.subs if k == s), None)

    def all(self, s):
        return [d for k, d in self.subs if k == s]


class P:
    def __init__(self, recs):
        self.recs = recs

    def records(self, sig):
        return self.recs.get(sig, [])


def crit_types(fl):
    return struct.pack("<H", 12) + b"CritterTypes" + b"\x01\x01" + struct.pack("<I", fl) + b"\xff\xff\0\0"


def skyrim(ref_subs=(("NAME", struct.pack("<I", 0x10)), ("DATA", b"\0" * 24)), flags=0):
    return P({"ACTI": [Rec(0x10, "critterSpawnInsects_Bees", "critterspawn", props=crit_types(0x30)),
                       Rec(0x20, "Firefly", "Firefly"), Rec(0x40, "FXbird", "FXfakeCritterScript")],
              "FLST": [Rec(0x30, subs=[("LNAM", struct.pack("<I", 0x20))])],
              "REFR": [Rec(0x100, subs=list(ref_subs), flags=flags)]})


def test_spawners_pass_a_lone_critter_goes_through_a_spawner_and_an_unplaced_script_fails():
    mod = P({"ACTI": [Rec(0x1, "FleshFly", "Firefly"), Rec(0x2, "Odd", "OddScript"), Rec(0x3, "Bare")]})
    read = lambda name, sigs: skyrim() if name == "Skyrim.esm" else mod
    rows, faults = A.audit(["Skyrim.esm:critterSpawnInsects_Bees", "M.esp:FleshFly", "M.esp:Odd", "M.esp:Bare"], read)
    by = {r["base"]: r for r in rows}
    assert by["Skyrim.esm:critterSpawnInsects_Bees"]["skyrim_refs"] == 1
    assert by["M.esp:FleshFly"]["via"] == A.SPAWNER and not any("FleshFly" in f for f in faults)
    assert any("M.esp:Odd" in f and "never places" in f for f in faults)
    assert any("M.esp:Bare" in f and "no script" in f for f in faults)


def test_a_field_every_skyrim_reference_carries_and_ours_lack_fails():
    linked = (("NAME", struct.pack("<I", 0x10)), ("DATA", b"\0" * 24), ("XLKR", b"\0" * 8))
    rows, faults = A.audit(["Skyrim.esm:critterSpawnInsects_Bees"], lambda n, s: skyrim(linked))
    assert any("XLKR" in f for f in faults)


def test_run_caches_against_the_bases(tmp_path):
    (tmp_path / "ecology" / "critters").mkdir(parents=True)
    (tmp_path / "ecology" / "critters" / "cy+000.jsonl").write_text(json.dumps({"base": "Skyrim.esm:critterSpawnInsects_Bees"}) + "\n")
    calls = []
    read = lambda n, s: calls.append(n) or skyrim()
    assert A.run(tmp_path, read) == A.run(tmp_path, read) and calls == ["Skyrim.esm", "Skyrim.esm"][:len(calls)]
    assert len(calls) == 2                      # Skyrim.esm and the base's plugin, once: the second run is the cache
