import pickle, collections
grid,I,J=pickle.load(open('grid.pkl','rb'))
c0,c1=-20,19
H=[j for j in J if 0<=j<=36]
def g(i,j): return grid.get((i,j),'.')
# crop: drop top-left red-L marker and far-left paper
M={}
for j in H:
    for i in range(c0,c1+1):
        ch=g(i,j)
        if (i<-17 and j<22) or (i<-17 and j>24): ch='.'
        M[(i,j)]=ch
def nb(i,j,d8=True):
    out=[]
    for di in(-1,0,1):
        for dj in(-1,0,1):
            if (di or dj) and (d8 or not(di and dj)): out.append(M.get((i+di,j+dj),'.'))
    return out
floor=set('OYDG'); 
# pass1: resolve '?'
for _ in range(3):
    for (i,j),ch in list(M.items()):
        if ch=='?':
            cnt=collections.Counter(c for c in nb(i,j) if c in 'OYD#')
            M[(i,j)]=cnt.most_common(1)[0][0] if cnt else '.'
# magenta-ish noise: 'W','L' decide
for (i,j),ch in list(M.items()):
    if ch in 'WL':
        n4=nb(i,j,False)
        solid=sum(1 for c in n4 if c!='.' and c not in 'WL')
        M[(i,j)]='S' if solid>=3 else '.'
# drop lone cells of paper-adjacent noise: 'P' keep
cols=sorted({i for (i,j),c in M.items() if c!='.'}); rows=sorted({j for (i,j),c in M.items() if c!='.'})
print(cols[0],cols[-1],rows[0],rows[-1])
for j in range(rows[0],rows[-1]+1):
    print('%2d '%j+''.join(M[(i,j)] for i in range(cols[0],cols[-1]+1)))
pickle.dump((M,cols,rows),open('clean.pkl','wb'))
