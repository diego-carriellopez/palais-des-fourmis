"""Set cells of master.txt: setcells.py master.txt x,y=c [x,y=c ...]"""
import sys
p = sys.argv[1]; L = [list(l) for l in open(p).read().split('\n')]
for a in sys.argv[2:]:
    xy, c = a.split('='); x, y = map(int, xy.split(','))
    L[y][x] = c if c != '_' else ' '
open(p, 'w').write('\n'.join(''.join(l) for l in L))
