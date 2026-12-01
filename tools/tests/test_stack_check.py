import pathlib
import struct
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import stack_check as sc  # noqa: E402


def make_dll(exports, vdata=None):
    """Minimal PE32+ with one section at rva 0x1000 = file 0x400 holding the export table and data."""
    names = list(exports)
    sec = bytearray(0x600)
    base = 0x1000
    data_off = 0x300
    if vdata:
        sec[data_off:data_off + len(vdata)] = vdata
    nm_off = 0x200
    name_rvas = []
    for n in names:
        name_rvas.append(base + nm_off)
        sec[nm_off:nm_off + len(n) + 1] = n.encode() + b"\0"
        nm_off += len(n) + 1
    fn_t, nm_t, or_t = 0x80, 0xA0, 0xC0
    for i, n in enumerate(names):
        struct.pack_into("<I", sec, fn_t + 4 * i, base + data_off)
        struct.pack_into("<I", sec, nm_t + 4 * i, name_rvas[i])
        struct.pack_into("<H", sec, or_t + 2 * i, i)
    struct.pack_into("<IIIII", sec, 20, len(names), len(names), base + fn_t, base + nm_t, base + or_t)
    pe = 0x40
    hdr = bytearray(0x400)
    hdr[0:2] = b"MZ"
    struct.pack_into("<I", hdr, 0x3C, pe)
    hdr[pe:pe + 4] = b"PE\0\0"
    struct.pack_into("<HHIIIHH", hdr, pe + 4, 0x8664, 1, 0, 0, 0, 240, 0x2022)
    opt = pe + 24
    struct.pack_into("<H", hdr, opt, 0x20B)
    struct.pack_into("<II", hdr, opt + 112, base, 0x60)
    s = opt + 240
    hdr[s:s + 8] = b".rdata\0\0"
    struct.pack_into("<IIII", hdr, s + 8, 0x600, base, 0x600, 0x400)
    return bytes(hdr) + bytes(sec)


def vdata(ind, ex=0, compat=(), name="Test", dv=1):
    b = bytearray(848)
    struct.pack_into("<II", b, 0, dv, 0x01000010)
    b[8:8 + len(name)] = name.encode()
    struct.pack_into("<II", b, 772, ex, ind)
    for i, c in enumerate(compat):
        struct.pack_into("<I", b, 780 + 4 * i, c)
    return bytes(b)


def verdict(tmp_path, exports, vd=None):
    p = tmp_path / "x.dll"
    p.write_bytes(make_dll(exports, vd))
    info, err = sc.analyse_dll(p)
    return sc.judge(info)[0]


def test_pack():
    assert sc.pack_runtime(1, 7, 104) == 0x01070680


def test_version_data_verdicts(tmp_path):
    ok = vdata(sc.F_ADDRLIB | sc.F_STRUCT)
    assert verdict(tmp_path, ["SKSEPlugin_Version"], ok) == "loads"
    assert verdict(tmp_path, ["SKSEPlugin_Version"], vdata(sc.F_SIG)) == "refused"          # structs unsafe
    assert verdict(tmp_path, ["SKSEPlugin_Version"], vdata(sc.F_SIG, ex=sc.FX_NOSTRUCT)) == "loads"
    assert verdict(tmp_path, ["SKSEPlugin_Version"], vdata(0, compat=[sc.pack_runtime(1, 6, 1170)])) == "refused"
    assert verdict(tmp_path, ["SKSEPlugin_Version"], vdata(0, compat=[sc.pack_runtime(1, 7, 104)])) == "loads"


def test_legacy_and_non_plugin(tmp_path):
    assert verdict(tmp_path, ["SKSEPlugin_Query", "SKSEPlugin_Load"]) == "refused"
    assert verdict(tmp_path, ["Foo"]) == "unknown"


def tes4(masters):
    sub = b"".join(b"MAST" + struct.pack("<H", len(m) + 1) + m.encode() + b"\0" + b"DATA" + struct.pack("<H", 8) + bytes(8)
                   for m in masters)
    return b"TES4" + struct.pack("<IIIII", len(sub), 0, 0, 0, 0) + sub


