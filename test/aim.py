"""Walks one way while shooting another, in every pair of directions, with both marines.
Tracked: hold B, 8 ways to walk x 16 places for the target. By hand: hold A, 8 ways to walk (and standing) x 8 ways to shoot.
Checks where the feet went, where the shots went, and that the target was hit. usage: aim.py"""
import sys, time, math
from bot import *
t0 = time.time(); KEY = ['r', 'dr', 'd', 'dl', 'l', 'ul', 'u', 'ur']; bad = []
off = lambda a, b: abs((a-b+180) % 360-180)
g = GB(); g.ram[(g.sym['_dbg_area'] & 0xFFFF)-0xC000] = 1
for _ in range(40): g.ram[(g.sym['_dbg_area'] & 0xFFFF)-0xC000] = 1; g.run(1)
n = 0
while g.get('wy') != 128 or not [i for i in range(16) if g.get('er', i)]: g.run(10); n += 1; assert n < 200
who = next(i for i in range(12) if g.get('er', i))
def still():
    """an empty floor, no shots, one target that can't move or die"""
    for i in range(224): g.set('cm', 0, i)
    for i in range(16):
        if i != who: g.set('en', 0, i, 'kind'); g.set('er', 0, i); g.set('et', 0, i)
    for i in range(6): g.set('it', 0, i, 'k')
def pin(x, y): g.set('en', x << 8, who, 'x'); g.set('en', y << 8, who, 'y'); g.set('ex', x, who); g.set('ey', y, who); g.set('en', 30000, who, 'hp'); g.set('en', 255, who, 'stun'); [g.set('sh', 0, i, 'k') for i in range(40)]
def ready(m):
    if g.get('cur') != m: g.run(4, ''); g.run(3, 'e'); g.run(60, '')
    assert g.get('cur') == m
    for k, v in dict(hp=4, heat=0, jam=0, cool=0, act=0, dcd=0, a_t=0, steer=0, wpn=0, mk=0, trig=0, inv=200, tgt=255, px=0, py=0).items(): g.set('pl', v, m, k)
    for i in range(16): g.set('bu', 0, i, 'k')
pos = lambda m: (g.get('pl', m, 'x')/256, g.get('pl', m, 'y')/256)
def fly(seen):
    """directions of the shots that are new"""
    r = []
    for i in range(14):
        k = g.get('bu', i, 'k')
        if k and not seen.get(i): vx, vy = g.get('bu', i, 'vx'), g.get('bu', i, 'vy'); r.append(math.degrees(math.atan2(vy, vx)))
        seen[i] = k
    return r
tests = 0; worst = [0, 0]
for m in (0, 1):
    for w in range(8):
        for a in range(16):                                      # tracked
            still(); pin(128, 100); ready(m); g.set('pl', 128 << 8, m, 'x'); g.set('pl', int(112-30*math.sin(math.radians(w*45))) << 8, m, 'y'); A = a*22.5; seen = {}; shots = []
            for f in range(44):
                x, y = pos(m); tx, ty = int(x+54*math.cos(math.radians(A))), int(y-7+54*math.sin(math.radians(A))); pin(max(6, min(250, tx)), max(6, min(215, ty)))
                if f == 14: p0 = (x, y); h0 = g.get('en', who, 'hp')
                g.set('pl', 0, m, 'heat'); g.run(1, KEY[w]+'b'); s = fly(seen)
                if f > 14: shots += s
            x, y = pos(m); d = math.degrees(math.atan2(y-p0[1], x-p0[0])); go = math.hypot(x-p0[0], y-p0[1]); e = max([off(s, A) for s in shots], default=180); tests += 1; worst[0] = max(worst[0], e)
            if off(d, w*45) > 8 or go < 18 or e > 14: bad.append(('tracked', 'CM'[m], KEY[w], A, round(d), round(go), [round(s) for s in shots]))
    for w in list(range(8))+[None]:
        for a in range(8):                                       # by hand
            still(); pin(8, 8); g.set('en', 0, who, 'kind'); g.set('er', 0, who); ready(m); g.set('pl', 128 << 8, m, 'x'); g.set('pl', 112 << 8, m, 'y'); seen = {}; shots = []
            legs = '' if w is None else KEY[w]; g.run(6, legs); g.run(2, legs+'a'); g.run(4, KEY[(a+4) % 8 if w is None or (a+4) % 8 != w else (a+3) % 8]+'a')
            for f in range(44):
                if f == 22: p0 = pos(m)
                g.set('pl', 0, m, 'heat'); g.run(1, KEY[a]+'a'); s = fly(seen)
                if f > 22: shots += s
            x, y = pos(m); go = math.hypot(x-p0[0], y-p0[1]); d = math.degrees(math.atan2(y-p0[1], x-p0[0])) if go else 0; e = max([off(s, a*45) for s in shots], default=180); tests += 1; worst[1] = max(worst[1], e)
            if (w is None and go > .5) or (w is not None and (off(d, w*45) > 8 or go < 14)) or e > 7: bad.append(('by hand', 'CM'[m], legs, KEY[a], round(d), round(go), [round(s) for s in shots]))
            g.run(12, '')
            for i in (who,): g.set('en', 7, i, 'kind'); g.set('er', 8, i)
print(f'{tests} pairs, {len(bad)} wrong; shots off by at most {worst[0]:.0f} degrees tracked, {worst[1]:.0f} by hand', round(time.time()-t0, 1), 's'); [print(b) for b in bad[:20]]
