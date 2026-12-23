"""The picture of what is new for README: a storm of each giant, the Skyfire, a captain, the cutter, cover. usage: looks.py out.png [zoom]"""
import sys
from multiprocessing import Pool
from start import *
def seen(g):
    X, Y = g.get('scx') if '_scx' in g.sym else 0, g.get('scy') if '_scy' in g.sym else 0
    return sum(1 for q in range(40) if g.get('sh', q, 'k') and 0 < (g.get('sh', q, 'x') >> 8)-X < 160 and 0 < (g.get('sh', q, 'y') >> 8)-Y < 126)
def heal(g):
    for i in (0, 1): g.set('pl', 9, i, 'hp')
def storm(who):
    g = start(min(who, 8)+1, 6, w=((0, 9), (7, 2), (5, 0), (10, 3), (0, 8), (9, 7), (4, 0), (0, 5), (3, 0), (9, 0))[who], seed=who+5, watch=False); b = Bot(g, who+3); k = 0; best = (-1, None)
    while not g.get('bo_on') or g.get('b_st') == 0: step(g); k += 1
    while who == 9 and (g.get('who') != 9 or g.get('b_st') == 0):
        g.set('storms', 2); heal(g); g.run(1, 'b' if k % 40 < 30 else ''); k += 1
        if g.get('who') == 8: g.set('bo_hp', 1); g.set('bo_hp', 0, 1)
    for f in range(1500):
        heal(g); g.set('charge', 90+f//8 % 100)
        if g.get('b_st') == 1 and not g.get('bev') and not g.rd(0xC460): g.set('storms', who & 1); v = (g.get('bo_max') | g.get('bo_max', 1) << 8)*(3 if who & 1 else 6)//10; g.set('bo_hp', v & 255); g.set('bo_hp', v >> 8, 1)
        step(g, b.think())
        if g.rd(0xC460): n = seen(g)+4*(g.get('fx', 0, 'k') > 0); best = max(best, (n, f, g.shot()), key=lambda t: t[0])
        elif best[0] > 20: break
    return best[-1]
def other(what):
    if what == 'capt':
        g = start(6, 5, w=(10, 3), seed=9, watch=False); b = Bot(g, 3); best = (-1, None)
        for f in range(9000):
            heal(g); g.set('charge', 60); b.play(1); q = g.get('capt')
            if q < 16 and f > 200: best = max(best, (seen(g)+3*len(b.aliens()), g.shot()), key=lambda t: t[0]) if g.rd(0xC460) else best
            elif best[1]: break
            elif f % 150 == 0: [g.set('en', 1, i, 'hp') for i in range(16) if g.get('er', i)]
        return best[1]
    if what == 'sky':
        g = start(5, 3, w=(0, 2), seed=4, watch=False); b = Bot(g, 5); k = 0
        while len(b.aliens()) < 6 and k < 2500: heal(g); g.set('charge', 0); b.play(1); k += 1
        g.set('charge', 240); step(g, 'e', 3); best = (-1, None)
        for f in range(120): heal(g); step(g, b.think()); X, Y = g.get('scx'), g.get('scy'); n = sum(4 for _, x, y in b.aliens() if 8 < x-X < 152 and 8 < y-Y < 120)+seen(g)+(20 if 20 < g.get('sky_x')-X < 140 and 50 < g.get('sky_y')-Y < 110 else 0); best = max(best, (n, g.shot()), key=lambda t: t[0]) if 20 < g.get('sky_t') < 118 else best
        return best[1]
    if what == 'gold':                                        # a storm is over: every shot turns to gold and flies to the marine
        g = start(3, 6, w=(9, 0), seed=5, watch=False); b = Bot(g, 4); k = 0
        while not g.rd(0xC460) and k < 3000:
            heal(g); k += 1
            if g.get('bo_on') and g.get('b_st') == 1 and not g.get('bev'): g.set('storms', 1); v = (g.get('bo_max') | g.get('bo_max', 1) << 8)*3//10; g.set('bo_hp', v & 255); g.set('bo_hp', v >> 8, 1)
            step(g, b.think())
        for f in range(230): heal(g); step(g, b.think())
        g.set('sto', 1, 1); g.set('sto', 0, 2); step(g, '', 26); return g.shot()
    if what == 'cut':
        g = start(4, 2, w=(1, 7), seed=6, watch=False); b = Bot(g, 3)
        for f in range(4000):
            heal(g); g.set('charge', 130); c = g.get('cur'); x, y = g.get('pl', c, 'x') >> 8, (g.get('pl', c, 'y') >> 8)-9; A = b.aliens(); k = b.think()
            if A and min(math.hypot(a[1]-x, a[2]-y) for a in A) < 22 and not g.get('pl', c, 'act'): k = k.replace('b', '')+('b' if f & 1 else '')
            g.run(1, k)
            if g.get('pl', c, 'act') == 1 and g.get('pl', c, 'ddir') == 64 and g.get('pl', c, 't') == 13 and len(A) > 3: return g.shot()
    g = start(1, 1, w=(0, 7), seed=4, watch=False); g.set('dbg_n', 0); g.set('dbg_kind', 1); step(g, '', 30); heal(g)          # cover: behind the rocks, shots from the other side
    for i in range(2): g.set('pl', 91 << 8, i, 'x'); g.set('pl', 160 << 8, i, 'y'); g.set('pl', 0, i, 'still')
    low = [i for i in range(224) if g.get('cm', i) & 128]
    for c in low:
        x, y = (c & 15)*16-5, (c >> 4)*16+9
        if g.get('cm', (y & 0xF0) | x >> 4) == 0 and g.get('cm', (y & 0xF0) | (x-14) >> 4) == 0:
            for i in range(2): g.set('pl', x << 8, i, 'x'); g.set('pl', y << 8, i, 'y'); g.set('pl', 0, i, 'still')
            step(g, '', 20)
            for q in range(9): [g.set('sh', v, q, f) for f, v in (('x', (x+18+q*8) << 8), ('y', (y-8-(q % 3-1)*5) << 8), ('vx', -20), ('vy', 0), ('t', 90), ('k', 1))]
            step(g, '', 12); return g.shot()
def one(j): return storm(j) if isinstance(j, int) else other(j)
if __name__ == '__main__':
    with Pool(int(os.environ.get('J', 5))) as p: I = p.map(one, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 'gold', 'sky', 'capt', 'cut', 'cover'], 1)
    print([i is not None for i in I]); I = [i for i in I if i]; sheet(I, 5 if len(I) > 12 else 4, sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2)
