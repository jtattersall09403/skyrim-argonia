"""Sunstone Spire on squares of a metre, and the proof of its three galleries.
  spire.json holds each gallery: walls and stones, doors with their eyes, chains, places of the sun, where you come in and go out.
  python spire.py            prints each gallery's answer with the runs in the light, what's open at each place, wrong tries, and random play
  python spire.py maps       the plans in letters      python spire.py plan   writes plan.json      python spire.py js   writes the squares and the light into puzzle.js
  python spire.py trap       the fight's trap, second by second      python spire.py ring   the leap at somebody who shoots from the ring
A place of the sun is (x,y), each -1, 0 or 1: 7 metres east and south for each step."""
import heapq,json,math,random,sys
from collections import deque
from pathlib import Path
HERE=Path(__file__).resolve().parent
N=37; C=18; OFF=7
LAT=(5,31)
def inring(x,y): return 0<=x<N and 0<=y<N and not(5<=x<=31 and 5<=y<=31)
RING=[(x,y) for y in range(N) for x in range(N) if inring(x,y)]
LATC=[(x,y) for y in range(5,32) for x in range(5,32) if x in LAT or y in LAT]
STN={(a,b):(C+OFF*a,C+OFF*b) for a in(-1,0,1) for b in(-1,0,1)}
def ray(p,q):
    """squares crossed from p to q centres (fine step), without the ends"""
    n=int(max(abs(p[0]-q[0]),abs(p[1]-q[1]))*8)+1;s=[]
    for i in range(1,n):
        t=i/n;c=(round(p[0]+(q[0]-p[0])*t),round(p[1]+(q[1]-p[1])*t))
        if c!=p and c!=q and (not s or s[-1]!=c): s.append(c)
    return s
RAYS={(st,c):[k for k in ray(STN[st],c) if not(6<=k[0]<=30 and 6<=k[1]<=30)] for st in STN for c in RING}
def litmap(solid):
    """solid: set of squares that stop light. {station: set of lit ring squares}"""
    return {st:{c for c in RING if c not in solid and not any(k in solid for k in RAYS[st,c])} for st in STN}
BURN=8                                         # health a second in the light
H=1.6                                          # a head above the floor: what burns in the upper galleries and on the sand
CHEST=1.2                                      # in the low gallery the light burns from the chest up, because it comes from under the floor's edge and never lies on the floor
FLOORS={'altar':34,'high':24,'middle':18,'low':12,'sand':0};HANG={'high':27,'middle':21,'low':8.5,'sand':8.5};DOWN=.5;KERB=1.2          # the one kerb: along the sunken bed
def below(d,solid,down=False,h=CHEST):
    """{place: lit squares} for a walk whose floor is above the stone: light only gets to a head if it passes the floor's own level over the hollow.
    down: the stone lies on the sand"""
    dp=FLOORS['low']-DOWN if down else d['below'];cells=RING+[tuple(c) for c in d['tongue']];fl=set(cells)|set(LATC)
    return {st:{c for c in cells if c not in solid and from_below(STN[st],c,dp,h,fl,solid)} for st in STN}
def from_below(p,c,dp,h,fl,solid):
    F=dp/(dp+h);q=(p[0]+(c[0]-p[0])*F,p[1]+(c[1]-p[1])*F)
    if (round(q[0]),round(q[1])) in fl: return False
    n=int(max(abs(c[0]-q[0]),abs(c[1]-q[1]))*8)+2
    for i in range(n+1):
        k=(round(q[0]+(c[0]-q[0])*i/n),round(q[1]+(c[1]-q[1])*i/n))
        if k!=c and k in solid: return False
    return True
def eyes_low(d):
    """what each low eye and cup, 1.2 metres up, can see: worked out, and compared with what the design says"""
    solid={tuple(c) for c in d['solid']}|{tuple(c) for x in d['doors'] for c in x['sq']};fl=set(RING)|{tuple(c) for c in d['tongue']}|set(LATC);out={}
    for n,e in [(x['name'],x['eye']) for x in d['doors'] if x['name']!='way in']+[('rod',d['rod']['eye']),('outer cup',d['outer']['cup'])]: out[n]=sorted(st for st in STN if from_below(STN[st],tuple(e),d['below'],1.2,fl,solid))
    return out
OPEN={'high':(24,31),'middle':(18,20.8)}
def across(key,z,h=H):
    """{place: squares of an upper walk that a stone hanging z metres above the sand lights, `h` metres above the floor}. The light has to come in between the floor (or the bed's kerb) and the roof"""
    d=load()['storeys'][key];solid={tuple(c) for c in d['solid']}|{tuple(c) for x in d['doors'] for c in x['sq']};lo,hi=OPEN[key];out={}
    for st,p in STN.items():
        out[st]=set()
        for c in RING:
            if c in solid: continue
            t=next(i/800 for i in range(1,801) if i==800 or not(5.5<p[0]+(c[0]-p[0])*i/800<30.5 and 5.5<p[1]+(c[1]-p[1])*i/800<30.5));x,y=p[0]+(c[0]-p[0])*t,p[1]+(c[1]-p[1])*t
            if lo+(KERB if d.get('bed') and 7.5<x<16.5 and y>30 else 0)<z+(lo+h-z)*t<hi and not any(k in solid for k in RAYS[st,c]): out[st].add(c)
    return out
def risk(key,L,p,q):
    """the longest run in the light that can't be avoided on the way from p to q"""
    f=S(load()['storeys'][key]).floor0
    for D in(0,1,2,3,4,5,6,8,10,14):
        best={p:0};h=[(0,p)]
        while h:
            e,c=heapq.heappop(h)
            for a,b,w in NB:
                n=(c[0]+a,c[1]+b)
                if n not in f or(a and b and((c[0]+a,c[1]) not in f or(c[0],c[1]+b) not in f)): continue
                g=e+w if n in L else 0
                if g<=D and g<best.get(n,99): best[n]=g;heapq.heappush(h,(g,n))
        if q in best: return D
