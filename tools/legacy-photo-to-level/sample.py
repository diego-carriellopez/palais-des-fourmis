import sys; sys.argv=['x','0']
import numpy as np, colorsys, json
from grid import *
rgb=np.asarray(imc).astype(float)
cells={}
for j in range(0,42):
    for i in range(-20,22):
        x,y=center(i,j)
        if not(150<x<1550 and 150<y<1650): continue
        sz=0.22*(xline(i+1,y)-xline(i,y))
        patch=rgb[int(y-sz):int(y+sz)+1,int(x-sz):int(x+sz)+1].reshape(-1,3)
        cells[(i,j)]=np.median(patch,axis=0)
import pickle; pickle.dump(cells,open('cells.pkl','wb'))
# print hue/sat/val histogram clusters
from collections import Counter
def hsv(c): return colorsys.rgb_to_hsv(*(c/255))
vals=np.array([hsv(c) for c in cells.values()])
print(len(cells))
# k-means-ish on rgb
from scipy.cluster.vq import kmeans2
data=np.array(list(cells.values()))
cent,lab=kmeans2(data,14,seed=3,minit='++')
for k,c in enumerate(cent): print(k,[int(v) for v in c],(lab==k).sum())
