"""The Gravity gun's ball always bursts: when B is pressed again and when its time is up, alone, with an alien in its middle and against a wall.
Flames, frost and other shots that go through aliens end in time as well. usage: burst.py"""
import sys, time
from bot import *
t0 = time.time(); bad = []; done = touch = 0
def game(w, seed=1):
    g = GB(dirty=seed); g.watch(at='_post'); g.run(150); d = [0, 0, 1, 0, 1, 2, 1, *range(6), w, 0, 9, 9, 9, 9, 0, *[0]*12, 0, 0, 255, 15, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    for i, v in enumerate(d): g.set('sv', v, i)
    g.tap('s'); g.run(30); g.tap('a'); m = 0
    while g.get('wy') != 128 and m < 300: g.run(1); m += 1
    g.run(40, ''); return g
def step(g, keys):
    t = g.get('tick'); n = 0; g.set('pl', 5, g.get('cur'), 'inv'); g.set('pl', 0, g.get('cur'), 'heat')
    while n < 9:
        g.run(1, keys); n += 1
        if g.get('tick') != t: break
balls = lambda g: [i for i in range(16) if g.get('bu', i, 'k') == 8]
g = game(8, 3); how_n = {'alien': 0, 'free': 0, 'wall': 0}
for how in how_n:
    for wait in [*range(46, 62), 200]:
        n = 0
        while balls(g) and n < 260: step(g, ''); n += 1
        for _ in range(16): step(g, '')
        n = 0
        while not balls(g) and n < 60: step(g, 'b' if n & 4 else ''); n += 1
        b = balls(g)
        if not b: bad.append((how, wait, 'no ball')); continue
        b = b[0]; k = 0
        for k in range(1, 260):
            bx, by = g.get('bu', b, 'x'), g.get('bu', b, 'y'); mid = how == 'alien'
            for e in range(12):                              # one sits in the middle all the time; the others stay far away: B must not become a stab
                if not g.get('er', e): continue
                g.set('en', bx if mid else 0xE800, e, 'x'); g.set('en', by+0x600 if mid else 0xA800, e, 'y'); g.set('en', 60, e, 'hp')
                touch += mid and abs(g.get('ex', e)-(bx >> 8)) < 5 and abs(g.get('ey', e)-(by >> 8)) < 5; mid = False
            if how == 'wall' and k == 8: g.set('bu', 0x0800, b, 'x'); g.set('bu', 0x5800, b, 'y')
            step(g, 'b' if k >= wait and (k-wait)%6 < 3 else '')
            if not balls(g): break
        done += 1; how_n[how] += 1; late = k-(wait if wait < 200 else 110)
        if late > 20: bad.append((how, wait, 'gone after', k))
for w in (2, 7, 0, 9):                                       # flames, frost, bullets steered by hand: none lives longer than its time
    g = game(w, w+2); most = 0
    for n in range(500):
        step(g, 'b' if n % 60 < 50 else ''); most = max([most]+[g.get('bu', i, 't') for i in range(16) if g.get('bu', i, 'k') and g.get('bu', i, 'k') < 9 and g.get('bu', i, 'k') != 7])
    done += 1
    if most > 60: bad.append(('gun', w, 'timer', most))
for b in bad: print('FAIL', *b)
print(f'{done} cases {how_n}, {touch} touches: {len(bad)} bad, {time.time()-t0:.0f} s'); sys.exit(bool(bad) or touch < 200)
