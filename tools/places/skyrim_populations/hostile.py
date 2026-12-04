from .final import *
byname={v["edid"]:k for k,v in FACT.items()}
PF=byname["PlayerFaction"]
ENEMY_OF_PLAYER=set()
for k,v in FACT.items():
    for o,m,c in v["rel"]:
        if o==PF and c==1: ENEMY_OF_PLAYER.add(k)
for o,m,c in FACT[PF]["rel"]:
    if c==1: ENEMY_OF_PLAYER.add(o)
FRIEND_OF_PLAYER=set(k for k,v in FACT.items() for o,m,c in v["rel"] if o==PF and c in(2,3))|set(o for o,m,c in FACT[PF]["rel"] if c in (2,3))
AG=["Unaggressive","Aggressive","VeryAggressive","Frenzied"];CF=["Cowardly","Cautious","Average","Brave","Foolhardy"]
def verdict(base):
    ef=eff(base); a=ef["aggr"] or 0
    fs={f for f,_ in ef["facs"]}
    if fs&FRIEND_OF_PLAYER: return "ally"
    if a>=2: return "attacks"
    if a==1 and fs&ENEMY_OF_PLAYER: return "attacks(enemy faction)"
    if a==1: return "aggressive-neutral"
    return "calm"
def load_rows():
    rows=build2()
    for r in rows:
        r["place"]=None
        if r["loc"]: r["place"]=place_of2(r["loc"])
        if r["place"] is None and not r["loc"] and not r["interior"] and r["world"] in WORLDPLACE: r["place"]=WORLDPLACE[r["world"]]
        if r["person"] and not r["excl"]: r["role"]=role(r["npc"],r["base"]); r["verdict"]=verdict(r["base"])
    return rows
def dump(rows,name,allrefs=False):
    for r in rows:
        if r["place"] and EDID.get(r["place"])==name and r["person"] and not r["excl"]:
            ef=eff(r["base"]);n=r["npc"]
            fl=[e(f) for f,_ in ef["facs"] if not (e(f) or "").startswith(("Favor","CrimeFaction","JobM"))][:5]
            print(f"  {n['edid'][:44]:44s} {'int' if r['interior'] else 'ext'} {'G' if r['xesp'] else ' '} {AG[ef['aggr'] or 0][:6]:6s} {CF[ef['conf'] if ef['conf'] is not None else 2][:6]:6s} as{ef['assist']} {r['verdict']:22s} {fl}")
