"""Extract location/actor data from Skyrim.esm + Update + Dawnguard + HearthFires + Dragonborn into one pickle.
run(work_dir) reads the game Data folder (~1-2 min) and writes db.pkl into the work folder"""
import struct, zlib, pickle, os
from pathlib import Path
def data_dir(): return Path(os.environ.get("ARGONIA_GAME_ROOT", Path.home()/ "games"/"skyrimse"))/"Data"
ORDER = ["Skyrim.esm","Update.esm","Dawnguard.esm","HearthFires.esm","Dragonborn.esm"]
u32=lambda b,o=0: struct.unpack_from("<I",b,o)[0]
def subs(b):
    out=[];i=0;big=None
    while i+6<=len(b):
        sig=b[i:i+4];size=struct.unpack_from("<H",b,i+4)[0];i+=6
        if sig==b"XXXX": big=u32(b,i);i+=size;continue
        if big is not None: size,big=big,None
        out.append((sig.decode("latin1"),b[i:i+size]));i+=size
    return out
def run(work_dir):
    KEEP={"KYWD","FACT","RACE","NPC_","CLAS","LCTN","CELL","ACHR","REFR","LVLN","WRLD","PACK","QUST","SCEN","RELA"}
    DB={s:{} for s in KEEP}   # sig -> gkey -> dict
    DB["CTX"]={}              # ACHR/REFR gkey -> (cell gkey, world gkey, persistent group?)
    for plug in ORDER:
        blob=(data_dir()/plug).read_bytes()
        # masters
        sz=u32(blob,4);hdr=subs(blob[24:24+sz]);masters=[b.split(b"\0")[0].decode() for s,b in hdr if s=="MAST"]
        def gk(fid):
            idx=fid>>24
            return (masters[idx] if idx<len(masters) else plug, fid&0xFFFFFF)
        def walk(i,end,cell,world,pers):
            while i<end:
                sig=blob[i:i+4].decode("latin1");size=u32(blob,i+4)
                if sig=="GRUP":
                    gt=struct.unpack_from("<i",blob,i+12)[0];label=u32(blob,i+8)
                    c,w,p=cell,world,pers
                    if gt==1: w=gk(label)
                    if gt in(6,8,9): c=gk(label)
                    if gt==8: p=True
                    elif gt in (6,9): p=False
                    walk(i+24,i+size,c,w,p);i+=size;continue
                flags,fid=struct.unpack_from("<II",blob,i+8)
                if sig in KEEP:
                    b=blob[i+24:i+24+size]
                    if flags&0x40000: b=zlib.decompress(b[4:])
                    s=subs(b)
                    if sig=="REFR" and not any(k=="XTEL" for k,_ in s):
                        i+=24+size;continue
                    d={"flags":flags,"s":s,"masters":masters,"plug":plug}
                    key=gk(fid)
                    DB[sig][key]=d
                    if sig in("ACHR","REFR"): DB["CTX"][key]=(cell,world,pers)
                    if sig=="CELL": d["world"]=world
                i+=24+size
        walk(u32(blob,4)+24,len(blob),None,None,False)
        print(plug,{k:len(v) for k,v in DB.items()},flush=True)
    out=Path(work_dir); out.mkdir(parents=True,exist_ok=True)
    pickle.dump(DB,open(out/"db.pkl","wb"),protocol=4)
    return out/"db.pkl"
