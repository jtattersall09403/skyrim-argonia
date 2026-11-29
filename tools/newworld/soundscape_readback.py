"""Read back the alarm and soundscape records of a built ESM against the atmosphere spec they came from: the air
predator keyword, the hush global and its script effect, the twelve call effects with their air conditions, the hushed
sound copies gated on the hush (their loops on the slow envelope), our pieces' variance and output models.

    python3 tools/newworld/soundscape_readback.py <ArgoniaNewWorld.esm> <atmosphere.json>   # PASS/FAIL per line

Run it over `ArgoniaPlugin atmos sample` (the atmosphere and alarm records alone, off the game) or the world file."""
import json, struct, sys, zlib

esm, spec = sys.argv[1], json.load(open(sys.argv[2]))
b = open(esm, 'rb').read()
recs = {}


def subs(d):
    r, i = [], 0
    while i < len(d):
        n = d[i:i + 4].decode('latin1'); s = struct.unpack_from('<H', d, i + 4)[0]
        r.append((n, d[i + 6:i + 6 + s])); i += 6 + s
    return r


def walk(o, end):
    while o < end:
        t = b[o:o + 4]
        if t == b'GRUP':
            sz = struct.unpack_from('<I', b, o + 4)[0]; walk(o + 24, o + sz); o += sz
        else:
            sz, fl, fid = struct.unpack_from('<III', b, o + 4); d = b[o + 24:o + 24 + sz]
            if fl & 0x40000:
                d = zlib.decompress(d[4:])
            s = subs(d)
            ed = next((v[:-1].decode('latin1') for n, v in s if n == 'EDID'), '')
            recs[fid & 0xFFFFFF] = (t.decode(), ed, s)
            o += 24 + sz


hdr = 24 + struct.unpack_from('<I', b, 4)[0]
walk(hdr, len(b))
by = {ed: (fid, t, s) for fid, (t, ed, s) in recs.items()}
ok = lambda c, m: print(("PASS " if c else "FAIL ") + m)

def ctda(s):
    for n, v in s:
        if n == 'CTDA':
            yield v[0] >> 5, struct.unpack_from('<f', v, 4)[0], struct.unpack_from('<H', v, 8)[0], struct.unpack_from('<I', v, 12)[0]

kw_air = by.get('ANW_AlarmPredatorAir'); hush = by.get('ANW_AlarmHush'); he = by.get('ANW_AlarmHushEffect')
ok(kw_air and kw_air[1] == 'KYWD', f"keyword ANW_AlarmPredatorAir present (KYWD {kw_air and hex(kw_air[0])})")
ok(hush and hush[1] == 'GLOB', f"global ANW_AlarmHush present (GLOB {hush and hex(hush[0])})")
ok(he and he[1] == 'MGEF' and b'ANW_GlobalForDuration' in b''.join(v for n, v in he[2] if n == 'VMAD') and b'Held' in b''.join(v for n, v in he[2] if n == 'VMAD'),
   "ANW_AlarmHushEffect: a script effect running ANW_GlobalForDuration with its Held property")
call = by['ANW_AlarmCall']
effs, cur = [], None
for n, v in call[2]:
    if n == 'EFID':
        cur = [struct.unpack('<I', v)[0] & 0xFFFFFF, None, []]; effs.append(cur)
    elif n == 'EFIT' and cur:
        cur[1] = struct.unpack_from('<III', v)
    elif n == 'CTDA' and cur:
        cur[2].append(v)
names = [recs[e[0]][1] for e in effs]
calls = [x for x in names if x.startswith('ANW_AlarmCall_')]
ok(len(calls) == 12, f"{len(calls)} call effects: {sorted(calls)}")
ok('ANW_AlarmHushEffect' in names and 'ANW_AlarmCooldownEffect' in names, "the call spell holds the hush and cooldown effects")
hx = effs[names.index('ANW_AlarmHushEffect')]
ok(hx[1][2] == spec['alarm']['hush_s'], f"hush lasts {hx[1][2]} s (spec {spec['alarm']['hush_s']})")
air_id = kw_air[0] & 0xFFFFFF
for nm, e in zip(names, effs):
    if not nm.startswith('ANW_AlarmCall_'):
        continue
    v = nm[len('ANW_AlarmCall_'):].replace('_Script', '')
    want = None if v == 'night' else (1.0 if v == 'aerial' else 0.0)
    got = [struct.unpack_from('<f', c, 4)[0] for c in e[2] if struct.unpack_from('<H', c, 8)[0] == 560 and struct.unpack_from('<I', c, 12)[0] & 0xFFFFFF == air_id]
    if want is None:
        ok(not got, f"{nm}: no air condition (night)")
    else:
        ok(got == [want], f"{nm}: HasKeyword ANW_AlarmPredatorAir == {want:g}")
hush_id = hush[0] & 0xFFFFFF
hushed = [(ed, s) for fid, (t, ed, s) in recs.items() if t == 'SNDR' and ed.endswith('_hush')]
want = [c for c in spec['sound_copies'] if c.get('hush')]
gated = [ed for ed, s in hushed if any(f == 74 and p & 0xFFFFFF == hush_id and comp == 0.0 for _, comp, f, p in ctda(s))]
ok(len(gated) == len(hushed) == len(want), f"{len(gated)} hushed sound copies gated on ANW_AlarmHush == 0 (spec {len(want)})")
loops = [ed for ed, s in hushed if any(n == 'LNAM' and v[1] != 0 for n, v in s)]
env = [ed for ed, s in hushed if any(n == 'LNAM' and v[1] == 0x20 for n, v in s)]
ok(env == loops and env, f"hushed loops on the slow envelope: {len(env)} of {len(loops)} hushed loops (the other {len(hushed)-len(loops)} are one-shots)")
for p in spec['sound_pieces']:
    fid, t, s = by[p['edid']]
    bn = next(v for n, v in s if n == 'BNAM'); fv, dbv = struct.unpack_from('<bB', bn, 1)[0], bn[3]
    on = struct.unpack('<I', next(v for n, v in s if n == 'ONAM'))[0]
    good = fv == p['freq_variance_pct'] and dbv == p['db_variance'] and (p['output'] is None or on == 0xE670D)
    ok(good, f"{p['edid']}: pitch {fv} %, volume {dbv} dB, output {hex(on)}")
for v in ('aerial', 'wetland'):
    fid, t, s = by[f'ANW_AlarmSnd_{v}']
    on = struct.unpack('<I', next(x for n, x in s if n == 'ONAM'))[0]
    bn = next(x for n, x in s if n == 'BNAM')
    ok((on == 0xB6464) if v == 'aerial' else (on == 0xB6465), f"ANW_AlarmSnd_{v}: output {hex(on)}, pitch {struct.unpack_from('<b', bn, 1)[0]} %, volume {bn[3]} dB")
