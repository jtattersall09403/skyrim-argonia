import json, statistics as st, collections, csv
from .paths import work
SKIP={"Special: Helgen (opening scene)","Special: guild sanctuary"}
HOSTILE_T={"Bandit camp","Forsworn camp"}
SMALL_WORK=("Farm","Mill/lumber mill","Mine","Inn (standalone)","Hunter camp","Fisher camp")
POOL_KEY="POOL small work place (farm, mill, mine, inn, hunter, fisher)"
def q(L,p):
    L=sorted(L)
    if len(L)==1: return L[0]
    k=(len(L)-1)*p; f=int(k); c=min(f+1,len(L)-1); return L[f]+(L[c]-L[f])*(k-f)
def stats(L): return dict(n=len(L),min=min(L),med=st.median(L),mean=round(st.mean(L),1),max=max(L),q25=q(L,.25),q75=q(L,.75))
def load():
    """Read places2.json from the work folder; return (by kind, TYPES)."""
    o=json.load(open(work()/"places2.json"))
    by=collections.defaultdict(list)
    for x in o:
        if x["kind"] in SKIP: continue
        by[x["kind"]].append(x)
    TYPES={}
    for k,v in by.items():
        key="occupants" if k in HOSTILE_T else "people"
        TYPES[k]=dict(metric=key,**stats([x[key] for x in v]),ext=stats([x["occupants_ext" if key=="occupants" else "people_ext"] for x in v]),
            gs=stats([x["guard"]+x["soldier"] for x in v]),doors=stats([x["doors"] for x in v]),ints=stats([x["int_cells"] for x in v]),extc=stats([x["ext_cells"] for x in v]))
    pool=[x for k in SMALL_WORK for x in by[k]]
    TYPES[POOL_KEY]=dict(metric="people",**stats([x["people"] for x in pool]),ext=stats([x["people_ext"] for x in pool]))
    return by,TYPES
def main():
    by,TYPES=load()
    for k,v in TYPES.items(): print(k,{a:b for a,b in v.items() if a in("metric","n","min","q25","med","mean","q75","max")})
    with open(work()/"skyrim_places.csv","w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["kind","place","plugin","people_at_start","people_exterior","guards","soldiers","residents","named_unique","hostile_spawns","occupants_all","occupants_exterior","enterable_doors","interior_cells","exterior_cells","quest_gated_dropped"])
        for k,v in sorted(by.items()):
            for x in sorted(v,key=lambda x:x["place"]): w.writerow([k,x["place"],x["plugin"],x["people"],x["people_ext"],x["guard"],x["soldier"],x["resident"],x["named"],x["hostile"],x["occupants"],x["occupants_ext"],x["doors"],x["int_cells"],x["ext_cells"],x["quest_gated_dropped"]])