def test_masters_and_conflicts(tmp_path):
    mods = tmp_path / "mods"
    for m in ("a", "b"):
        (mods / m).mkdir(parents=True)
    (mods / "a" / "A.esp").write_bytes(tes4(["Skyrim.esm", "B.esp"]))   # B is later: out of order
    (mods / "b" / "B.esp").write_bytes(tes4(["Missing.esm"]))
    rows = {n: i for n, _, i in sc.master_check(mods, ["a", "b"], ["A.esp", "B.esp"])}
    assert rows["A.esp"] == ["B.esp is later in the load order"]
    assert rows["B.esp"] == ["Missing.esm is missing"]
    (mods / "a" / "d").mkdir()
    (mods / "a" / "d" / "x.hkx").write_text("1")
    (mods / "b" / "D").mkdir()
    (mods / "b" / "D" / "X.hkx").write_text("2")
    assert sc.file_conflicts(mods, ["a", "b"]) == {("a", "b"): ["D/X.hkx"]}


def with_stamp(dll, stamp, mark=True):
    b = bytearray(dll)
    struct.pack_into("<I", b, 0x40 + 8, stamp)
    return bytes(b) + (sc.ADDRLIB_MARK if mark else b"")


def test_commonlib_built_before_the_runtime_family(tmp_path):
    """EM03SpellCrafting.dll (#117): an Address Library DLL built before 1.7 existed is refused on 1.7.104, unless it
    lists the runtime; a DLL built after, or one that does not read the Address Library, is judged as before."""
    vd = vdata(sc.F_SIG, ex=sc.FX_NOSTRUCT)
    p = tmp_path / "x.dll"
    before, after = sc.RUNTIME_FAMILY_FROM[(1, 7)] - 86400, sc.RUNTIME_FAMILY_FROM[(1, 7)] + 86400
    for stamp, mark, want in ((before, True, "refused"), (after, True, "loads"), (before, False, "loads")):
        p.write_bytes(with_stamp(make_dll(["SKSEPlugin_Version"], vd), stamp, mark))
        info, _ = sc.analyse_dll(p)
        assert sc.judge(info, data=p.read_bytes())[0] == want, (stamp, mark)
    listed = vdata(sc.F_SIG, ex=sc.FX_NOSTRUCT, compat=[sc.pack_runtime(1, 7, 104)])
    p.write_bytes(with_stamp(make_dll(["SKSEPlugin_Version"], listed), before))
    info, _ = sc.analyse_dll(p)
    assert sc.judge(info, data=p.read_bytes())[0] == "loads"


# ---- scripts the laid plugins attach (#117) ----

def _w(s):
    return struct.pack("<H", len(s)) + s.encode()


def _script(name, props=()):
    b = _w(name) + b"\0" + struct.pack("<H", len(props))
    for pname, ptype, val in props:
        b += _w(pname) + bytes([ptype, 1]) + val
    return b


def _vmad(scripts, tail=b""):
    return struct.pack("<hhH", 5, 2, len(scripts)) + b"".join(scripts) + tail


def _sub(sig, data):
    return sig + struct.pack("<H", len(data)) + data


def _record(sig, fid, subs):
    body = b"".join(_sub(s, d) for s, d in subs)
    return sig + struct.pack("<IIIIHH", len(body), 0, fid, 0, 44, 0) + body


def _plugin(path, records, masters=("Skyrim.esm",)):
    tes4 = _record(b"TES4", 0, [(b"HEDR", struct.pack("<fII", 1.7, len(records), 0x800))] +
                   [x for m in masters for x in ((b"MAST", m.encode() + b"\0"), (b"DATA", b"\0" * 8))])
    groups = b""
    for sig in sorted({r[0] for r in records}):
        recs = b"".join(_record(s, f, subs) for s, f, subs in records if s == sig)
        groups += b"GRUP" + struct.pack("<I4sIHHI", 24 + len(recs), sig, 0, 0, 0, 0) + recs
    path.write_bytes(tes4 + groups)


