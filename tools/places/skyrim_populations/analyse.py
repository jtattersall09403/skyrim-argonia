import json, statistics, sys
from .paths import work
from .places import *
# drop soft grid fallback: rebuild with no grid
from . import places
def build2():
    rows=actor_rows()   # ref / lctn / cell
    for r in rows:
        if r["loc"] is None and r["interior"]:
            r["loc"],r["how"]=loc_via_doors(r["cell"])
        r["place"]=None
        if r["loc"]: r["place"]=place_of(r["loc"])
        elif not r["interior"] and r["world"] in WORLDPLACE:
            r["place"]=WORLDPLACE[r["world"]]; r["how"]="world"
        r["person"]=isperson(r["npc"],r["base"])
        f=r["flags"]
        r["excl"]="deleted" if f&0x20 else "disabled" if f&0x800 else "dead" if f&0x200 else None
    return rows
KIND_ORDER=[("LocTypeCity","City"),("LocTypeTown","Town"),("LocTypeOrcStronghold","Orc stronghold"),("LocTypeFarm","Farm"),("LocTypeMine","Mine"),
 ("LocTypeLumberMill","Mill/lumber mill"),("LocTypeInn","Inn (standalone)"),("LocTypeBanditCamp","Bandit camp"),("LocTypeForswornCamp","Forsworn camp"),
 ("LocTypeMilitaryCamp","Military camp"),("LocTypeMilitaryFort","Fort"),("LocTypeGiantCamp","Giant camp"),("DLC2LocTypeRieklingCamp","Riekling camp"),
 ("LocTypeSettlement","Village/settlement"),("LocTypeShip","Ship"),("LocTypeShipwreck","Shipwreck"),("LocTypeStewardsDwelling","Steward dwelling"),
 ("LocTypeHabitation","Habitation (other)"),("LocTypeDwelling","Dwelling (standalone)"),("LocTypeHouse","House"),("LocTypeCastle","Castle"),
 ("LocTypeWarlockLair","Warlock lair"),("LocTypeVampireLair","Vampire lair"),("LocTypeWerewolfLair","Werewolf lair"),("LocTypeDragonPriestLair","Dragon priest lair"),
 ("LocTypeHagravenNest","Hagraven nest"),("LocTypeFalmerHive","Falmer hive"),("LocTypeDwarvenAutomatons","Dwemer ruin"),("LocTypeDraugrCrypt","Draugr crypt"),("LocTypeDungeon","Dungeon (other)"),("LocTypeTemple","Temple"),("LocTypeGuild","Guild"),("LocTypeJail","Jail"),("LocTypeBarracks","Barracks")]
def kind(l):
    k=kws(l)
    for kw,name in KIND_ORDER:
        if kw in k: return name
    return None
HOSTILE_F=("Bandit","Forsworn","Vigilant","Thalmor","Falmer","Dremora","Vampire","Necro","Warlock","Draugr","Silver","Witchblade","Hagraven","Werewolf","Smuggler")
def chain_ids(n):
    ids=[n["edid"] or ""]; t=n["tplt"]; seen=0
    while t and seen<5:
        ids.append(EDID.get(t,"")); t=(NPC.get(t) or {}).get("tplt") if t in NPC else None; seen+=1
    return ids
def role(n,b=None):
    ids=" ".join(chain_ids(n)); fs=[e(f) for f,_ in (eff(b)["facs"] if b else n["facs"])]; fj=" ".join(fs); cls=e(n["cls"]) or ""
    if "Bandit" in fj or "Bandit" in ids or "Blackblood" in ids: return "bandit"
    if any(x in fj+ids for x in ("Forsworn","Vigilant","Thalmor","Falmer","Dremora","Vampire","Necromancer","Warlock","Werewolf","Witchblade","Hagraven","Draugr")) : return "hostile-other"
    if "CWSoldier" in fj or "CWFieldCO" in fj or "CWSoldier" in ids or "Soldier" in cls or "Soldier" in ids: return "soldier"
    if "IsGuardFaction" in fj or "Guard" in ids or cls.startswith("Guard") or "GuardDialogueFaction" in fj: return "guard"
    return "resident"
def main():
    rows=build2()
    P=collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        if not r["person"] or r["excl"] or not r["place"]: continue
        r["role"]=role(r["npc"],r["base"])
        P[r["place"]]["rows"].append(r)
    # sizes
    cellplace={}
    for c in DB["CELL"]:
        l=CELLLOC.get(c)
        if l is None: l,_=loc_via_doors(c) if cell_is_int(c) else (None,None)
        if l: cellplace[c]=place_of(l)
    ext_cells=collections.Counter(); int_cells=collections.Counter(); doors=collections.Counter()
    for c,p in cellplace.items():
        (int_cells if cell_is_int(c) else ext_cells)[p]+=1
    for cell,dc,k in DOORS:
        p=cellplace.get(cell)
        if p and cell_is_int(cell)==False and dc and cell_is_int(dc): doors[p]+=1
    out=[]
    for p,v in P.items():
        rs=v["rows"]; kd=kind(p)
        if not kd: continue
        g=collections.Counter(r["role"] for r in rs)
        ext=sum(1 for r in rs if not r["interior"])
        named=sum(1 for r in rs if r["npc"]["named"] and r["npc"]["unique"])
        tpl=sum(1 for r in rs if r["npc"]["tplt"] and EDID.get(r["npc"]["tplt"],"").startswith(("Lvl","LChar","Enc","Encounter")) or (r["npc"]["tplt"] and "Lvl" in EDID.get(r["npc"]["tplt"],"")))
        gated=sum(1 for r in rs if r["xesp"])
        out.append(dict(place=e(p),kind=kd,world=e(rs[0]["world"]) if rs[0]["world"] else None,total=len(rs),ext=ext,int=len(rs)-ext,
            guard=g["guard"],soldier=g["soldier"],bandit=g["bandit"],hostile_other=g["hostile-other"],resident=g["resident"],
            named=named,levelled_spawns=tpl,gated=gated,doors=doors[p],int_cells=int_cells[p],ext_cells=ext_cells[p],kw=sorted(x for x in kws(p) if "LocType" in x)[:4],
            ancestors=[e(a) for a in anc(p)[1:3]]))
    json.dump(out,open(work()/"places.json","w"),indent=1)
    print(len(out))
