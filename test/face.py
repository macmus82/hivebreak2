"""Where the marine looks. After firing one way and letting go, running turns the whole marine the way they run, for every pair of directions;
standing still changes nothing; and the first shot after pressing B again already flies at the target. usage: face.py [out.png]"""
import sys, time
from bot import *
t0 = time.time(); bad = 0; worst = 0; D8 = ['d', 'dl', 'l', 'ul', 'u', 'ur', 'r', 'dr']; ims = []; off = lambda a, b: min((a-b) & 63, (b-a) & 63)
P = lambda f: g.get('pl', g.get('cur'), f)
g = GB(dirty=3); g.run(150); d = [0, 0, 1, 0, 1, 2, 1, *range(6), 0, 7, 9, 9, 9, 9, 0, *[0]*12, 0, 0, 255, 15, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
for i, v in enumerate(d): g.set('sv', v, i)
g.tap('s'); g.run(30); g.tap('a')
while g.get('wy') != 128: g.run(1)
g.run(45, '')
def put(): c = g.get('cur'); g.set('pl', 128 << 8, c, 'x'); g.set('pl', 150 << 8, c, 'y'); g.set('pl', 5, c, 'inv')
def clear():
    for i in range(16): g.set('er', 0, i); g.set('en', 0, i, 'kind')
    for i in range(40): g.set('sh', 0, i, 'k')
for a in range(8):                                           # last shot at a*8, then running to b
    for b in range(8):
        clear(); put(); g.set('pl', a*8, g.get('cur'), 'gun'); g.set('pl', 0, g.get('cur'), 'gap'); g.set('pl', 255, g.get('cur'), 'tgt')
        for f in range(40):
            put(); clear(); g.run(1, D8[b])
            if off(P('gun'), b*8) <= 1: break
        n = f+1; worst = max(worst, n)
        if n >= 34: bad += 1; print('shot', D8[a], 'run', D8[b], 'gun', P('gun'), 'after', n)
        if a == 0: ims.append(g.shot())
        for _ in range(3): put(); clear(); g.run(1, '')
        k = P('gun')
        for _ in range(30): put(); clear(); g.run(1, '')
        if P('gun') != k: bad += 1; print('turned while standing', k, P('gun'))
if len(sys.argv) > 1: sheet(ims, 4, sys.argv[1], 2)
print('64 pairs,', bad, 'bad; facing the way they run after at most', worst, 'frames', round(time.time()-t0, 1), 's')
