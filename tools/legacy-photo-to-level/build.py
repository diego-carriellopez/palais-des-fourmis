import pickle, collections, json, heapq
M,cols,rows=pickle.load(open('clean.pkl','rb'))
c0,c1=cols[0],cols[-1]; r0,r1=rows[0],rows[-1]
W=c1-c0+1; Hh=r1-r0+1
G=[[M[(c0+x,r0+y)] for x in range(W)] for y in range(Hh)]
def at(x,y): return G[y][x] if 0<=x<W and 0<=y<Hh else '.'
FL='OYD'
def mode_floor(x,y):
    c=collections.Counter(at(x+dx,y+dy) for dx in(-2,-1,0,1,2) for dy in(-2,-1,0,1,2) if at(x+dx,y+dy) in FL)
    return c.most_common(1)[0][0] if c else 'O'
# stairs: keep chosen
keepS={(26,1),(4,6),(11,17),(18,13)}
for y in range(Hh):
    for x in range(W):
        if G[y][x]=='S' and (x,y) not in keepS: G[y][x]=mode_floor(x,y)
G[6][4]='S'
# despeckle floors
for _ in range(2):
    N=[r[:] for r in G]
    for y in range(Hh):
        for x in range(W):
            c=G[y][x]
            if c in FL:
                nb=[at(x+dx,y+dy) for dx in(-1,0,1) for dy in(-1,0,1) if dx or dy]
                cnt=collections.Counter(n for n in nb if n in FL)
                if cnt and cnt.most_common(1)[0][1]>=6 and cnt.most_common(1)[0][0]!=c: N[y][x]=cnt.most_common(1)[0][0]
    G=N
# entities
ents=[]
base=[[' ']*W for _ in range(Hh)]
def walls_opposite(x,y):
    return (at(x-1,y)=='#' and at(x+1,y)=='#') or (at(x,y-1)=='#' and at(x,y+1)=='#')
for y in range(Hh):
    for x in range(W):
        c=G[y][x]
        if c=='.': base[y][x]=' '
        elif c=='#': base[y][x]='#'
        elif c in FL: base[y][x]=c.lower()
        elif c=='B': base[y][x]='B'
        elif c=='S': base[y][x]='S'
        elif c=='P': base[y][x]='X'
        elif c=='T': base[y][x]=mode_floor(x,y).lower(); ents.append(['turret',x,y])
        elif c=='G': base[y][x]=mode_floor(x,y).lower(); ents.append(['gant',x,y])
        elif c=='R':
            if walls_opposite(x,y): base[y][x]='r'   # doorway (red)
            else: base[y][x]=mode_floor(x,y).lower(); ents.append(['ant',x,y])
        elif c=='K':
            if walls_opposite(x,y): base[y][x]='r'
            else: base[y][x]=mode_floor(x,y).lower(); ents.append(['ball',x,y])
        else: base[y][x]=mode_floor(x,y).lower()
# pots: isolated dark-brown cells
for y in range(Hh):
    for x in range(W):
        if G[y][x]=='D' and not any(at(x+dx,y+dy)=='D' for dx,dy in((1,0),(-1,0),(0,1),(0,-1))):
            ents.append(['pot',x,y])
# boss placement
qx,qy=29,23; kx,ky=29,29
ents=[e for e in ents if not(qx-1<=e[1]<=qx+2 and qy-1<=e[2]<=qy+2) and not(kx-1<=e[1]<=kx+2 and ky-1<=e[2]<=ky+2)]
for dx in(0,1):
    for dy in(0,1):
        base[qy+dy][qx+dx]='y'; base[ky+dy][kx+dx]='y'
ents.append(['queen',qx,qy]); ents.append(['king',kx,ky])
start=(1,23)
# connectivity
def passable(x,y):
    return base[y][x] not in (' ','#') if 0<=x<W and 0<=y<Hh else False
def reach(s):
    seen={s}; q=[s]
    while q:
        x,y=q.pop()
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
            n=(x+dx,y+dy)
            if n not in seen and passable(*n):
                seen.add(n); q.append(n)
    return seen
R=reach(start)
tgts={'queen':(qx,qy),'king':(kx,ky)}
print('W,H',W,Hh,'reach',len(R))
for n,t in tgts.items(): print(n,t in R)
# carve cheapest wall path to unreachable targets and unreachable big regions
def carve(t):
    dist={start:0}; prev={}; pq=[(0,start)]
    while pq:
        d,u=heapq.heappop(pq)
        if u==t: break
        if d>dist[u]: continue
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
            v=(u[0]+dx,u[1]+dy)
            if not(0<=v[0]<W and 0<=v[1]<Hh): continue
            cost=1 if passable(*v) and v in R else (1 if base[v[1]][v[0]]!=' ' and base[v[1]][v[0]]!='#' else 6)
            if base[v[1]][v[0]]==' ': cost=12
            nd=d+cost
            if nd<dist.get(v,1e9): dist[v]=nd; prev[v]=u; heapq.heappush(pq,(nd,v))
    v=t; n=0
    while v!=start:
        if base[v[1]][v[0]] in ('#',' '): base[v[1]][v[0]]='r'; n+=1
        v=prev[v]
    return n
for it in range(6):
    R=reach(start)
    miss=[n for n,t in tgts.items() if t not in R]
    # also unreachable floor components with entities
    comp_missing=[(e[1],e[2]) for e in ents if e[0] in('ant','gant','turret','ball') and (e[1],e[2]) not in R]
    if not miss and not comp_missing: break
    t=tgts[miss[0]] if miss else comp_missing[0]
    print('carve',t,carve(t))
R=reach(start)
print('final reach',len(R),[ (n,t in R) for n,t in tgts.items()])
cnt=collections.Counter(e[0] for e in ents); print(cnt)
out=[''.join(r) for r in base]
sym={'ant':'a','gant':'g','turret':'T','ball':'K','pot':'p','queen':'Q','king':'N'}
vis=[list(r) for r in out]
for k,x,y in ents:
    if k in sym: vis[y][x]=sym[k]
vis[start[1]][start[0]]='@'
for y,r in enumerate(vis): print('%2d '%y+''.join(r))
json.dump({'w':W,'h':Hh,'tiles':out,'ents':ents,'start':start},open('level.json','w'))
