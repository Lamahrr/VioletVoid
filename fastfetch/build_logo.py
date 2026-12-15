#!/usr/bin/env python3
"""Draw the VioletVoid fastfetch logo: a crescent moon (half-block pixels) over a neon city.
$1 = moon (violet), $2 = neon windows (pink), $3 = buildings (dark purple)"""
import random
W, H = 30, 22                       # moon pixel grid; one text row = 2 pixels
g = [[0] * W for _ in range(H)]
for y in range(H):
    for x in range(W):
        if (x - 14) ** 2 + (y - 11) ** 2 <= 10.5 ** 2 and not (x - 19.5) ** 2 + (y - 7.5) ** 2 <= 9.3 ** 2:
            g[y][x] = 1
for x, y in ((3, 2), (26, 15), (24, 3), (1, 12)):
    g[y][x] = 2
out = []
for row in range(0, H, 2):
    line, cur = "", None
    for x in range(W):
        a, b = g[row][x], g[row + 1][x]
        ch, col = (" ", cur) if a == b == 0 else ("█", a) if a == b else ("▀", a) if a else ("▄", b)
        if ch != " " and col != cur: line += f"${col}"; cur = col
        line += ch
    out.append(line.rstrip())
# city: one character per cell, lit windows as small squares
r = random.Random(11); cols = []
while len(cols) < W:
    w = r.randint(3, 6); h = r.randint(2, 5)
    for i in range(w): cols.append((h, i in (0, w - 1)))
    if r.random() < .3: cols.append((0, True))
ROWS = 5
for row in range(ROWS):
    line, cur = "", None
    for x in range(W):
        h, edge = cols[x]
        lvl = ROWS - row
        if lvl > h: ch, col = " ", cur
        elif lvl == h: ch, col = "▄", 3
        elif not edge and r.random() < .5: ch, col = "▪", (2 if r.random() < .6 else 1)
        else: ch, col = "█", 3
        if ch != " " and col != cur: line += f"${col}"; cur = col
        line += ch
    out.append(line.rstrip())
open("logo.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out))
