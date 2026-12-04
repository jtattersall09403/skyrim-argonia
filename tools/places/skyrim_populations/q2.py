import json, collections, statistics as st
from .paths import work, db_dir
from .report_data import load
POOL="POOL small work place (farm, mill, mine, inn, hunter, fisher)"
def analog(r):
    k,sym,d,stt=r["place_kind_id"],r["symbol_id"],DISP.get(r["id"]),r["status"]
    if k=="city": return "City" if sym in("settlement.metropolis","settlement.large-city") else "Town (hold capital)"
    if k=="town": return "Town (small)"
    if k in("village","hamlet"): return "Village/settlement"
    if k=="outpost": return "Military camp" if stt=="garrisoned" else POOL
    if k=="tribal-camp": return "Bandit camp" if d=="hostile" else "Orc stronghold"
    if k=="outlaw-camp" or k=="cave" or k=="belvedere": return "Bandit camp"
    if k=="mine" or k=="quarry": return "Mine"
    if k in("farm","estate","homestead"): return "Farm"
    if k=="logging-camp": return "Mill/lumber mill"
    if k in("ferry","lighthouse","station","peak"): return POOL
    if k in("fort","keep","prison"): return "Fort"
    return None

DISP={}
def main():
    global DISP
    by,TYPES=load()
    DB=db_dir()
    rows=[json.loads(l) for l in open(DB/"place.jsonl")]
    DISP={json.loads(l)["place_id"]:json.loads(l)["disposition_id"] for l in open(DB/"place_danger.jsonl")}
    out=[]
    for r in rows:
        if r["population"]<=0: continue
        a=analog(r)
        if not a: out.append((r["id"],r["name"],r["place_kind_id"],r["population"],None)); continue
        t=TYPES[a]
        out.append((r["id"],r["name"],r["place_kind_id"],r["population"],a,t["min"],t["med"],t["max"],t["q75"]))
    json.dump(out,open(work()/"q2.json","w"))
    if True:
        print(len(out))
        agg=collections.defaultdict(list)
        for x in out: agg[(x[2],x[4])].append(x)
        for (k,a),v in sorted(agg.items(),key=lambda kv:-len(kv[1])):
            pops=[x[3] for x in v]; t=TYPES.get(a,{})
            ex=[x for x in v if a and x[3]>x[7]]
            print(f"{k:13s} -> {str(a)[:30]:30s} n={len(v):2d} ours {min(pops)}/{st.median(pops):g}/{max(pops)}  skyrim min/med/q75/max {t.get('min')}/{t.get('med')}/{t.get('q75')}/{t.get('max')}  over max: {len(ex)}")