def levels():
    """the light with the heights in, now that the lattice has no foot"""
    for key in OPEN:
        d=load()['storeys'][key];s=S(d);bed={tuple(c) for c in d.get('bed',[])}
        for h in(0,1,CHEST,H):
            L=across(key,HANG[key],h);print(key,'lit',h,'m above the floor, of what is lit at a head:',{t:f'{len(L[t]-bed)} of {len(s.lit[t])}' for t in s.st})
        if bed: print('the bed: the light passes a head there by, metres at its lowest:',round(min(21-(21-18-KERB)*max(abs(c[0]-p[0]),abs(c[1]-p[1]))/12.5*1.0-(16.4+H) for c in bed for p in[STN[t] for t in s.st]),2))
    for key,z,ts,p,q in(('high',HANG['middle'],[(-1,0),(0,0),(1,0)],(23,1),(18,1)),('high',HANG['low'],list(STN),(23,1),(18,1)),('high',DOWN,list(STN),(23,1),(18,1)),('middle',HANG['high'],[(0,-1),(0,0),(0,1)],(28,36),(28,33)),('middle',HANG['low'],list(STN),(28,36),(28,33)),('middle',DOWN,list(STN),(28,36),(28,33))):
        L=across(key,z);print(key,'with the stone at',z,': squares lit',{t:len(L[t]) for t in ts},'| longest run you must make from the door to what you came for',max(risk(key,L[t],p,q) for t in ts))
def lookout():
    """after each pull, how far it is from the chain to a dark square against the lattice, where the sand can be seen"""
    for key,d in load()['storeys'].items():
        s=S(d)
        for w,(x,y) in d['win'].items():
            r=[]
            for st in s.st:
                if (st[0]-D4[w][0],st[1]-D4[w][1]) not in s.st: continue
                f,lit=s.area(st,s.opens(st,None));k={'N':4,'S':32,'W':4,'E':32}[w]
                r.append(min(round(((a-x)**2+(b-y)**2)**.5,1) for a,b in f if (a,b) not in lit and (b if w in 'NS' else a)==k and (g:=(a,b+(1 if w=='N' else -1)) if w in 'NS' else (a+(1 if w=='W' else -1),b)) in LATC and g not in s.solid))
            print(key,w,'to a dark place at the lattice, metres:',r)
def boxes(lit):
    """how many upright boxes cover these squares, taken greedily"""
    L=set(lit);n=0
    while L:
        x,y=min(L,key=lambda c:(c[1],c[0]));w=1
        while (x+w,y) in L: w+=1
        h=1
        while all((x+i,y+h) in L for i in range(w)): h+=1
        L-={(x+i,y+j) for i in range(w) for j in range(h)};n+=1
    return n
NB=[(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.42),(1,-1,1.42),(-1,1,1.42),(-1,-1,1.42)]
D4={'N':(0,-1),'E':(1,0),'S':(0,1),'W':(-1,0)}
class S:
    def __init__(s,d,D=8.0,free=False):
        s.d=d;s.D=D;s.free=free
        s.solid={tuple(c) for c in d['solid']};s.dsq=[{tuple(c) for c in x['sq']} for x in d['doors']]
        alld=set().union(*s.dsq) if s.dsq else set()
        s.cells=RING+[tuple(c) for c in d.get('tongue',[])];L=below(d,s.solid|alld) if d.get('below') else litmap(s.solid|alld)          # a door leaf stops light too: taken as shut for light (they are 2 wide, in the partition)
        bed={tuple(c) for c in d.get('bed',[])};L={k:v-bed for k,v in L.items()}      # the sunken bed: 1.6 metres down, and the light goes over a head there
        s.lit=L;s.floor0={c for c in s.cells if c not in s.solid and c not in alld}
        s.st=[tuple(x) for x in d['stations']];s.see=[{tuple(c) for c in x['see']} for x in d['doors']]
        s.cf={};s.eyes=[tuple(x['eye']) for x in d['doors']];s.win={k:tuple(v) for k,v in d['win'].items()}
    def opens(s,st,sh):
        return tuple((((st in s.see[i]) and sh!=i)!=bool(s.d['doors'][i]['black'])) for i in range(len(s.see)))
    def area(s,st,op):
        f=set(s.floor0)
        for i,o in enumerate(op):
            if o: f|=s.dsq[i]
        lit=set() if s.free else {c for c in s.lit[st]}
        for i,o in enumerate(op):    # open door squares: lit if a neighbour on both sides is (kept simple: lit if any side is)
            if o and not s.free:
                for c in s.dsq[i]:
                    if sum((c[0]+a,c[1]+b) in s.lit[st] for a,b,_ in NB[:4])>=2: lit.add(c)
        return f,lit
    def reach(s,p,st,op,carried):
        k=(p,st,op,carried)
        if k in s.cf: return s.cf[k]
        f,lit=s.area(st,op)
        if carried: lit=set()
        got=set();rest=set();dist={p:0};h=[(0,p)]
        # one Dijkstra where shade costs nothing and resets the heat: state is the least heat at a square
        best={p:0}
        while h:
            e,c=heapq.heappop(h)
            if e>best[c]: continue
            for dx,dy,w in NB:
                n=(c[0]+dx,c[1]+dy)
                if n not in f or (dx and dy and ((c[0]+dx,c[1]) not in f or (c[0],c[1]+dy) not in f)): continue
                g=0 if n not in lit else e+w
                if n not in lit and e+w>s.D+.5: continue
                if g<=s.D and g<best.get(n,99): best[n]=g;heapq.heappush(h,(g,n))
        s.cf[k]=best;return best
    def solve(s,ban=(),start=None):
        d=s.d;s0=start or (tuple(d['entry']),tuple(d['st0']),'stand' if d.get('stand') else ('c' if d.get('carry') else None))
        dist={s0:0};par={};q=deque([s0]);rev={};gs=[]
        gi=[i for i,x in enumerate(d['doors']) if x['name']=='exit'][0];goal=tuple(d['goal'])
        while q:
            n=q.popleft();p,st,sh=n
            op=s.opens(st,sh);R=s.reach(p,st,op,sh=='c')
            if goal in R and op[gi]: gs.append(n);continue
            nx=[]
            for z,w in s.win.items():
                if w in R:
                    t=(st[0]+D4[z][0],st[1]+D4[z][1])
                    if t in s.st: nx.append(((w,t,sh),'pull'+z))
            for i,e in enumerate(s.eyes):
                if e in R:
                    if sh=='c': nx.append(((e,st,i),'hang:'+d['doors'][i]['name']))
                    if sh==i: nx.append(((e,st,'c'),'take:'+d['doors'][i]['name']))
            if sh=='stand' and tuple(d['stand']) in R: nx.append(((tuple(d['stand']),st,'c'),'shield'))
            for m,l in nx:
                if l in ban: continue
                rev.setdefault(m,[]).append(n)
                if m not in dist: dist[m]=dist[n]+1;par[m]=(n,l);q.append(m)
        if not gs: return None
        ok=set(gs);t=list(gs)
        while t:
            for p in rev.get(t.pop(),[]):
                if p not in ok: ok.add(p);t.append(p)
        g=gs[0];path=[];p=g
        while p in par: path.append((par[p][1],p));p=par[p][0]
        dead=[n for n in dist if n not in ok]
        return {'n':dist[g],'states':len(dist),'dead':dead,'path':[l for l,_ in path[::-1]],'nodes':path[::-1],'goals':len(gs)}
