import pickle, colorsys, numpy as np
from PIL import Image, ImageDraw
cells=pickle.load(open('cells.pkl','rb'))
def cls(c):
    r,g,b=c/255; h,s,v=colorsys.rgb_to_hsv(r,g,b); h*=360
    if v<0.30: return 'K'          # black
    if s<0.17: return '.' if v>0.66 else '#'   # paper / wall
    if 185<h<265 and s>0.35: return 'B'   # blue
    if 150<=h<=185 and s>0.3: return 'T'  # dark green/teal
    if 60<=h<150 and s>0.28: return 'G' if v>0.55 else 'T'
    if 290<=h<=330 and s>0.35: return 'P'  # purple
    if (h>=330 or h<=12) and s>0.45: return 'R'  # red
    if 330>h>300: return 'L'
    if s<0.3 and v>0.6: return 'W' # pinkish light
    if 12<h<=24 and s>0.5: return 'D' if v<0.62 else 'O'
    if 24<h<=33: return 'D' if v<0.60 else 'O'
    if 33<h<=44: return 'Y'
    return '?'
col={'.':(235,235,235),'#':(120,120,120),'K':(0,0,0),'B':(30,60,200),'T':(0,100,70),'G':(140,220,90),'P':(150,60,200),'R':(230,40,30),'L':(255,150,200),'W':(255,200,220),'D':(110,60,30),'O':(215,110,30),'Y':(250,190,20),'?':(255,0,255)}
I=sorted({k[0] for k in cells}); J=sorted({k[1] for k in cells})
img=Image.new('RGB',(len(I)*20,len(J)*20)); d=ImageDraw.Draw(img)
grid={}
for (i,j),c in cells.items():
    k=cls(c); grid[(i,j)]=k
    d.rectangle([(i-I[0])*20,(j-J[0])*20,(i-I[0])*20+19,(j-J[0])*20+19],fill=col[k])
img.save('class.png')
pickle.dump((grid,I,J),open('grid.pkl','wb'))
for j in J: print('%2d '%j+''.join(grid.get((i,j),' ') for i in I))
print(I[0],I[-1],J[0],J[-1])