def _pex(name, parent):
    strings = [name, parent, ""]
    b = bytes.fromhex("FA57C0DE") + bytes([3, 2]) + struct.pack(">HQ", 1, 0)
    for s in ("src.psc", "user", "machine"):
        b += struct.pack(">H", len(s)) + s.encode()
    b += struct.pack(">H", len(strings)) + b"".join(struct.pack(">H", len(s)) + s.encode() for s in strings)
    b += b"\0" + struct.pack(">H", 0)  # no debug info, no user flags
    b += struct.pack(">HHI", 1, 0, 0) + struct.pack(">H", 1)  # one object: name index 0, size, parent index 1
    return b


def test_vmad_reads_quest_fragments_and_alias_scripts():
    props = [("Count", 3, struct.pack("<i", 2)), ("Names", 12, struct.pack("<I", 1) + _w("x")),
             ("Target", 1, b"\0" * 8)]
    frag = b"\x02" + struct.pack("<H", 1) + _w("QF_Test_01000D62") + \
        struct.pack("<HHi", 10, 0, 0) + b"\x01" + _w("QF_Test_01000D62") + _w("Fragment_0")
    alias = struct.pack("<H", 1) + b"\0" * 8 + struct.pack("<hhH", 5, 2, 1) + _script("TestAliasScript")
    names = sc.vmad_scripts(b"QUST", _vmad([_script("TestQuestScript", props)], frag + alias))
    assert names == ["TestQuestScript", "QF_Test_01000D62", "TestAliasScript"]
    info = b"\x02\x01" + _w("TIF__01000ABC") + b"\x01" + _w("TIF__01000ABC") + _w("Fragment_0")
    assert sc.vmad_scripts(b"INFO", _vmad([], info)) == ["TIF__01000ABC"]


def test_pex_parent():
    assert sc.pex_parent(_pex("HorMCM", "SKI_ConfigBase")) == "ski_configbase"
    assert sc.pex_parent(_pex("Base", "")) == ""


def _stack(tmp_path, laid):
    mods = tmp_path / "mods"
    (mods / "m" / "Scripts").mkdir(parents=True)
    _plugin(mods / "m" / "M.esp", [(b"QUST", 0x02000D62, [(b"EDID", b"MQ\0"),
                                                           (b"VMAD", _vmad([_script("MQScript"), _script("MQOther")]))]),
                                   (b"MGEF", 0x01012345, [(b"VMAD", _vmad([_script("FishScript")]))])],
            masters=("Skyrim.esm", "ccBGSSSE001-Fish.esm"))
    for name, parent in laid.items():
        (mods / "m" / "Scripts" / f"{name}.pex").write_bytes(_pex(name, parent))
    return mods


def test_script_check_finds_a_missing_script_and_a_missing_parent(tmp_path):
    mods = _stack(tmp_path, {"MQScript": "SKI_ConfigBase"})
    out = sc.script_check(mods, ["m"], ["M.esp"], allow={})
    got = {(s, why.split(" (")[0]) for _, s, why in out}
    # FishScript is on a form of a Creation Club master, whose archive the build machine lacks: trusted
    assert got == {("mqother", "not laid"), ("mqscript", "its parent script ski_configbase is not laid")}


def test_script_check_passes_a_laid_chain_and_the_allow_list(tmp_path):
    mods = _stack(tmp_path, {"MQScript": "Quest", "Quest": "Form", "Form": ""})
    assert sc.script_check(mods, ["m"], ["M.esp"], allow={("m.esp", "mqother"): "why"}) == []


def test_papyrus_faults_drop_the_allow_list_and_repeats():
    lines = ['error: Unable to bind script horScriptQuestMCM_lyu to HOR (0507F744) because their base types do not match',
             'warning: Cannot open store for class "UDPlayerAlias", missing file?',
             'warning: Cannot open store for class "UDPlayerAlias", missing file?',
             'warning: Cannot open store for class "qf_caravans_0003acdb", missing file?']
    out = sc.papyrus_faults(lines)
    assert len(out) == 2 and "horScriptQuestMCM_lyu" in out[0] and "UDPlayerAlias" in out[1]