def load(): return json.loads((HERE/'spire.json').read_text())
def names(d,s=None):
    """which quarter each square belongs to, with every door shut. Where two quarters are one stretch, by the side it's on"""
    s=s or S(d);Z={};own={}
    for z in 'NESW':
        c=tuple(d['win'].get(z) or {'N':(18,1),'E':(35,18),'S':(18,35),'W':(1,18)}[z]);f=s.floor0;q=[c];g={c}
        while q:
            c=q.pop()
            for a,b,_ in NB[:4]:
                n=(c[0]+a,c[1]+b)
                if n in f and n not in g: g.add(n);q.append(n)
        for c in g: own.setdefault(c,[]).append(z)
    for (x,y),L in own.items():
        near='S' if y>=31 or (x in(17,18) and y>26) else 'N' if y<=5 else 'E' if x>18 else 'W'
        Z[x,y]=near if near in L else L[0]
    return Z
def path(s,p,q,st,sh,D):
    """shortest way from p to q with no run in the light longer than D: metres, the runs in the light, squares"""
    f,lit=s.area(st,s.opens(st,sh));lit=set() if sh=='c' else lit
    best={(p,0.0):0};par={};h=[(0,p,0.0)]
    while h:
        L,c,e=heapq.heappop(h)
        if L>best[c,e]: continue
        if c==q: break
        for dx,dy,w in NB:
            n=(c[0]+dx,c[1]+dy)
            if n not in f or (dx and dy and ((c[0]+dx,c[1]) not in f or (c[0],c[1]+dy) not in f)): continue
            g=round(e+w,2) if n in lit else 0.0
            if g>D or (n not in lit and e+w>D+.5): continue
            if L+w<best.get((n,g),1e9): best[n,g]=L+w;par[n,g]=(c,e);heapq.heappush(h,(L+w,n,g))
    else: return None
    k=(c,e);sq=[]
    while k in par: sq.append(k);k=par[k]
    runs=[];cur=0
    for c,e in sq[::-1]:
        if e==0:
            if cur: runs.append(round(cur+.5,1))
            cur=0
        else: cur=e
    if cur: runs.append(round(cur+.5,1))
    return round(L,1),runs,[c for c,_ in sq[::-1]]
def least(s,p,q,st,sh):
    for D in (0,1,2,3,4,5,6,7,8,10,14.2):
        r=path(s,p,q,st,sh,D)
        if r: return r
def steps(d):
    s=S(d,6.0);a=s.solve();p=tuple(d['entry']);st=(0,0);sh='c' if d.get('carry') else 'stand' if d.get('stand') else None;out=[]
    for l,n in a['nodes']+[('leave',(tuple(d['goal']),None,None))]:
        r=least(s,p,n[0],st,sh);out.append((l,p,n[0],st,sh,r));p=n[0]
        if n[1]: st,sh=n[1],n[2]
    return a,out
def randomplay(d,cap,n=1500,seed=5):
    """somebody who pulls and hangs whatever they can get to, without thinking: how often they're out within `cap` acts"""
    s=S(d,6.0);r=random.Random(seed);won=0;gi=[i for i,x in enumerate(d['doors']) if x['name']=='exit'][0]
    for _ in range(n):
        p,st,sh=tuple(d['entry']),tuple(d['st0']),'stand' if d.get('stand') else 'c' if d.get('carry') else None
        for k in range(cap+1):
            op=s.opens(st,sh);R=s.reach(p,st,op,sh=='c')
            if op[gi] and tuple(d['goal']) in R and ('lane' not in d or r.random()<.25): won+=1;break   # in the lane: one of four things to try
            m=[(w,(st[0]+D4[z][0],st[1]+D4[z][1]),sh) for z,w in s.win.items() if w in R and (st[0]+D4[z][0],st[1]+D4[z][1]) in s.st]
            for i,e in enumerate(s.eyes):
                if e in R and sh in('c',i): m.append((e,st,i if sh=='c' else 'c'))
            if sh=='stand' and tuple(d['stand']) in R: m.append((tuple(d['stand']),st,'c'))
            if not m: break
            p,st,sh=r.choice(m)
    return round(won/n,3)
def show(d,st=None):
    s=S(d);L=s.lit;rows=[]
    for y in range(N):
        r=''
        for x in range(N):
            c=(x,y)
            if 6<=x<=30 and 6<=y<=30 and c not in s.cells: ch='*' if st and STN[st]==c else ' '
            elif c in s.solid: ch='#'
            elif c in LATC: ch=':'
            else: ch='.' if st is None or c not in L[st] else 'o'
            for q,x_ in zip(s.dsq,d['doors']):
                if c in q: ch='b' if x_['black'] else 'y'
            for x_ in d['doors']:
                if c==tuple(x_['eye']): ch='E'
            for k,w in s.win.items():
                if c==w: ch='W'
            if c==tuple(d['entry']): ch='@'
            if c==tuple(d['goal']): ch='X'
            if d.get('stand') and c==tuple(d['stand']): ch='S'
            r+=ch
        rows.append(r)
    return rows
