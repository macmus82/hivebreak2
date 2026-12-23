"""Turns round at every gate the moment a room begins: walking, dodging and swapping back into it while it shuts. Nobody may end up inside
the closed gate. usage: gates.py [rom]"""
import sys, time
from bot import *
t0 = time.time(); import gb; rom = sys.argv[1] if len(sys.argv) > 1 else gb.ROM; bad = 0; n = 0; near = 999; CMAP = 0xC300
def solid(g, i):
    x, y = g.get('pl', i, 'x') >> 8, g.get('pl', i, 'y') >> 8
    return any(g.rd(CMAP+((b & 0xF0) | (a >> 4 & 15))) & 1 for a in (x-5, x+4) for b in (y-3, y+2))
for area in (1, 4, 7):
    for entry in range(4):
        for how in ('walk', 'dodge', 'swap', 'late'):
            for who in (0, 1):
                g = GB(rom, dirty=n+1); g.run(150); d = [0, 0, area, 0, 1, entry, 1, *range(6), 0, 7, 7, 5, 7, 5, who, *[0]*12, 0, 0, 129, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
                for i, v in enumerate(d): g.set('sv', v, i)
                g.tap('s'); g.run(30); g.tap('a'); m = 0
                while g.get('wy') != 128 and m < 300: g.run(1); m += 1
                back, into = 'urdl'[entry], 'dlur'[entry]; n += 1
                if how == 'late': g.run(12, '')
                for f in range(80): g.run(1, back+('a' if how == 'dodge' and f % 6 < 3 else 'e' if how == 'swap' and f in (6, 7, 30, 31) else ''))
                c = g.get('cur'); s = solid(g, c); a = g.get('pl', c, 'x'), g.get('pl', c, 'y'); g.run(40, into); b = g.get('pl', c, 'x'), g.get('pl', c, 'y'); went = abs(a[0]-b[0])+abs(a[1]-b[1]) >> 8
                if s or went < 8: bad += 1; print('area', area, 'gate', entry, how, 'marine', c, 'at', a[0] >> 8, a[1] >> 8, 'IN THE WALL' if s else '', 'then went', went)
                near = min(near, went)
for x, y in ((128, 3), (250, 116), (128, 217), (5, 116), (40, 6), (4, 60)):      # and if someone were in a wall after all, any direction leads out
    for key in 'udlr':
        g = GB(rom, dirty=n+1); g.run(150); g.tap('s'); g.run(30); g.tap('a'); g.run(16); g.tap('a'); m = 0; n += 1
        while g.get('wy') != 128 and m < 60: g.tap('s'); g.run(14); m += 1
        g.run(60, ''); c = g.get('cur'); g.set('pl', x << 8, c, 'x'); g.set('pl', y << 8, c, 'y'); g.set('pl', 99, c, 'inv'); g.run(60, key)
        if solid(g, c): bad += 1; print('still in the wall from', x, y, 'pressing', key)
print(n, 'cases,', bad, 'bad; every marine walked away at least', near, 'pixels', round(time.time()-t0, 1), 's')
