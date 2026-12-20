"""Build the FIRST hand-read master.txt of the palais 2 map (docs/palais-2/carte.jpg).

Each line below is a reading of the photo (review.py tiles, see TRANSCRIPTION.md).
Once master.txt exists it is THE reference: correct cells there (or with
setcells.py), not here. Re-running this script overwrites master.txt.

Master characters (photo classes):
  ' ' outside   # grey wall   d brown floor (-1)   w white floor (1)
  B blue square on a wall = open passage (takes the floor of its neighbours)
  E entrance (blue + arrow)   P pot (red)   T turret (dark green)
  V green scorpion (light green)   S pink scorpion   Z scorpion king (2x2)
  ^ trap (black cross / checker)   j yellow door   v violet door
  n black door (big key)   r padlock (small key door)   D hole down to -1
  * object lying on the floor (key, heart piece: see objets.txt)
  H ladder -1 <-> 1 (PROPOSITION, the drawing shows none)
Usage: make_master.py [out]
"""
import sys

W, H = 54, 39
G = [[' '] * W for _ in range(H)]


def put(x, y, c):
    G[y][x] = c


def rect(x0, x1, y0, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            G[y][x] = c


def row(y, x0, s):
    for i, c in enumerate(s):
        G[y][x0 + i] = c


# ---- key closet above the padlock (top left) ----
rect(14, 16, 0, 1, '#'); put(15, 1, '*')          # grande clé (yellow key above the lock)
# ---- top wall ----
rect(1, 40, 2, 2, '#'); put(15, 2, 'r')            # padlock = small-key door
# ---- left brown maze, rows 3-13 (raw colour classes, read on the tiles) ----
rect(1, 2, 3, 15, '#')
row(3, 3, '############dd#dddddd')      # x 3..23  (wall 2 thick at x 3-14; dark box 15-16)
row(4, 3, 'dPddddddddddddddddddd#')
row(5, 3, 'dddddd######Pdddddddd#')
row(6, 3, 'dddddddd#dddddddddddd#')
row(7, 3, 'dddddddd#ddd#dd#ddddd#')
row(8, 3, 'ddddd####ddd#dd##dddd#')
row(9, 3, 'dddddddd#ddd#dd##dddd#')
row(10, 3, 'dddddddddddd#####dddd#')
row(11, 1, '########d####d##d#######')   # x 1..24 ; gaps 9, 14, 17
row(12, 3, 'ddddddddddddjdddddddddd#')    # corridor x 3..25, yellow door 15, wall 26
row(13, 3, 'dd######d########dddddd#')
row(14, 3, 'dddddddddddddddd#dddddd#')
row(15, 3, 'dddddddddddddddd#dddddd#')
# ---- big brown area (left), rows 16-37 ----
rect(1, 1, 16, 19, '#'); rect(2, 18, 16, 16, 'd'); rect(19, 26, 16, 16, '#')
rect(2, 21, 17, 19, 'd'); rect(22, 22, 17, 29, '#')
rect(0, 0, 20, 37, '#'); rect(1, 21, 20, 29, 'd')
rect(1, 23, 30, 37, 'd'); rect(24, 24, 29, 37, '#'); put(24, 35, 'B')
rect(0, 51, 38, 38, '#')
# ---- entrance room (white, top), rows 3-10 ----
rect(24, 24, 2, 11, '#'); rect(25, 39, 3, 10, 'w'); rect(40, 40, 2, 11, '#'); put(40, 4, 'E')
rect(24, 53, 11, 11, '#'); put(29, 11, 'B')
# ---- big white room ----
rect(26, 26, 12, 16, '#')
rect(27, 45, 12, 16, 'w'); rect(23, 45, 17, 19, 'w'); rect(23, 35, 20, 26, 'w')
rect(46, 46, 11, 21, '#')
# ---- hole zone (right of the big white room; top and right walls: PROPOSITION) ----
rect(47, 52, 12, 20, 'w'); rect(53, 53, 11, 22, '#')
rect(47, 47, 14, 18, '#')
for y in (16, 17):
    put(46, y, 'B'); put(47, y, 'B')               # blue stain on the wall = passage
rect(49, 51, 15, 17, 'D')                          # black square ("2x2", drawn ~3x3 cells)
# ---- brown room (right) + brown strip under the white room ----
rect(36, 44, 20, 20, 'd'); put(45, 20, 'v')
rect(36, 42, 21, 26, 'd'); rect(23, 42, 27, 28, 'd')
rect(43, 43, 21, 28, '#'); put(43, 26, 'H')       # blue passage brown <-> white: ladder (PROPOSITION)
rect(22, 51, 29, 29, '#'); put(33, 29, 'B')
# ---- right white room C ----
rect(44, 53, 21, 22, '#'); put(45, 21, 'w'); put(45, 22, 'n')
rect(44, 50, 23, 28, 'w'); rect(51, 51, 21, 37, '#')
# ---- bottom brown room ----
rect(25, 37, 30, 37, 'd'); rect(38, 38, 29, 37, '#')
for y in (33, 34, 35):
    put(38, y, 'j')
# ---- bottom right white room D ----
rect(39, 50, 30, 37, 'w'); put(39, 34, 'H')       # ladder behind the yellow door (PROPOSITION)
# ---- blue passage brown <-> white on the left wall of the big white room ----
put(22, 22, 'H')                                   # (PROPOSITION: ladder)

# ---- objects ----
OBJ = {
    'P': [(4, 4), (18, 3), (15, 5), (25, 10), (4, 18), (16, 26), (33, 24), (45, 12),
          (50, 24), (45, 35), (46, 35), (29, 37)],
    'T': [(31, 3), (24, 23), (5, 27), (50, 23), (41, 34), (48, 33)],
    'V': [(25, 3), (33, 7), (19, 19), (7, 20), (19, 24), (14, 30), (28, 26), (28, 32), (33, 35)],
    'S': [(29, 19), (36, 16), (10, 24), (21, 33), (6, 35), (38, 24), (47, 26), (43, 33)],
    '^': [(29, 10), (28, 12), (30, 12), (29, 13),                          # cross (white room)
          (15, 14), (17, 14), (14, 15), (16, 15), (15, 16), (17, 16), (16, 17)],  # checker (brown)
    'n': [(50, 26), (50, 28), (39, 30), (23, 28), (1, 37), (13, 37), (23, 37)],
    '*': [(37, 3), (32, 32)],                      # heart piece, small key
    'Z': [(22, 14), (23, 14), (22, 15), (23, 15)],
}
for c, cells in OBJ.items():
    for x, y in cells:
        put(x, y, c)

out = sys.argv[1] if len(sys.argv) > 1 else __file__.replace('make_master.py', 'master.txt')
open(out, 'w').write('\n'.join(''.join(r).rstrip() for r in G) + '\n')
print('   ' + ''.join(str(x // 10) if x % 10 == 0 else ' ' for x in range(W)))
print('   ' + ''.join(str(x % 10) for x in range(W)))
for y, r in enumerate(G):
    print('%02d|%s' % (y, ''.join(r)))
