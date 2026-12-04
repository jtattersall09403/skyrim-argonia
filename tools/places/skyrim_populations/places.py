from .model import *
SETTLE=["LocTypeCity","LocTypeTown","LocTypeSettlement","LocTypeOrcStronghold"]
OTHER=["LocTypeFarm","LocTypeMine","LocTypeLumberMill","LocTypeInn","LocTypeBanditCamp","LocTypeMilitaryCamp","LocTypeMilitaryFort","LocTypeGiantCamp","LocTypeForswornCamp","LocTypeHabitation","LocTypeDwelling","LocTypeShip","LocTypeShipwreck","LocTypeStewardsDwelling","LocTypeHouse","LocTypeCastle","LocTypeTemple","LocTypeGuild","DLC2LocTypeRieklingCamp","LocTypeJail","LocTypeBarracks","LocTypeWarlockLair","LocTypeVampireLair","LocTypeWerewolfLair","LocTypeDragonPriestLair","LocTypeHagravenNest","LocTypeFalmerHive","LocTypeDwarvenAutomatons","LocTypeDraugrCrypt","LocTypeDungeon"]
def kws(l): return set(LOC[l]["kw"]) if l in LOC else set()
def place_of(loc):
    ch=anc(loc)
    top=None
    for l in ch:
        if kws(l)&set(SETTLE): top=l
    if top: return top
    for l in reversed(ch):
        if kws(l)&set(OTHER): return l
    return ch[-1] if ch else None
def ptype(l):
    k=kws(l)
    for t in SETTLE+OTHER:
        if t in k: return t
    return None
# actor -> location
ACPR={}  # ref -> loc
for k,l in LOC.items():
    d=l["d"]
    for sig in("ACPR","ACUN","LCPR","LCUN"):
        pass
    for v in l["s"].get("ACPR",[]):
        ACPR[ref(d,v,0)]=ref(d,v,4)
    for v in l["s"].get("ACUN",[]):
        ACPR[ref(d,v,4)]=ref(d,v,8)
CELLLOC={}
for k,d in DB["CELL"].items():
    s=sd(d)
    if "XLCN" in s: CELLLOC[k]=ref(d,s["XLCN"][0])
def actor_rows():
    rows=[]
    for k,d in DB["ACHR"].items():
        s=sd(d); b=ref(d,s["NAME"][0]); n=npc(b)
        if not n: continue
        cell,world,pers=DB["CTX"][k]
        cd=DB["CELL"].get(cell,{}); cs=sd(cd) if cd else {}
        interior=bool(cs.get("DATA") and cs["DATA"][0][0]&1)
        loc=None; how=None
        if "XLCN" in s: loc=ref(d,s["XLCN"][0]); how="ref"
        elif k in ACPR: loc=ACPR[k]; how="lctn"
        elif cell in CELLLOC: loc=CELLLOC[cell]; how="cell"
        if loc and loc[1]==0: loc=None
        rows.append(dict(key=k,base=b,npc=n,cell=cell,world=world,interior=interior,loc=loc,how=how,flags=d["flags"],
                         xesp="XESP" in s,pers=pers,ow=ref(d,s["XOWN"][0]) if "XOWN" in s else None))
    return rows

# door graph between cells (REFR with XTEL)
DOORS=[]  # (cell, destcell, refkey)
ADJ=collections.defaultdict(set)
for k,d in DB["REFR"].items():
    s=sd(d)
    if "XTEL" not in s: continue
    dest=ref(d,s["XTEL"][0],0)
    cell=DB["CTX"][k][0]
    dc=DB["CTX"].get(dest,(None,))[0]
    DOORS.append((cell,dc,k))
    if cell and dc: ADJ[cell].add(dc); ADJ[dc].add(cell)
def cell_is_int(c):
    cd=DB["CELL"].get(c)
    if not cd: return None
    s=sd(cd); return bool(s.get("DATA") and s["DATA"][0][0]&1)
def cell_grid(c):
    cd=DB["CELL"].get(c); s=sd(cd) if cd else {}
    if "XCLC" in s: return struct.unpack_from("<ii",s["XCLC"][0],0)
def loc_via_doors(cell,maxhop=3):
    seen={cell};fr=[cell]
    for h in range(maxhop):
        nx=[]
        for c in fr:
            for n in sorted(ADJ.get(c,()),key=str):
                if n in seen: continue
                seen.add(n);nx.append(n)
                if n in CELLLOC: return CELLLOC[n],"door"
        fr=nx
    return None,None
GRIDLOC=collections.defaultdict(dict)
for c,l in CELLLOC.items():
    g=cell_grid(c)
    if g and DB["CELL"][c].get("world"): GRIDLOC[DB["CELL"][c]["world"]][g]=l
def loc_via_grid(world,g,r=2):
    best=None
    for (x,y),l in GRIDLOC.get(world,{}).items():
        dd=max(abs(x-g[0]),abs(y-g[1]))
        if dd<=r and (best is None or dd<best[0]): best=(dd,l)
    return (best[1],"grid") if best else (None,None)
def actor_rows2():
    rows=actor_rows()
    for r in rows:
        if r["loc"] is None:
            if r["interior"]:
                r["loc"],r["how"]=loc_via_doors(r["cell"])
            else:
                g=cell_grid(r["cell"])
                if g: r["loc"],r["how"]=loc_via_grid(r["world"],g,0)
                if r["loc"] is None and g: r["loc"],r["how"]=loc_via_grid(r["world"],g,1)
    return rows

WORLDPLACE={}
def _wp():
    cnt=collections.defaultdict(collections.Counter)
    for c,l in CELLLOC.items():
        w=DB["CELL"][c].get("world")
        if w and not cell_is_int(c): cnt[w][place_of(l)]+=1
    for w,cn in cnt.items():
        if len(cn)==1 or cn.most_common(1)[0][1]>=0.8*sum(cn.values()): WORLDPLACE[w]=cn.most_common(1)[0][0]
_wp()
def isperson(n,b=None):
    r=eff(b)["race"] if b else n["race"]
    return "ActorTypeNPC" in RACE.get(r,set()) and "Manakin" not in (e(r) or "")
def build():
    rows=actor_rows2()
    for r in rows:
        r["place"]=None
        if r["loc"]: r["place"]=place_of(r["loc"])
        elif not r["interior"] and r["world"] in WORLDPLACE:
            r["place"]=WORLDPLACE[r["world"]]; r["how"]="world"
        r["person"]=isperson(r["npc"],r["base"])
        f=r["flags"]
        r["excl"]="deleted" if f&0x20 else "disabled" if f&0x800 else "dead" if f&0x200 else None
    return rows