K=6   # the plans are drawn with six metres of rock round the galleries
def building():
    """Every room of the place in one building, for the plan checker: metres from the plan's corner, floors above the sand. Segments of one stair share a name."""
    K=6;ring=lambda n,f,t:[[n,6,6,37,5,f,t],[n,6,38,37,5,f,t],[n,6,11,5,27,f,t],[n,38,11,5,27,f,t]]
    def down(n,x0,x1,y,w,top,bot,ceil,k=8):                  # a straight stair along x, cut into k steps of box
        out=[];sx=(x1-x0)/k;sz=(top-bot)/k
        for i in range(k): out.append([n,round(min(x0+i*sx,x0+(i+1)*sx),2),y,round(abs(sx),2),w,round(top-(i+1)*sz,2),round(top-i*sz+ceil,2)])
        return out
    def downy(n,y0,y1,x,w,top,bot,ceil,k=8):
        return [[a[0],x,a[1],w,a[3],a[5],a[6]] for a in down(n,y0,y1,0,0,top,bot,ceil,k)]
    b=[['altar',3,-16,14,10,34,44],*down('stair of the haulers',5,29,-5,4,34,24,3.5),['way in',27,-1,4,7,24,27]]
    b+=ring('high gallery',24,31)
    b+=[['middle gallery',6,6,37,5,18,20.8],['middle gallery',6,11,5,32,18,20.8],['middle gallery',38,11,5,32,18,20.8],['middle gallery',11,38,3,5,18,20.8],['middle gallery',23,38,15,5,18,20.8],['the sunken bed',14,38,9,5,16.4,20.8]]
    b+=[['low gallery',6,6,37,5,12,17],['low gallery',6,11,5,32,12,17],['low gallery',38,11,5,32,12,17],['low gallery',11,38,2.5,5,12,17],['low gallery',23.5,38,14.5,5,12,17],['low gallery',13.5,38,10,5,12,15.4]]
    b+=ring('under the terrace',0,4.5)
    b+=[['hollow and court',11,11,27,27,0,31]]
    b+=[['door of the upper cell',11,3.5,4,2.5,24,26.4],['upper cell',2,0,9,5,24,26.6],*down('stair to the garden',11,25,0,3,24,18,2.4),['door of the garden',25,0,4,6,18,20.6]]
    b+=[['door of the lower cell',33,43,2,6,18,20.6],['lower cell',30,49,9,5,18,20.6],*down('stair to the low gallery',30,17,49,3,18,12,2.4),['door of the low gallery',14,43,3,9,12,14.6]]
    b+=[['closet',1,35,4,6,12.9,15.9],['closet door',5,37,1,2,12,15],['lane',20,45,21,3,12,15],['mouth of the lane',39,43,2,2,12,14.6],['winding stair',17.5,43.5,2.5,4.5,0,14.6]]
    b+=[["wardens' stair",39,52,8,2,18,20.6],*downy("wardens' stair",-9,54,45,2,29,18,2.4,12),*down("wardens' stair",17,47,-9,2,34,29,2.4)]
    o=[['middle gallery','the sunken bed'],['altar','stair of the haulers'],['stair of the haulers','way in'],['way in','high gallery'],['high gallery','door of the upper cell'],['door of the upper cell','upper cell'],['upper cell','stair to the garden'],
       ['door of the upper cell','stair to the garden'],['stair to the garden','door of the garden'],['door of the garden','middle gallery'],['middle gallery','door of the lower cell'],['door of the lower cell','lower cell'],
       ['lower cell','stair to the low gallery'],['stair to the low gallery','door of the low gallery'],['door of the low gallery','low gallery'],['low gallery','closet door'],['closet','closet door'],['low gallery','mouth of the lane'],['mouth of the lane','lane'],
       ['lane','winding stair'],['winding stair','under the terrace'],['lower cell',"wardens' stair"],["wardens' stair",'altar']]
    o+=[['hollow and court',g] for g in('high gallery','middle gallery','the sunken bed','low gallery','under the terrace')]
    return b,o
