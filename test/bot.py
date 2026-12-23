"""Plays the game: keeps away from what bites, shoots in bursts, dodges what flies at it."""
import math, random
from gb import *
DIR = {(0, 1): 'd', (-1, 1): 'dl', (-1, 0): 'l', (-1, -1): 'ul', (0, -1): 'u', (1, -1): 'ur', (1, 0): 'r', (1, 1): 'dr'}


class Bot:
    """style: 'good' bursts, dodges and flanks; 'hold' only holds fire and stands; 'run' holds fire and runs about"""
    def __init__(s, g, seed=1, style='good', pad=0): s.g = g; s.r = random.Random(seed); s.style = style; s.t = 0; s.dir = (0, 0); s.hold = 0; s.busy = 0; s.keys = ''; s.pad = pad; s.stuck = 0; s.old = (0, 0); s.goal = None
    def me(s): return s.g.get('cur')
    def aliens(s): return [(i, s.g.get('ex', i), s.g.get('ey', i)) for i in range(16) if s.g.get('er', i)]
    def solid(s, x, y): return any(s.g.get('cm', (int(b) & 0xF0) | int(a) >> 4) & 5 for a in (x-6, x+5) for b in (y-4, y+3)) if 8 < x < 248 and 8 < y < 218 else True
    def think(s):
        g = s.g; s.t += 1; i = s.me(); x, y = g.get('pl', i, 'x') >> 8, g.get('pl', i, 'y') >> 8; A = s.aliens()
        if s.style == 'hold': return 'b'
        if s.t % 4 == 1 or not s.keys:
            best = None
            S = [(g.get('sh', k, 'x') >> 8, g.get('sh', k, 'y') >> 8, g.get('sh', k, 'vx')/16, g.get('sh', k, 'vy')/16) for k in range(24) if g.get('sh', k, 'k')]
            for d in list(DIR)+[(0, 0)]:
                n = math.hypot(*d) or 1; q = 0; nx, ny = x, y
                for st in (8, 18, 30):
                    px, py = x+d[0]/n*st, y+d[1]/n*st
                    if s.solid(px, py): q += 60/st*4; break
                    nx, ny = px, py
                    for _, ax, ay in A: e = math.hypot(ax-px, ay-py+6); q += 900/(e*e+60)*(2.2 if e < 26 else 1)
                    for sx, sy, vx, vy in S: t = st/1.3; e = math.hypot(sx+vx*t-px, sy+vy*t-py+8); q += 260/(e*e+20)
                q += .012*math.hypot(nx-128, ny-112)+(.25 if d != s.dir else 0)+s.r.random()*.1
                if s.goal: q += .05*math.hypot(nx-s.goal[0], ny-s.goal[1])
                for k in range(6):
                    if g.get('it', k, 'k'): q += .012*math.hypot(nx-g.get('it', k, 'x'), ny-g.get('it', k, 'y'))
                if best is None or q < best[0]: best = (q, d)
            s.dir = best[1]; s.keys = DIR.get(s.dir, '')
            s.near = min([math.hypot(ax-x, ay-y+6) for _, ax, ay in A]+[math.hypot(a-x, b-y+8)+6 for a, b, _, _ in S], default=99)
        k = s.keys
        if s.style == 'good':
            if s.near < 20 and s.dir != (0, 0) and not g.get('pl', i, 'dcd') and s.busy == 0: s.busy = 6
            if s.busy: s.busy -= 1; return k+('a' if s.busy > 2 else '')
            heat = g.get('pl', i, 'heat')
            if s.hold > 0: s.hold -= 1
            elif s.hold < 0: s.hold += 1
            if s.hold == 0: s.hold = 34 if heat < 120 else -30
            if A and s.hold > 0: k += 'b'
            if g.get('pl', i, 'hp') < 3 and g.get('pl', i ^ 1, 'hp') > g.get('pl', i, 'hp') and s.t % 40 == 0: k += 'e'
        else: k += 'b' if A else ''
        return k
    def play(s, n, every=0, keep=None):
        for _ in range(n):
            s.g.run(1, s.think())
            if every and keep is not None and s.t % every == 0: keep.append(s.g.shot())
