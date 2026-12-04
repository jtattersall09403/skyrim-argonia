import json
from .hostile import *
from .paths import work
def main():
    rows=load_rows()
    out={}
    P=[r for r in rows if r["person"] and not r["excl"]]
    out["persons_total"]=len(P)
    out["persons_placed"]=sum(1 for r in P if r["place"])
    out["persons_unresolved"]=sum(1 for r in P if not r["place"])
    out["persons_unres_ext"]=sum(1 for r in P if not r["place"] and not r["interior"])
    ag=collections.Counter(); rad=collections.Counter()
    for r in P:
        if not r["place"]: continue
        ef=eff(r["base"]); a=ef["aggr"] or 0
        ag[AG[a]]+=1
        if ef["aggro"][0]: rad[AG[a]]+=1
    out["aggr"]=dict(ag); out["radius"]=dict(rad); out["radius_total"]=sum(rad.values())
    t=collections.defaultdict(collections.Counter)
    for r in P:
        if not r["place"]: continue
        kd=kind2(r["place"]) or "Unkeyed"
        v=r["verdict"]; ef=eff(r["base"])
        if v.startswith("attacks"): c="attack"
        elif ef["aggro"][0] and (ef["aggr"] or 0)<=1: c="radius"
        elif v=="aggressive-neutral": c="neutral"
        elif v=="ally": c="ally"
        else: c="calm"
        t[kd][c]+=1
    out["tab"]={k:dict(v) for k,v in t.items()}
    settled=["Town (small)","Town (hold capital)","Village/settlement","Farm","Mill/lumber mill","Inn (standalone)","Mine"]
    agg=collections.Counter()
    for k in settled:
        for c,n in t[k].items(): agg[c]+=n
    out["settled"]=dict(agg)
    json.dump(out,open(work()/"calc3.json","w"),indent=1)
    print(json.dumps(out,indent=1)[:3000])