def plan():
    """plan.json for the plan checker. Every link is what a door does at each place of the sun, never the answer that was meant.
    z: 1 high, 2 middle, 3 low gallery and sand, 4 lying on the sand"""
    SP=load();ST=SP['storeys'];k=lambda s:f'{s[0]},{s[1]}';ALL=[k((x,y)) for y in(-1,0,1) for x in(-1,0,1)];links=[];acts=[]
    SH={'high':[],'middle':['lies','hand'],'low':[]};L2={'high':('2',1,None),'middle':('4',2,'middle shield'),'low':('6',3,None)}
    for key,(no,z,sv) in L2.items():
        d=ST[key];SH[key]=SH[key]+[x['name'] for x in d['doors']];sts=[k(t) for t in d['stations']];off=[v for v in(0,1,2,3,4) if v!=z]
        ends={'exit':{'2':'3','4':'5'}.get(no),'way in':{'4':'3','6':'5'}.get(no)}
        for x in d['doors']+([{'name':'rod','see':d['rod']['see'],'black':False}] if 'rod' in d else []):
            if key=='low' and x['name']=='exit': continue
            a,b=(no+q for q in x['between']) if 'between' in x else (no+(d['exitzone'] if x['name']=='exit' else d['entryzone'] if x['name']=='way in' else 'W'),ends.get(x['name'],'7'))
            see=[k(t) for t in x['see']];free={sv:[v for v in SH[key] if v!=x['name']]} if sv else {}
            if x['black']:
                dark=[t for t in sts if t not in see];links.append([a,b,{'z':off}])
                if dark: links.append([a,b,{'z':z,'sun':dark}])
                if sv: links.append([a,b,{'z':z,sv:x['name']}])
            else: links.append([a,b,{'z':z,'sun':see,**free}])
            if sv and x['name']!='rod':
                at=no+x['eyezone'];acts+=[{'at':at,'do':f"hang the {sv} on the eye of {key} {x['name']}",'if':{sv:'hand'},'set':{sv:x['name']}},{'at':at,'do':f"take the {sv} from the eye of {key} {x['name']}",'if':{sv:x['name']},'set':{sv:'hand'}}]
        for w in d['win']:
            for t in map(tuple,d['stations']):
                u=(t[0]+D4[w][0],t[1]+D4[w][1])
                if k(u) in sts: acts.append({'at':no+w,'do':f'{key} {w} chain, sun from {k(t)}','if':{'z':z,'sun':k(t)},'set':{'sun':k(u)}})
    lo=ST['low'];cup=[k(t) for t in [x for x in lo['doors'] if x['name']=='exit'][0]['see']];U,Q,G,LN='8 under the terrace','8 the court','hanging on the court wall','6b the lane'
    links+=[['4N','4W',{}],['6S','6E',{}],['6S',LN,{'small stone':['dull','spent']}],[LN,U,{'small stone':'lit inside'},'oneway','the slab comes down behind you when the small stone goes dull. Once the bolt on the stair side is drawn it stays up, and that is the next link, open both ways'],[LN,U,{'bolt':1}]]
    acts+=[{'at':'6S','do':'take the small stone','if':{'small stone':'rack'},'set':{'small stone':'dull'}},
      {'at':'6S','do':'fill the small stone at the outer cup','if':{'small stone':['dull','spent'],'z':3,'sun':['-1,-1','0,-1','1,-1']},'set':{'small stone':'lit outside'}},
      {'at':LN,'do':'fill the small stone at the inner cup','if':{'small stone':['dull','spent'],'z':3,'sun':cup},'set':{'small stone':'lit inside'}}]
    acts+=[{'at':q,'do':'the small stone goes dull','if':{'small stone':['lit inside','lit outside']},'set':{'small stone':'spent'}} for q in('6S','6E','6W','6N',LN,U)]
    acts.append({'at':U,'do':'draw the bolt that keeps the last slab up','if':{'bolt':0},'set':{'bolt':1}})
    links+=[['1','2N',{'z':[0,2,3,4]}],['1','5',{'bar':1}],['9','1',{},'oneway','it is a loading door out of the lift: the slab behind the altar shuts and is part of the carving again, and there is no handle on the outside']]
    up=[t for t in ALL if t[-2:]!='-1'];dn=[t for t in ALL if t[-2:]!=',1']
    links+=[[U,Q,{'z':3,'sun':up}],[U,Q,{'z':3,'sun':dn}],[U,Q,{'z':[0,1,2,4]}],[U,Q,{'doors broken':[1,2]}],[Q,'9',{'lift':'up'},'oneway','the gate of the cage shuts by itself when the pin is turned, and the next thing is the screen going dark'],[Q,G,{},'climb'],[G,Q,{},'oneway','it is letting go and dropping back on the sand. The way up is the climb just before it in this list']]
    acts+=[{'at':'2N','do':'haul the sun up from below','if':{'z':[2,3,4]},'set':{'z':1,'sun':'0,0','lift':'down'}},{'at':'3','do':'let the sun down to the middle gallery','if':{'z':1},'set':{'z':2,'sun':'0,0'}},
      {'at':'5','do':'let the sun down to the low gallery','if':{'z':2},'set':{'z':3,'sun':'0,0'}},{'at':'5','do':"lift the bar of the wardens' stair",'if':{'bar':0},'set':{'bar':1}},
      {'at':'4'+ST['middle']['standzone'],'do':'take the shield from the dead warden','if':{'middle shield':'lies'},'set':{'middle shield':'hand'}},{'at':'7','do':'take the rod','once':True},
      {'at':Q,'do':'let the sun down on the sand','if':{'z':3},'set':{'z':4}},{'at':Q,'do':'put the pin in the lift and ride up, with the sun hanging','if':{'boss':'dead','z':3},'set':{'lift':'up','z':4}},{'at':Q,'do':'put the pin in the lift and ride up, with the sun down','if':{'boss':'dead','z':[0,1,2,4]},'set':{'lift':'up'}}]
    for w,dy in(('north',-1),('south',1)):
        for t in ALL:
            x,y=map(int,t.split(','))
            if abs(y+dy)<2: acts.append({'at':U,'do':f'{w} chain, sun from {t}','if':{'z':3,'sun':t},'set':{'sun':f'{x},{y+dy}'}})
    acts+=[{'at':q,'do':f'kill the Sunfed in {q}','if':{'boss':'alive'},'set':{'boss':'dead'}} for q in(U,Q)]+[{'at':U,'do':'the Sunfed breaks a door','if':{'boss':'alive','doors broken':n},'set':{'doors broken':n+1}} for n in(0,1)]
    need=['haul the sun up from below','let the sun down to the middle gallery','take the shield from the dead warden','hang the middle shield on the eye of middle b','hang the middle shield on the eye of middle exit','let the sun down to the low gallery','take the small stone','fill the small stone at the inner cup']
    lv=[{'name':'The top step and the Stair of the Haulers, 34 metres above the sand and going down to 24','rooms':[['1',0,0,14,10],['1b',5,10,4,24],['2N',2,34,10,5]],'ways':[[[7,2],[7,10]],[[7,30],[7,36]]],'marks':[['stair',7,32]]}]
    LN_=lo['lane'];lx,ly=LN_['x'],LN_['y']
    at={'high':('High gallery, 24 metres above the sand','2',[['3',10,0,9,5],['c',19,1,14,3]],[['bed',12,2],['work',17,2],['stair',31,2]]),
        'middle':('Middle gallery, the garden, 18 metres up','4',[['3b',24,1,7,4],['4B',14,38,9,5],['5',30,44,9,5],['e',16,45,14,3]],[['work',37,46],['key',33,47],['stair',17,46]]),
        'low':('Low gallery, 12 metres up, the sun below its floor','6',[['5b',12,44,7,2],['6b',lx[0]+K,ly[0]+K,lx[1]-lx[0]+1,ly[1]-ly[0]+1],['7',0,33,5,7]],[['trap',2,36],['prize',1,37],['key',LN_['cup'][0]+K,LN_['cup'][1]+K],['work',lo['outer']['cup'][0]+K,lo['outer']['cup'][1]+K],['hid',lx[0]+K+6,ly[0]+K+1],['hid',lx[0]+K+3,ly[0]+K+1],['stair',lx[0]+K,ly[0]+K+1]])}
    for key,(nm,no,extra,marks) in at.items():
        d=ST[key];Z={'N':[no+'N',24,8],'E':[no+'E',41,24],'S':[no+'S',24,41],'W':[no+'W',8,24],**({'B':[no+'B',19,41]} if d.get('bed') else {})}
        ways=[[[a+K,b+K] for a,b in x['sq']] for x in d['doors'] if x['sq']]+([[[a+K,b+K] for a,b in LN_['mouth']]] if key=='low' else [])
        m=[['work',v[0]+K,v[1]+K] for v in d['win'].values()]+[['hid' if l.get('hid') else 'foe',l['at'][0]+K,l['at'][1]+K] for l in d.get('lizards',[])]+([['key',d['stand'][0]+K,d['stand'][1]+K]] if d.get('stand') else [])
        t=d.get('tongue');lv.append({'name':nm,'rooms':[[no,K,K,37,37],['h',K+5,K+5,27,27]]+([['t',t[0][0]+K,t[0][1]+K,2,5],['x',K,K,10,10]] if t else [])+extra,'ways':ways,'marks':m+marks})
    s=SP['sand'];lv.append({'name':'The sand','rooms':[['8',K,K,37,37],['h',K+5,K+5,27,27],['9',K+24,K+6,3,3]]+[[c.lower(),K+a[0],K+a[1],b[0]-a[0]+1,b[1]-a[1]+1] for c,(a,b) in s['steles'].items()],'ways':[[[24,12],[24,10]],[[24,36],[24,38]]],
      'marks':[['work',*[v+K for v in s['win'][w]]] for w in 'NS']+[['work',s['brake'][0]+K,s['brake'][1]+K],['prize',s['chest'][0]+K,s['chest'][1]+K],['foe',28,17],['stair',s['stair'][0]+K,s['stair'][1]+K]]})
    bx,op=building()
    P={'dungeons':[{'id':'sunstone-spire','name':'Sunstone Spire','levels':lv,'start':'1','exit':'1','goal':'9','state':{'z':3,'sun':'0,0','middle shield':'lies','small stone':'rack','bar':0,'boss':'alive','doors broken':0,'lift':'down','bolt':0},'boxes':bx,'open':op,'links':links,'acts':acts,'needed':need}]}
    (HERE/'plan.json').write_text(json.dumps(P,indent=1)+'\n');print(len(links),'links',len(acts),'acts')
