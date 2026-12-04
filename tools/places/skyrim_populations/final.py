import json, re
from .paths import work
from .analyse import *
from . import places
HOLDS=("LocTypeHold","LocTypeHoldMajor","LocTypeHoldMinor")
def place_of2(loc):
    ch=anc(loc)
    p=place_of(loc)
    if p and kind(p): return p
    # unkeyed: topmost ancestor that is not a hold and not the root
    cand=[l for l in ch if LOC[l]["parent"] and not (kws(l)&set(HOLDS)) ]
    return cand[-1] if cand else None
CAPITALS={"DawnstarLocation","FalkreathLocation","MorthalLocation","WinterholdLocation"}
NAME_RULES=[("Mine",r"Mine|Sinkhole"),("Mill/lumber mill",r"Mill"),("Inn (standalone)",r"Inn(Exterior)?Location$"),("Farm",r"Farm"),
            ("Hunter camp",r"Hunter(s)?(Rest|Shack|Camp)|HunterShack|CliffsideRetreat|Hunters?Lodge"),("Fisher camp",r"Crabber|Fisher|Shanty")]
def kind2(p):
    n=EDID.get(p) or ""
    k=kind(p)
    if "LocTypeBanditCamp" in kws(p): return "Bandit camp"
    if n=="AbandonedShackLocation": return "Dwelling (standalone)"
    if n=="GoldenglowEstateLocation": return "Estate (thieves' mercenaries)"
    if n=="WinterholdCollegeLocation": return "College/guild hall"
    if k in (None,"Village/settlement","Habitation (other)","Dwelling (standalone)","Steward dwelling","House"):
        for kd,pat in NAME_RULES:
            if re.search(pat,n): return kd
    if n=="NightgateInnExteriorLocation": return "Inn (standalone)"
    if n=="HelgenLocation": return "Special: Helgen (opening scene)"
    if n=="DLC2ThirskUnifyingDummyLocation": return "Village/settlement"
    if n=="OldHroldanLocation": return "Inn (standalone)"
    if n=="FrokisShackLocation": return "Hunter camp"
    if n in ("DarkBrotherhoodSanctuaryLocation","DawnstarSanctuaryLocation"): return "Special: guild sanctuary"
    if k=="Town" and n in CAPITALS: return "Town (hold capital)"
    if k=="Town": return "Town (small)"
    return k
def alle(r):
    ids=" ".join(chain_ids(r["npc"]))+" "+" ".join(e(f) or "" for f,_ in eff(r["base"])["facs"])
    if "Imperial" in ids and "Sons" not in ids and "Stormcloak" not in ids: return "imp"
    if ("Sons" in ids or "Stormcloak" in ids) and "Imperial" not in ids: return "sons"
    return None
def main():
    rows=build2()
    for r in rows:
        r["place"]=None
        if r["loc"]: r["place"]=place_of2(r["loc"])
        if (r["place"] is None or not kind(r["place"]) and not kind2(r["place"])) and r["cell"] in CELLLOC and r["how"]=="ref":
            q=place_of2(CELLLOC[r["cell"]])
            if q: r["place"]=q
        if r["place"] is None and not r["loc"]:
          if not r["interior"] and r["world"] in WORLDPLACE: r["place"]=WORLDPLACE[r["world"]]
    P=collections.defaultdict(list)
    for r in rows:
        if r["person"] and not r["excl"] and r["place"]:
            r["role"]=role(r["npc"],r["base"]); P[r["place"]].append(r)
    cellplace={}
    for c in DB["CELL"]:
        l=CELLLOC.get(c)
        if l is None and cell_is_int(c): l,_=loc_via_doors(c)
        if l: cellplace[c]=place_of2(l)
    ext_cells=collections.Counter(); int_cells=collections.Counter(); doors=collections.Counter()
    for c,p in cellplace.items(): (int_cells if cell_is_int(c) else ext_cells)[p]+=1
    for cell,dc,k in DOORS:
        if cell_is_int(cell)==False and dc and cell_is_int(dc) and cellplace.get(dc): doors[cellplace[dc]]+=1
    out=[]
    for p,rs in P.items():
        kd=kind2(p)
        if not kd: kd="Unkeyed: "+("bandit" if sum(r["role"]=="bandit" for r in rs)>len(rs)/2 else "other")
        hostile=[r for r in rs if r["role"] in("bandit","hostile-other")]
        non=[r for r in rs if r["role"] not in("bandit","hostile-other")]
        un=[r for r in non if not r["xesp"]]
        gt=[r for r in non if r["xesp"]]
        imp=[r for r in gt if alle(r)=="imp"]; sons=[r for r in gt if alle(r)=="sons"]
        cw=imp if len(imp)>=len(sons) else sons
        start=un+cw
        def cnt(L,f=lambda r:True): return sum(1 for r in L if f(r))
        g=collections.Counter(r["role"] for r in start)
        named=cnt(start,lambda r:r["npc"]["named"] and r["npc"]["unique"])
        out.append(dict(place=EDID.get(p),kind=kd,world=e(rs[0]["world"]) if rs[0]["world"] else None,
            people=len(start),people_ext=cnt(start,lambda r:not r["interior"]),people_int=cnt(start,lambda r:r["interior"]),
            guard=g["guard"],soldier=g["soldier"],resident=g["resident"],named=named,
            hostile=len(hostile),hostile_ext=cnt(hostile,lambda r:not r["interior"]),
            occupants=len(start)+len(hostile),occupants_ext=cnt(start,lambda r:not r["interior"])+cnt(hostile,lambda r:not r["interior"]),
            all_refs_nonhostile=len(non),quest_gated_dropped=len(gt)-len(cw),
            doors=doors[p],int_cells=int_cells[p],ext_cells=ext_cells[p],
            kw=[x for x in sorted(kws(p)) if "LocType" in x][:5],plugin=LOC[p]["d"]["plug"]))
    json.dump(out,open(work()/"places2.json","w"),indent=1)
    print(len(out))
