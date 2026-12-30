"""Sunstone Spire on squares of a metre, and the proof of its three galleries.
  spire.json holds each gallery: walls and stones, doors with their eyes, winches, places of the sun, where you come in and go out.
  python spire.py            prints each gallery's answer with the runs in the light, what's open at each place, wrong tries, and random play
  python spire.py maps       the plans in letters      python spire.py plan   writes plan.json      python spire.py js   writes spire.data.js
A place of the sun is (x,y), each -1, 0 or 1: 7 metres east and south for each step."""
import heapq,json,random,sys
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
NB=[(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.42),(1,-1,1.42),(-1,1,1.42),(-1,-1,1.42)]
D4={'N':(0,-1),'E':(1,0),'S':(0,1),'W':(-1,0)}
class S:
    def __init__(s,d,D=8.0,free=False):
        s.d=d;s.D=D;s.free=free
        s.solid={tuple(c) for c in d['solid']};s.dsq=[{tuple(c) for c in x['sq']} for x in d['doors']]
        alld=set().union(*s.dsq) if s.dsq else set()
        L=litmap(s.solid|alld)          # a door leaf stops light too: taken as shut for light (they are 2 wide, in the partition)
        s.lit=L;s.floor0={c for c in RING if c not in s.solid and c not in alld}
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
    """which quarter each square belongs to, with every door shut"""
    s=s or S(d);Z={}
    for z,c in {'N':(18,1),'E':(35,18),'S':(18,35),'W':(1,18)}.items():
        f=s.floor0;q=[c];g={c}
        while q:
            c=q.pop()
            for a,b,_ in NB[:4]:
                n=(c[0]+a,c[1]+b)
                if n in f and n not in g: g.add(n);q.append(n)
        for c in g: Z[c]=z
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
            if op[gi] and tuple(d['goal']) in R: won+=1;break
            m=[(w,(st[0]+D4[z][0],st[1]+D4[z][1]),sh) for z,w in s.win.items() if w in R and (st[0]+D4[z][0],st[1]+D4[z][1]) in s.st]
            for i,e in enumerate(s.eyes):
                if e in R and sh in('c',i): m.append((e,st,i if sh=='c' else 'c'))
            if sh=='stand' and tuple(d['stand']) in R: m.append((tuple(d['stand']),st,'c'))
            p,st,sh=r.choice(m)
    return round(won/n,3)
