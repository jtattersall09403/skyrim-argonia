import pickle, struct, collections
from .paths import work
DB=pickle.load(open(work()/"db.pkl","rb"))
u32=lambda b,o=0: struct.unpack_from("<I",b,o)[0]
def gk(d,fid):
    m=d["masters"];i=fid>>24
    return (m[i] if i<len(m) else d["plug"], fid&0xFFFFFF)
def sd(d):
    r={}
    for k,v in d["s"]: r.setdefault(k,[]).append(v)
    return r
def z(b): return b.split(b"\0",1)[0].decode("latin1")
EDID={}
for sig,m in DB.items():
    if sig=="CTX": continue
    for k,d in m.items():
        for s,v in d["s"]:
            if s=="EDID": EDID[k]=z(v);break
def ref(d,v,o=0): return gk(d,u32(v,o))
def e(k): return EDID.get(k,"%s:%06X"%(k[0][:4],k[1])) if k else None
# locations
LOC={}
for k,d in DB["LCTN"].items():
    s=sd(d)
    kw=[]
    for v in s.get("KWDA",[]): kw=[e(ref(d,v,j)) for j in range(0,len(v),4)]
    par=ref(d,s["PNAM"][0]) if "PNAM" in s else None
    if par and par[1]==0: par=None
    LOC[k]={"edid":EDID.get(k),"kw":[x for x in kw],"parent":par,"s":s,"d":d}
def anc(l,n=15):
    out=[]
    while l and n:
        out.append(l); l=LOC.get(l,{}).get("parent"); n-=1
    return out
# races
RACE={}
for k,d in DB["RACE"].items():
    s=sd(d);kw=[]
    for v in s.get("KWDA",[]): kw=[e(ref(d,v,j)) for j in range(0,len(v),4)]
    RACE[k]=set(kw)
# factions
FACT={}
for k,d in DB["FACT"].items():
    s=sd(d);rel=[]
    for v in s.get("XNAM",[]):
        if len(v)>=12: rel.append((ref(d,v,0),struct.unpack_from("<i",v,4)[0],u32(v,8)))
        elif len(v)>=8: rel.append((ref(d,v,0),struct.unpack_from("<i",v,4)[0],None))
    FACT[k]={"edid":EDID.get(k),"rel":rel,"flags":u32(s["DATA"][0]) if "DATA" in s else 0}
# npcs
NPC={}
def npc(k,depth=0):
    if k in NPC: return NPC[k]
    d=DB["NPC_"].get(k)
    if not d: return None
    s=sd(d)
    acbs=s.get("ACBS",[b"\0"*24])[0]
    facs=[(ref(d,v,0),v[4]) for v in s.get("SNAM",[])]
    aidt=s.get("AIDT",[b"\0"*20])[0]
    r={"edid":EDID.get(k),"flags":u32(acbs,0),"facs":facs,"cls":ref(d,s["CNAM"][0]) if "CNAM" in s else None,
       "race":ref(d,s["RNAM"][0]) if "RNAM" in s else None,"tplt":ref(d,s["TPLT"][0]) if "TPLT" in s else None,
       "aggr":aidt[0],"conf":aidt[1],"moral":aidt[3],"assist":aidt[5] if len(aidt)>5 else None,
       "named":"FULL" in s,"unique":bool(u32(acbs,0)&0x20),"pkids":[ref(d,v) for v in s.get("PKID",[])],"plug":d["plug"],
       "tpltflags":struct.unpack_from("<H",acbs,18)[0] if len(acbs)>=20 else 0,
       "aggro":(aidt[6],struct.unpack_from("<III",aidt,8)) if len(aidt)>=20 else (0,(0,0,0))}
    NPC[k]=r
    return r
for k in DB["NPC_"]: npc(k)

LVL={}
for k,d in DB["LVLN"].items():
    LVL[k]=[ref(d,v,4) for v in sd(d).get("LVLO",[]) if len(v)>=8]
def leaves(t,depth=0,seen=None):
    if depth>6 or t is None: return []
    if t in NPC and t not in LVL:
        n=NPC[t]
        if n["tplt"] and n["tpltflags"]&0x1: 
            lv=leaves(n["tplt"],depth+1)
            return lv or [t]
        return [t]
    if t in LVL:
        out=[]
        for x in LVL[t]: out+=leaves(x,depth+1)
        return out
    return []
EFF={}
def eff(k):
    """effective traits of a placed base NPC: race (traits flag), factions (factions flag), aggression (AI data flag) from its template's leaves"""
    if k in EFF: return EFF[k]
    n=NPC[k]; aggro=n["aggro"]; race=n["race"]; facs=n["facs"]; aggr=n["aggr"]; conf=n["conf"]; moral=n["moral"]; assist=n["assist"]
    lv=[x for x in leaves(n["tplt"]) if x!=k] if n["tplt"] and n["tpltflags"] else []
    leafn=[NPC[x] for x in lv]
    def maj(f):
        c=collections.Counter(f(x) for x in leafn); return c.most_common(1)[0][0] if c else None
    if leafn:
        fl=n["tpltflags"]
        if fl&0x1: race=maj(lambda x:x["race"]) or race
        if fl&0x4:
            # union of faction sets of leaves
            fs={}
            for x in leafn:
                for f,rk in x["facs"]: fs[f]=rk
            facs=list(fs.items())
        if fl&0x10:
            aggr=maj(lambda x:x["aggr"]); aggro=maj(lambda x:x["aggro"]); conf=maj(lambda x:x["conf"]); moral=maj(lambda x:x["moral"]); assist=maj(lambda x:x["assist"])
    EFF[k]={"aggro":aggro,"race":race,"facs":facs,"aggr":aggr,"conf":conf,"moral":moral,"assist":assist,"leaves":lv,"ownfacs":n["facs"],"leaf_ids":[x for x in lv]}
    return EFF[k]
