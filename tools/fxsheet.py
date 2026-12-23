"""The sprites that are always in memory: shots, flashes, sparks, pickups. Each piece is 8x16."""
import math, sys
import numpy as np
import spr
SS = 6


def cv(w=8, h=16): y, x = np.mgrid[0:h*SS, 0:w*SS]; return (x+.5)/SS, (y+.5)/SS, np.full((h*SS, w*SS), -9.)
def down(v, lv, w, h):
    """value field -> colours by levels"""
    a = np.where(v < -8, -9, v).reshape(h, SS, w, SS).mean((1, 3)); o = np.zeros((h, w), np.uint8)
    for i, t in enumerate(lv): o[a > t] = i+1
    return o
def seg(x, y, ax, ay, bx, by): dx, dy = bx-ax, by-ay; t = np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy+1e-9), 0, 1); return np.hypot(x-ax-t*dx, y-ay-t*dy), t
def px(rows, w=8, h=16, y0=0):
    o = np.zeros((h, w), np.uint8)
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c in '123': o[y0+j, i] = int(c)
    return o


def streak(ang, ln, r):
    """a shot flying along ang (0 south, clockwise), bright in front"""
    x, y, v = cv(); dx, dy = -math.sin(ang), math.cos(ang); d, t = seg(x, y, 4-dx*ln/2, 8-dy*ln/2, 4+dx*ln/2, 8+dy*ln/2); q = (r*(.55+.45*t)-d)/r; return down(q*1.0+t*.9*(q > 0), (0.02, .55, 1.0), 8, 16)
def ball(r, cx=4, cy=8, w=8, h=16, lv=(0, .30, .62), sq=1.): x, y, v = cv(w, h); return down(1-np.hypot(x-cx, (y-cy)*sq)/r, lv, w, h)
def puff(r, seed, w=8, h=16, lv=(.0, .28, .6), cx=None, cy=None, rough=.45):
    x, y, v = cv(w, h); cx = w/2 if cx is None else cx; cy = h/2 if cy is None else cy; a = np.arctan2(y-cy, x-cx); g = np.random.default_rng(seed); q = sum(np.cos(a*k+g.uniform(0, 6.3))/k for k in (2, 3, 5))*rough*.6
    return down(1-np.hypot(x-cx, y-cy)/(r*(1+q*.5)), lv, w, h)
def star(r, n, seed, w=16, h=16, lv=(.0, .25, .55), thin=.75):
    x, y, v = cv(w, h); a = np.arctan2(y-h/2, x-w/2); g = np.random.default_rng(seed); d = np.hypot(x-w/2, y-h/2); sp = np.abs(np.cos(a*n/2+(0 if n == 8 else g.uniform(0, 3))))**6; return down(1-d/(r*(1-thin+thin*sp)+.01), lv, w, h)
def ringp(r, th, w=16, h=16, lv=(0, .45, .8)): x, y, v = cv(w, h); return down(1-np.abs(np.hypot(x-w/2, y-h/2)-r)/th, lv, w, h)
def dots(pts, w=16, h=16):
    o = np.zeros((h, w), np.uint8)
    for x, y, c, s in pts:
        for b in range(s):
            for a in range(s):
                if 0 <= int(y)+b < h and 0 <= int(x)+a < w: o[int(y)+b, int(x)+a] = c
    return o
def burst(k, n, seed, c=(3, 2, 1), r0=2., r1=7.):
    g = np.random.default_rng(seed); a = g.uniform(0, 6.283, n); q = r0+(r1-r0)*k*g.uniform(.5, 1, n); return dots([(8+math.cos(t)*z, 8+math.sin(t)*z, c[min(int(k*3), 2)] if i % 3 else c[min(int(k*3)+1, 2)], 2 if (k < .5 and i % 2) else 1) for i, (t, z) in enumerate(zip(a, q))])


SHEET = []
MIRROR = {'MUZ', 'BALL', 'RING', 'SHIELD', 'CRATE', 'SENTRY'}     # the right half is the left one turned over
def add(name, img, pal):
    """pieces left to right"""
    n = 1 if name in MIRROR else img.shape[1]//8; SHEET.append((name, [img[:, i*8:i*8+8] for i in range(n)], pal))