def show(d,st=None):
    s=S(d);L=s.lit;rows=[]
    for y in range(N):
        r=''
        for x in range(N):
            c=(x,y)
            if 6<=x<=30 and 6<=y<=30: ch='*' if st and STN[st]==c else ' '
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
def plan():
    """plan.json for the plan checker. Every link is what a door does at each place of the sun, never the answer that was meant."""
    SP=load();ST=SP['storeys'];k=lambda s:f'{s[0]},{s[1]}';ALL=[k((x,y)) for y in(-1,0,1) for x in(-1,0,1)];links=[];acts=[]
    SH={'high':[],'middle':['lies','hand'],'low':['rack','hand']};L2={'high':('2',1,None),'middle':('4',2,'middle shield'),'low':('6',3,'low shield')}
    for key,(no,z,sv) in L2.items():
        d=ST[key];SH[key]=SH[key]+[x['name'] for x in d['doors']];sts=[k(t) for t in d['stations']];off=[v for v in(0,1,2,3) if v!=z];Z=names(d)
        ends={'exit':{'2':'3','4':'5','6':'8 under the terrace'}[no],'way in':{'4':'3','6':'5'}.get(no)}
        for x in d['doors']+([{'name':'rod','see':d['rod']['see'],'black':False}] if 'rod' in d else []):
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
                if k(u) in sts: acts.append({'at':no+w,'do':f'{key} {w} winch, sun from {k(t)}','if':{'z':z,'sun':k(t)},'set':{'sun':k(u)}})
    U,Q,G='8 under the terrace','8 the court','the ledge under the lift gate'
    links+=[['1','2N',{'z':[0,2,3]}],['1','5',{'bar':1}],['9','1',{},'oneway']]
    links+=[[U,Q,{'sun':[t for t in ALL if t[-2:]!='-1']}],[U,Q,{'sun':[t for t in ALL if t[-2:]!=',1']}],[U,Q,{'doors broken':[1,2]}],[Q,'9',{'z':3},'oneway'],[Q,G,{},'climb'],[G,Q,{},'oneway']]
    acts+=[{'at':'2N','do':'haul the sun up from below','if':{'z':[2,3]},'set':{'z':1,'sun':'0,0'}},{'at':'3','do':'let the sun down to the middle gallery','if':{'z':1},'set':{'z':2,'sun':'0,0'}},
      {'at':'5','do':'let the sun down to the low gallery','if':{'z':2},'set':{'z':3,'sun':'0,0'}},{'at':'5','do':"lift the bar of the wardens' stair",'if':{'bar':0},'set':{'bar':1}},
      {'at':'4'+ST['middle']['standzone'],'do':'take the shield from the dead warden','if':{'middle shield':'lies'},'set':{'middle shield':'hand'}},{'at':'5','do':'take the shield from the rack','if':{'low shield':'rack'},'set':{'low shield':'hand'}},{'at':'7','do':'take the rod','once':True}]
    for w,dy in(('north',-1),('south',1)):
        for t in ALL:
            x,y=map(int,t.split(','))
            if abs(y+dy)<2: acts.append({'at':U,'do':f'{w} chain, sun from {t}','if':{'z':3,'sun':t},'set':{'sun':f'{x},{y+dy}'}})
    acts+=[{'at':q,'do':f'kill the Sunfed in {q}','if':{'boss':'alive'},'set':{'boss':'dead'}} for q in(U,Q)]+[{'at':U,'do':'the Sunfed breaks a door','if':{'boss':'alive','doors broken':n},'set':{'doors broken':n+1}} for n in(0,1)]
    need=['haul the sun up from below','let the sun down to the middle gallery','take the shield from the dead warden','hang the middle shield on the eye of middle exit','let the sun down to the low gallery','take the shield from the rack',f"hang the low shield on the eye of low {SP['key_door']}"]
    lv=[{'name':'The top step and the Stair of the Haulers, 26 metres above the sand and going down to 18','rooms':[['1',0,0,14,10],['1b',5,10,4,24],['2N',2,34,10,5]],'ways':[[[7,2],[7,10]],[[7,30],[7,36]]],'marks':[['stair',7,32]]}]
    at={'high':('High gallery, 18 metres above the sand','2',[['3',10,0,9,5],['c',19,1,14,3]],[['bed',12,2],['work',17,2],['stair',31,2]]),
        'middle':('Middle gallery, 12 metres up','4',[['3b',24,1,7,4],['5',30,44,9,5],['e',16,45,14,3]],[['work',37,46],['key',33,47],['stair',17,46]]),
        'low':('Low gallery, 6 metres up','6',[['5b',12,44,9,4],['7',0,35,5,7],['f',13,0,6,5]],[['trap',2,38],['prize',1,39],['stair',15,2]])}
    for key,(nm,no,extra,marks) in at.items():
        d=ST[key];Z={'N':[no+'N',24,8],'E':[no+'E',41,24],'S':[no+'S',24,41],'W':[no+'W',8,24]}
        ways=[[[a+K,b+K] for a,b in x['sq']] for x in d['doors'] if x['sq']]
        m=[['work',v[0]+K,v[1]+K] for v in d['win'].values()]+[['hid' if l.get('hid') else 'foe',l['at'][0]+K,l['at'][1]+K] for l in d.get('lizards',[])]+([['key',d['stand'][0]+K,d['stand'][1]+K]] if d.get('stand') else [])
        lv.append({'name':nm,'rooms':[[no,K,K,37,37],['h',K+5,K+5,27,27]]+extra,'ways':ways,'marks':m+marks})
    s=SP['sand'];lv.append({'name':'The sand','rooms':[['8',K,K,37,37],['h',K+5,K+5,27,27],['9',K+24,K+6,3,3]]+[[c.lower(),K+a[0],K+a[1],b[0]-a[0]+1,b[1]-a[1]+1] for c,(a,b) in s['steles'].items()],'ways':[[[24,12],[24,10]],[[24,36],[24,38]]],
      'marks':[['work',*[v+K for v in s['win'][w]]] for w in 'NS']+[['prize',s['chest'][0]+K,s['chest'][1]+K],['foe',24,24],['foe',20,30],['stair',K+25,K+7]]})
    P={'dungeons':[{'id':'sunstone-spire','name':'Sunstone Spire','levels':lv,'start':'1','exit':'1','goal':'9','state':{'z':3,'sun':'0,0','middle shield':'lies','low shield':'rack','bar':0,'boss':'alive','doors broken':0},'links':links,'acts':acts,'needed':need}]}
    (HERE/'plan.json').write_text(json.dumps(P,indent=1)+'\n');print(len(links),'links',len(acts),'acts')
def report():
    for k,d in load()['storeys'].items():
        s=S(d,6.0);a,o=steps(d);print('==',k,'entry',d['entry'],d['entryzone'],'exit',d['goal'],d['exitzone'],'stand',d.get('stand'),d['P'])
        for x in d['doors']: print('  ',x['name'],x.get('between',''),x['sq'],'eye',x['eye'],x['eyezone'],'black' if x['black'] else 'yellow',x['see'])
        for st in s.st: print('   sun',st,'open:',' '.join(x['name'] for x,q in zip(d['doors'],s.opens(st,None)) if q),'| lit',round(len(s.lit[st])/len(s.floor0),2))
        for l,p,q,st,sh,r in o: print('   ',l,p,'->',q,'sun',st,sh,r[0],'m, in the light:',r[1])
        print('   acts',a['n'],'states',a['states'],'stuck',len(a['dead']),{D:(lambda t:t and (t['n'],len(t['dead'])))(S(d,D).solve()) for D in(3,4,5,6,7,8,10,14.2)},'random',{c:randomplay(d,c) for c in(20,40,100)})
