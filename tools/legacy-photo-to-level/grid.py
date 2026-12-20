import numpy as np, json, sys
from PIL import Image, ImageDraw
from scipy.signal import find_peaks
K=int(sys.argv[1]) if len(sys.argv)>1 else 0
imc=Image.open('/mnt/user-data/uploads/20261214_182456.jpg').convert('RGB')
im=np.asarray(imc.convert('L')).astype(float)
def peaks(p,dist=18):
    p=p-np.convolve(p,np.ones(61)/61,mode='same')
    pk,_=find_peaks(-p,distance=dist,prominence=0.8); return pk
L=[253,287,322,356,389,421,454,487,519,552,586,620,655,689,724,759,794,829,865,901,937,974,1010,1048,1084,1121,1158,1195,1231,1270,1309,1349,1388,1428,1468,1509,1549,1590,1631,1672,1712,1753,1794,1835,1877,1919,1962,2006,2050,2095]
R=peaks(im[:,1500:1560].mean(axis=1))
yR=[]
for y in L:
    exp=y-45+0.065*(y-450)
    c=[p for p in R if abs(p-exp)<14]
    yR.append(min(c,key=lambda p:abs(p-exp)) if c else exp)
# vertical lattices
x0t,st=857.13,35.113   # at y=105
x0b,sb=832.87,42.543   # at y=2025
def xline(i,y):
    t=(y-105)/(2025-105)
    xt=x0t+i*st; xb=x0b+(i+K)*sb
    return xt+(xb-xt)*t
def yline(j,x):
    return L[j]+(x-140)/1390*(yR[j]-L[j])
def center(i,j):
    x=xline(i,1000); y=yline(j,x)
    for _ in range(6):
        xa=(xline(i,y)+xline(i+1,y))/2
        ya=(yline(j,xa)+yline(j+1,xa))/2
        x,y=xa,ya
    return x,y
if __name__=='__main__':
    d=ImageDraw.Draw(imc)
    for i in range(-18,12):
        pts=[(xline(i,y),y) for y in range(200,1600,50)]
        d.line(pts,fill=(255,0,0),width=2)
    for j in range(0,40):
        d.line([(x,yline(j,x)) for x in range(200,1500,50)],fill=(0,0,255),width=2)
    imc.crop((200,200,1500,1600)).save(f'ov_k{K}.png')