for i in range(5): add(f'TRACE{i}', streak(i*math.pi/8, 9 if i < 3 else 7.6, 1.55), 3)       # 0 = up and down ... 4 = left and right
add('HEART', px(['.11..11.', '13311331', '13333331', '13333331', '13233231', '.132231.', '..1331..', '...11...'], y0=5), 3); add('SKULL', px(['.111111.', '13333331', '13333331', '13113113', '13113113', '13333331', '.131131.', '.131131.', '..1111..'], y0=4), 3)
add('BEAM2', streak(math.pi/4, 11, 1.3), 4); add('RAIN', px(['.....3..', '.....2..', '....32..', '....2...', '...32...', '...2....', '..32....', '..2.....'], y0=4), 4); add('FLAKE', px(['..3.....', '.323....', '..3.....'], y0=6), 3); add('DOTS', ringp(3.1, 1.5, 8, 16), 4)
add('PELLET', ball(2.3), 3); add('ACID0', ball(4.1, lv=(0, .20, .50)), 7); add('ACID1', ball(4.1, lv=(0, .26, .66)), 7)
add('FLAME0', puff(2.6, 1), 3); add('FLAME1', puff(3.9, 2, lv=(0, .3, .7)), 3); add('FLAME2', puff(7.4, 3, 16, lv=(0, .25, .62)), 3); add('FLAME3', puff(7.2, 7, 16, lv=(.05, .5, .9)), 3)
add('SAW', px(['..3..3..', '.32223..', '3221223.', '.2133122', '.2133122', '3221223.', '.32223..', '..3..3..'], y0=4), 4)
add('MUZ', star(7.6, 8, 1, lv=(.0, .22, .5)), 3); add('SPARK', star(4.6, 6, 4, 8, lv=(0, .2, .45)), 3)
add('GORE0', burst(.25, 14, 3), 7); add('GORE1', burst(.6, 16, 4), 7)
add('BIT0', burst(.35, 12, 8), 3); add('BIT1', burst(1., 12, 9), 3)
add('ZAP0', px(['..3.....', '..23....', '...23...', '....3...', '...32...', '..32....', '.32.....', '.3......', '.23.....', '..23....', '...23...', '....23..', '....32..', '...32...', '..32....', '..3.....']), 4)
add('ZAP1', px(['.3......', '323...3.', '3.23.323', '...232.2', '....3...'], y0=5), 4)
add('BOMB', px(['..11....', '.1321...', '.13221..', '1322221.', '1222221.', '1122211.', '.11111..'], y0=5), 3)
add('ROD', px(['...3....', '..323...', '...3....', '...2....', '...2....', '...2....', '...2....', '...2....', '..121...', '.12221..', '.11111..'], y0=2), 4)
add('RET', px(['333.....', '3.......', '3.......'], y0=0), 4)
add('MED', px(['.111111.', '13333331', '13311331', '13111131', '13111131', '13311331', '13333331', '.111111.'], y0=5), 3)
add('CORE', px(['...11...', '..1331..', '.132231.', '13222231', '12233221', '.122221.', '..1221..', '...11...'], y0=5), 4)
add('CRATE', px(['.11111111111111.', '1222222222222221', '1233333333333321', '1232222222222321', '1232113333112321', '1232133333312321', '1232113333112321', '1232222222222321', '1233333333333321', '1222222222222221', '1111111111111111', '1212121212121211', '.11111111111111.'], 16, y0=2), 3)
add('LOG', px(['.11111..', '1333331.', '1311131.', '1333331.', '1311131.', '1333331.', '1311331.', '1333331.', '.11111..'], y0=4), 4)
add('RBAR', px(['11111111', '22222222', '11111111'], y0=3), 3)            # the reload bar: the track, the mark to hit, what runs along it
add('RZONE', px(['11111111', '12333321', '12333321', '12333321', '12333321', '12333321', '11111111'], y0=1), 4); add('RMARK', px(['.111....', '1131....', '.131....', '.131....', '.131....', '.131....', '.131....', '1131....', '.111....'], y0=0), 3)
add('SENTRY', px(['....1111........', '...133331.......', '..13222231......', '..12222221......', '..12133121......', '..12133121......', '...122221.......', '..1.1221.1......', '.1..1221..1.....', '1..1.11.1..1....'], 16, y0=4)[:, :], 1)
add('SHIELD', px(['1111111111111111', '1333333333333331', '1322222222222231', '1321111111111231', '1321222222221231', '1321222222221231', '1321111111111231', '1322222222222231', '1322222222222231', '1332222222222331', '.13322222222331.', '..133333333331..', '...1111111111...'], 16, y0=2), 0)
add('BALL', ball(6.6, 8, 8, 16, lv=(0, .12, .82)), 4); add('RING', ringp(6.2, 2.0), 4)
add('SHARD', px(['...3....', '..33....', '..323...', '.3223...', '.1223...', '..121...', '...1....'], y0=5), 4)
FIRST = 16           # piece number of the first one: the marines come before it
OBPAL = [None, None, None, [(120, 24, 8), (255, 140, 24), (255, 244, 180)], [(24, 48, 140), (64, 184, 255), (232, 255, 255)]]


def build(pk):
    n = FIRST; data = b''
    for name, L, pal in SHEET: pk.define('T_'+name, n*2); pk.define('P_'+name, pal); data += b''.join(spr.tiles816(t) for t in L); n += len(L)
    assert n <= 64, n; print(n); pk.define('N_FX', n-FIRST); pk.add('FX', data); print('effects:', n-FIRST, 'pieces')


if __name__ == '__main__':
    from PIL import Image
    pal = {0: [(20, 24, 30), (62, 116, 62), (166, 214, 116)], 1: [(12, 14, 34), (52, 92, 176), (138, 196, 248)], 3: OBPAL[3], 4: OBPAL[4], 7: [(24, 70, 24), (110, 210, 40), (236, 255, 160)]}; row = []
    for name, L, p in SHEET: l = np.array([(60, 60, 84)]+pal[p], np.uint8); row += [l[np.pad(np.hstack(L), 1)]]
    W = 200; rows = []; cur = []
    for r in row:
        if sum(c.shape[1] for c in cur)+r.shape[1] > W: rows.append(np.hstack(cur)); cur = []
        cur.append(r)
    rows.append(np.hstack(cur)); a = np.vstack([np.pad(r, ((0, 0), (0, W-r.shape[1]), (0, 0))) for r in rows]); im = Image.fromarray(a); im.resize((im.width*5, im.height*5), 0).save(sys.argv[1])