def closet():
    """the warden's closet: the bar of sun through its doorway, and what the slab throws back (squares counted as in the low gallery)"""
    d=load()['storeys']['low'];solid={tuple(c) for c in d['solid']};door={tuple(c) for c in d['rod']['door']};IN={(x,y) for x in range(-5,-1) for y in range(29,35)}
    ok=lambda c:c in door or c in IN or (c in RINGSET and c not in solid) or (6<=c[0]<=30 and 6<=c[1]<=30) or (c in LATC and c not in solid)
    bar={c for c in IN|door if all(ok(k) for k in ray(STN[1,0],c))};top=min(y for x,y in bar if x==-5)
    return sorted(bar),sorted(c for c in IN if c not in bar and c[1]<top),top
RINGSET=set(RING)
def sandlit(y,nopen,sopen):
    p=load()['sand'];solid={(x,q) for x in range(5,32) for q in range(5,32) if x in LAT or q in LAT}
    for o,q in((nopen,5),(sopen,31)):
        if o: solid-={(x,q) for x in range(p['arch'][0],p['arch'][1]+1)}
    for a,b in p['steles'].values(): solid|={(x,q) for x in range(a[0],b[0]+1) for q in range(a[1],b[1]+1)}
    c=STN[1,y];cup={(c[0]+i,c[1]+j) for i in(-1,0,1) for j in(-1,0,1)}
    return {(a,b) for a in range(N) for b in range(N) if (a,b) not in solid and (a,b) not in cup and not any(k in solid for k in ray(c,(a,b)))}
def js():
    """the squares of every level and where the light falls, written into puzzle.js between its two marks"""
    SP=load();W=N+2*K;out={'maps':{},'lit':{}}
    bits=lambda L:format(sum(1<<(y*N+x) for x,y in L),'x')
    for key,d in SP['storeys'].items():
        Z=names(d);g=[['#']*W for _ in range(W)];solid={tuple(c) for c in d['solid']};ds={tuple(c):x for x in d['doors'] for c in x['sq']}
        for x in range(N):
            for y in range(N):
                c=(x,y);ch='#'
                if 6<=x<=30 and 6<=y<=30: ch='~'
                elif c in solid: ch='#'
                elif c in LATC: ch=':'
                elif c in ds: ch=ds[c]['between'][1].lower()
                else: ch=Z[c].lower()
                g[y+K][x+K]=ch
        P={'high':[(23,-1),(8,-1)],'middle':[(21,-1),(28,37)],'low':[(10,37),(10,-1)]}[key];P=[(x,y+i*(1 if y>0 else -1)) for x,y in P for i in range(4 if y>0 else 3)]
        for x,y in P: g[y+K][x+K]='p'
        if key=='low':
            for x in range(-5,-1):
                for y in range(29,35): g[y+K][x+K]='q'
            for x,y in d['rod']['door']: g[y+K][x+K]='q'
        out['maps'][key]='\n'.join(''.join(r) for r in g);s=S(d);out['lit'][key]={f'{a},{b}':bits(s.lit[a,b]) for a,b in map(tuple,d['stations'])}
        out.setdefault('doors',{})[key]=[{k:x[k] for k in('name','sq','eye','see','black')} for x in d['doors']]+([{'name':'rod','sq':d['rod']['door'],'eye':d['rod']['eye'],'see':d['rod']['see'],'black':False}] if 'rod' in d else [])
        out.setdefault('win',{})[key]=d['win']
    p=SP['sand'];g=[['#']*W for _ in range(W)]
    for x in range(N):
        for y in range(N): g[y+K][x+K]='u' if not(5<=x<=31 and 5<=y<=31) else '#' if x in LAT or y in LAT else 'c'
    for x in range(p['arch'][0],p['arch'][1]+1): g[5+K][x+K]=g[31+K][x+K]='u'
    for a,b in p['steles'].values():
        for x in range(a[0],b[0]+1):
            for y in range(a[1],b[1]+1): g[y+K][x+K]='T'
    out['maps']['sand']='\n'.join(''.join(r) for r in g);out['lit']['sand']={f'{y},{int(n)},{int(q)}':bits(sandlit(y,n,q)) for y in(-1,0,1) for n in(True,False) for q in(True,False)}
    b,m,top=closet();out['closet']={'bar':b,'thrown':m,'top':top}
    F=HERE/'puzzle.js';t=F.read_text();a,z='/* squares:begin */','/* squares:end */';F.write_text(t[:t.index(a)+len(a)]+'\nconst Q = '+json.dumps(out,separators=(',',':'))+';\n'+t[t.index(z):]);print('puzzle.js: squares written')
if __name__=='__main__':
    m=sys.argv[1] if len(sys.argv)>1 else ''
    if m=='maps':
        for k,d in load()['storeys'].items():
            q=[show(d)]+[show(d,tuple(t)) for t in (d['stations'] if len(d['stations'])==3 else [[0,0],[1,1]])]
            print('==',k);print('\n'.join('  '.join(r) for r in zip(*q)))
    elif m=='plan': plan()
    elif m=='js': js()
    else: report()