def report():
    for k,d in load()['storeys'].items():
        s=S(d,6.0);a,o=steps(d);print('==',k,'entry',d['entry'],d['entryzone'],'exit',d['goal'],d['exitzone'],'stand',d.get('stand'))
        for x in d['doors']: print('  ',x['name'],x.get('between',''),x['sq'],'eye',x['eye'],x['eyezone'],'black' if x['black'] else 'yellow',x['see'])
        for st in s.st: print('   sun',st,'open:',' '.join(x['name'] for x,q in zip(d['doors'],s.opens(st,None)) if q),'| lit',round(len(s.lit[st])/len(s.floor0),2))
        for l,p,q,st,sh,r in o: print('   ',l,p,'->',q,'sun',st,sh,r[0],'m, in the light:',r[1])
        print('   acts',a['n'],'states',a['states'],'stuck',len(a['dead']),{D:(lambda t:t and (t['n'],len(t['dead'])))(S(d,D).solve()) for D in(3,4,5,6,7,8,10,14.2)},'random',{c:randomplay(d,c) for c in(20,40,100)})
        m=sum(sum(r[1]) for *_,r in o);print('   light on a perfect run',round(m,1),'m:',round(m/5.3*BURN),'health running,',round(m/7.1*BURN),'sprinting; walked',round(sum(r[0] for *_,r in o)),'m; boxes',{t:boxes(s.lit[t]) for t in s.st})
    print('low eyes and cups see',eyes_low(load()['storeys']['low']));levels();lookout()
def closet():
    """the warden's closet, three steps up from the walk: the bar of sun that comes up through its doorway with the sun south-east, and what the slab throws back"""
    d=load()['storeys']['low'];solid={tuple(c) for c in d['solid']}|{tuple(c) for x in d['doors'] for c in x['sq']};door={tuple(c) for c in d['rod']['door']};IN={(x,y) for x in range(-5,-1) for y in range(29,35)}
    fl=set(RING)|{tuple(c) for c in d['tongue']}|set(LATC);wall={(x,y) for x in range(-7,0) for y in range(26,38)}-IN-door
    bar={c for c in IN|door if from_below(STN[tuple(d['rod']['see'][0])],c,d['below'],.9+CHEST if c in IN else CHEST,fl,solid|wall)};top=min((y for x,y in bar if x==-5),default=31)
    return sorted(bar),sorted(c for c in IN if c not in bar and c[1]<top),top
RINGSET=set(RING)
def sandlit(x0,y0,nopen,sopen,down=False):
    """the sand, with heights: the stone 8.5 up (or lying on the sand), standing stones 6 high, arches 4 high"""
    p=load()['sand'];z=DOWN if down else p['height'];wall={(x,q) for x in range(5,32) for q in range(5,32) if x in LAT or q in LAT};arch=set()
    for o,q in((nopen,5),(sopen,31)):
        if o: arch|={(x,q) for x in range(p['arch'][0],p['arch'][1]+1)}
    wall-=arch;T={(x,q) for a,b in p['steles'].values() for x in range(a[0],b[0]+1) for q in range(a[1],b[1]+1)};c=STN[x0,y0];out=set()
    for a in range(N):
        for b in range(N):
            if (a,b) in wall|T: continue
            m=int(max(abs(a-c[0]),abs(b-c[1]))*8)+1
            for i in range(1,m):
                t=i/m;k=(round(c[0]+(a-c[0])*t),round(c[1]+(b-c[1])*t));h=z+(H-z)*t
                if k!=(a,b) and (k in wall or k in T and h<6 or k in arch and h>4): break
            else: out.add((a,b))
    return out
BEAST={'length':9.0,'wide':2.5,'warm':5.0,'cold':1.5,'slow':6,'stiff':10,'lunge':6.0,'leap':12.0,'up':2.0}      # the Sunfed's figures, set on our own copy of it
def corridor(a,b,rects,r):
    n=max(2,int(math.dist(a,b)*10))
    return all(math.hypot(max(x0-x,0,x-x1),max(y0-y,0,y-y1))>=r for i in range(n+1) for x,y in[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n)] for x0,x1,y0,y1 in rects)
def trap(late=0.0,turn=0.0,speed=None,stand=None):
    """the Sunfed's trap, second by second, at the south arch. The north one is the same turned round. Second 0 is when you take hold of the chain, `late` seconds after its head came under the arch (a minus: before);
    `turn` is time lost before you run. It goes for you by the shortest way a body 2.5 wide can take, so it cuts the corner. The pull holds you for one second, and the slab falls at the fourth"""
    p=load()['sand'];R=BEAST['wide']/2;rects=[(4.5,15.5,20,31.5),(20.5,31.5,20,31.5)];lit=sandlit(1,0,True,True)
    way=[(4.5-R*math.cos(math.radians(a)),31.5+R*math.sin(math.radians(a))) for a in range(0,91,15)]+[(15.6,31.5+R),(16.2,31.5+R)]
    b=(18.0,31.5);you=start=stand or tuple(p['win']['S']);t=-late;dark=gone=0;tail=None;rows=[];near=99;ran=0
    while t<13.01:
        if abs(t*2-round(t*2))<.01 and t>-.01: rows.append((round(t,1),round(ran,1),round(gone,1),round(math.dist(b,you),1)))
        if t>=-.01: near=min(near,math.dist(b,you))
        v=(speed or BEAST['warm']) if dark<BEAST['slow'] else BEAST['cold'] if dark<BEAST['stiff'] else 0;m=v*.05
        dark=0 if t<4 and (round(b[0]),round(b[1])) in lit else dark+.05
        while m>1e-9:
            g=next((w for w in [you]+way if math.dist(b,w)>.02 and corridor(b,w,rects,R-.06)),you);L=math.dist(b,g)
            if L<.02: break
            k=min(m,L);b=(b[0]+(g[0]-b[0])*k/L,b[1]+(g[1]-b[1])*k/L);gone+=k;m-=k
        if tail is None and gone>=BEAST['length']+1: tail=round(t+.05,1)
        t+=.05
        if t>1+turn and ran<40:                                # round the corner, then up the west side a metre from the wall; at the top it turns east
            k=5.3*.05;ran+=k;x,y=you;you=(1.0,y-k) if x<=1 and y>1 else (x-k,y) if y>31 and x>1 else (x+k,y)
    return round(near,1),tail,rows
def ring():
    """the third part, both arches broken: every dark square of the ring that sees any of the beast lying under the sun, whichever way it lies, and how soon it lands on whoever shoots from there: up in two seconds, the shortest way, and the leap. Then how long it's in the dark: the dark part of its way in, the growl if it's in the dark for that, the leap, a second to turn, and the shortest way back to the light"""
    p=load()['sand'];st=p['steles'];box=[(4.5,15.5,4.5,5.5),(20.5,31.5,4.5,5.5),(4.5,15.5,30.5,31.5),(20.5,31.5,30.5,31.5),(4.5,5.5,4.5,31.5),(30.5,31.5,4.5,31.5),(23.5,26.5,5.5,8.5)]+[(a[0]-.5,b[0]+.5,a[1]-.5,b[1]+.5) for a,b in st.values()]
    wall=({(x,q) for x in range(5,32) for q in range(5,32) if x in LAT or q in LAT}-{(x,q) for x in range(16,21) for q in LAT})|{(x,q) for a,b in st.values() for x in range(a[0],b[0]+1) for q in range(a[1],b[1]+1)};R=1.2
    def sees(a,b):
        m=int(max(abs(a[0]-b[0]),abs(a[1]-b[1]))*8)+1
        return (round(b[0]),round(b[1])) not in wall and not any((round(b[0]+(a[0]-b[0])*i/m),round(b[1]+(a[1]-b[1])*i/m)) in wall for i in range(1,m))
    def ways(src,lit):
        """from src to everywhere at half a metre: how far, and how much of that in the dark"""
        best={(round(2*x),round(2*y)):(0,0) for x,y in src};h=[(0,0,c) for c in best];heapq.heapify(h)
        while h:
            d,k,c=heapq.heappop(h)
            if (d,k)>best[c]: continue
            for a,b,w in NB:
                n=(c[0]+a,c[1]+b)
                if not(-1<=n[0]<=73 and -1<=n[1]<=73): continue
                v=(d+w/2,k+(0 if (round(n[0]/2),round(n[1]/2)) in lit else w/2))
                if n in free and v<best.get(n,(1e9,0)): best[n]=v;heapq.heappush(h,(*v,n))
        return best
    free={(x,q) for x in range(-1,74) for q in range(-1,74) if corridor((x/2,q/2),(x/2,q/2),box,R)}
    for down in (False,True):
      print('the sun on the sand' if down else 'the sun hanging')
      for t in STN:
        u=STN[t];lit=sandlit(*t,True,True,down);dark=[c for c in RING if c not in lit];seen={};n8=[]
        for k in range(4):
            dx,dy=math.cos(k*math.pi/4),math.sin(k*math.pi/4);body=[(u[0]+dx*i/2-dy*j,u[1]+dy*i/2+dx*j) for i in range(-9,10) for j in(-1.25,0,1.25)];n8.append(0)
            for c in dark:
                d=min((math.dist(c,q) for q in body if sees(c,q)),default=None)
                if d is not None: n8[-1]+=1;seen[c]=min(d,seen.get(c,99))
        best=ways([u],lit);back=ways([c for c in lit if (2*c[0],2*c[1]) in free],lit);near=sorted((d,k,q) for q,(d,k) in best.items());out=[];miss=[]
        for c in seen:
            g=(min(35.3,max(.7,c[0])),max(.7,min(3.3,c[1])) if c[1]<5 else min(35.3,max(32.7,c[1])));o=next(((d,k,q) for d,k,q in near if 3<=math.dist((q[0]/2,q[1]/2),g)<=BEAST['leap'] and corridor((q[0]/2,q[1]/2),g,box,R)),None)
            if not o: miss.append(c);continue
            ln=min(back.items(),key=lambda e:math.dist((e[0][0]/2,e[0][1]/2),g))[1][0]
            out.append((BEAST['up']+o[0]/BEAST['warm']+1.2+.8,o[1]/BEAST['warm']+(0 if (round(o[2][0]/2),round(o[2][1]/2)) in lit else 1.2)+.8+1+ln/BEAST['warm']))
        print(' ',t,min(n8),'to',max(n8),'dark squares see some of it, by how it lies, the nearest',round(min(seen.values()),1),'m off; it lands on',len(out),'of',len(seen),'in',round(min(o[0] for o in out),1),'to',round(max(o[0] for o in out),1),'s; in the dark for',round(min(o[1] for o in out),1),'to',round(max(o[1] for o in out),1),'s;',sum(o[1]>3 for o in out),'over 3 s,',sum(o[1]>6 for o in out),'over 6 s')
THORN=[[0,14],[4,16],[0,22],[4,26],[33,22],[36,25],[28,4],[11,4],[33,24],[1,15],[29,1]]
def js():
    """the squares of every level and where the light falls, written into puzzle.js between its two marks"""
    SP=load();W=N+2*K;out={'maps':{},'lit':{}}
    bits=lambda L:format(sum(1<<(y*N+x) for x,y in L),'x')
    for key,d in SP['storeys'].items():
        bed={tuple(b) for b in d.get('bed',[])};STEP={8:'1',9:'2',16:'1',15:'2'}
        Z=names(d);g=[['#']*W for _ in range(W)];solid={tuple(c) for c in d['solid']};ds={tuple(c):x for x in d['doors'] for c in x['sq']};tong={tuple(c) for c in d.get('tongue',[])};rub={tuple(c) for c in d.get('rubble',[])}
        for x in range(N):
            for y in range(N):
                c=(x,y);ch='#'
                if c in tong: ch='#' if c in solid else 's'
                elif c in rub and inring(x,y): ch='R'
                elif 6<=x<=30 and 6<=y<=30: ch=':' if any((x+a,y+b) in tong for a in(-1,0,1) for b in(-1,0,1)) else '~'   # the spur is caged
                elif c in solid: ch='#'
                elif c in LATC: ch=':'
                elif c in ds: ch=ds[c]['between'][1].lower()
                elif c in bed: ch='4' if c in((8,35),(8,36)) else '2' if c==(16,35) else '3' if c==(16,36) else STEP.get(x,'3')      # the sunken bed and its steps; the pier's steps are at its west end
                elif c not in Z: ch='b'
                else: ch='w' if key=='middle' and y>=31 and x<8 else Z[c].lower()
                g[y+K][x+K]=ch
        P={'high':[(23,-1),(8,-1)],'middle':[(21,-1),(28,37)],'low':[(10,37)]}[key];P=[(x,y+i*(1 if y>0 else -1)) for x,y in P for i in range(3 if key=='low' else 4 if y>0 else 3)]
        for x,y in P: g[y+K][x+K]='p'
        if key=='low':
            for x in range(-5,-1):
                for y in range(29,35): g[y+K][x+K]='q'
            for x,y in d['rod']['door']: g[y+K][x+K]='q'
            l=d['lane']
            for x in range(l['x'][0],l['x'][1]+1):
                for y in range(l['y'][0],l['y'][1]+1): g[y+K][x+K]='a'
            for x,y in l['mouth']: g[y+K][x+K]='a'
        out['maps'][key]='\n'.join(''.join(r) for r in g);s=S(d);out['lit'][key]={f'{a},{b}':bits(s.lit[a,b]) for a,b in map(tuple,d['stations'])}
        if key in OPEN:                          # and a stone that hangs in another gallery, or lies on the sand
            for i,z in enumerate((27,21,8.5,DOWN),1):
                if z!=HANG[key]:
                    for t,L in across(key,z).items():
                        if L-bed: out['lit'][key][f'z{i}:{t[0]},{t[1]}']=bits(L-bed)
        if key=='low':
            for t,L in below(d,s.solid|set().union(*s.dsq),True).items(): out['lit'][key][f'd{t[0]},{t[1]}']=bits(L)
        out.setdefault('doors',{})[key]=[{k:x[k] for k in('name','sq','eye','see','black')} for x in d['doors'] if not(key=='low' and x['name']=='exit')]+([{'name':'rod','sq':d['rod']['door'],'eye':d['rod']['eye'],'see':d['rod']['see'],'black':False}] if 'rod' in d else [])
        out.setdefault('win',{})[key]=d['win']
    d=SP['storeys']['low'];out['lane']={**d['lane'],'see':[x for x in d['doors'] if x['name']=='exit'][0]['see']}
    p=SP['sand'];g=[['#']*W for _ in range(W)]
    for x in range(N):
        for y in range(N): g[y+K][x+K]='u' if not(5<=x<=31 and 5<=y<=31) else '#' if x in LAT or y in LAT else 'c'
    for x in range(p['arch'][0],p['arch'][1]+1): g[5+K][x+K]=g[31+K][x+K]='u'
    for a,b in p['steles'].values():
        for x in range(a[0],b[0]+1):
            for y in range(a[1],b[1]+1): g[y+K][x+K]='T'
    for x,y in [(23,6),(23,7),(23,8),(27,6),(27,7),(27,8),(23,9),(24,9),(26,9),(27,9)]: g[y+K][x+K]='B'
    out['maps']['sand']='\n'.join(''.join(r) for r in g);out['lit']['sand']={f'{x},{y},{int(n)},{int(q)}':bits(sandlit(x,y,n,q)) for x in(-1,0,1) for y in(-1,0,1) for n in(True,False) for q in(True,False)}
    for x in(-1,0,1):
        for y in(-1,0,1): out['lit']['sand'][f'd{x},{y}']=bits(sandlit(x,y,True,True,True))
    m=S(SP['storeys']['middle']);out['thorn']=THORN
    assert not any((x,y) in m.lit[t] for x,y in out['thorn'] for t in m.st)   # thorn is left only where no light ever falls
    out['sand']={k:p[k] for k in('win','eyes','brake','stair','lift','chest')}
    b,m,top=closet();out['closet']={'bar':b,'thrown':m,'top':top}
    F=HERE/'puzzle.js';t=F.read_text();a,z='/* squares:begin */','/* squares:end */';F.write_text(t[:t.index(a)+len(a)]+'\nconst Q = '+json.dumps(out,separators=(',',':'))+';\n'+t[t.index(z):]);print('puzzle.js: squares written')
if __name__=='__main__':
    m=sys.argv[1] if len(sys.argv)>1 else ''
    if m=='maps':
        for k,d in load()['storeys'].items():
            q=[show(d)]+[show(d,tuple(t)) for t in (d['stations'] if len(d['stations'])==3 else [[0,0],[1,1]])]
            print('==',k);print('\n'.join('  '.join(r) for r in zip(*q)))
    elif m=='trap':
        for late in(-2,-1.5,-1,0,.5,1):
            n,tail,rows=trap(late);print('take hold',late,'s after its head is under the arch: nearest',n,'m; its tail is inside at second',tail)
            if late==0: print('   second, you have run, its head has come, between you');[print('   ',*r) for r in rows if r[0] in(0,1,2,3,4,6,7,8,9,10,11,12,13)]
        print('half a second lost in turning',trap(0,.5)[0],'| at 6 m/s',trap(0,0,6)[0],'| with the chain where it was, 4,34:',[trap(x,0,None,(4,34))[0] for x in(0,.5,1)])
    elif m=='ring': ring()
    elif m=='plan': plan()
    elif m=='js': js()
    else: report()
