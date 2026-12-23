"""Plays the game: keeps away from what bites, shoots in bursts, dodges what flies at it."""
import math, random
from gb import *
DIR = {(0, 1): 'd', (-1, 1): 'dl', (-1, 0): 'l', (-1, -1): 'ul', (0, -1): 'u', (1, -1): 'ur', (1, 0): 'r', (1, 1): 'dr'}

REACH = [130, 52, 46, 70, 150, 110, 130, 46, 90, 130, 70, 44]       # how near each weapon wants to be
B_ROD = 11
AT = (2, 1, 2, 3, 3, 2, 2, 2, 3, 1, 3, 1)                      # where on the bar each weapon has its mark (rl_at in src/main.c)
class Bot:
    """style: 'good' bursts, dodges and flanks; 'hold' stands and holds fire while anything lives; 'run' holds fire and runs about.
    'quick' is good without bursts: it fires until the gun runs hot and times the reload like a person does; 'runq' is run with timed reloads; 'mash' is run, hammering B in a jam"""
    def __init__(s, g, seed=1, style='good', pad=0): s.g = g; s.seed = seed; s.r = random.Random(seed); s.style = style; s.t = 0; s.dir = (0, 0); s.hold = 0; s.busy = 0; s.keys = ''; s.pad = pad; s.stuck = 0; s.old = (0, 0); s.goal = None; s.quiet = s.sum = 0; s.reach = 140; s.w = 0; s.plan = 0; s.done = [0, 0, 0]
    ATT = (3, 4, 5, 6, 7)
    def me(s): return s.g.get('cur')
    def aliens(s): return [(i, s.g.get('ex', i), s.g.get('ey', i)) for i in range(16) if s.g.get('er', i)]
    def solid(s, x, y): return any(s.g.get('cm', (int(b) & 0xF0) | int(a) >> 4) & 5 for a in (x-6, x+5) for b in (y-4, y+3)) if 2 < x < 254 and 2 < y < 222 else True
    def path(s, x, y, gx, gy):
        """first step of the shortest walk to a point, as a unit vector, or None"""
        cm = [s.g.get('cm', i) for i in range(224)]; ok = lambda a, b: 0 <= a < 16 and 0 <= b < 14 and not cm[b*16+a] & 5
        S, T = (int(x) >> 4, int(y) >> 4), (int(gx) >> 4, int(gy) >> 4); D = {T: 0}; q = [T]
        while q:
            c = q.pop(0)
            if c == S: break
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c[0]+dx, c[1]+dy)
                if n not in D and (ok(*n) or n == S): D[n] = D[c]+1; q.append(n)
        if S not in D: return None
        if S == T: d = (gx-x, gy-y)
        else: n = min(((S[0]+dx, S[1]+dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (S[0]+dx, S[1]+dy) in D), key=D.get); d = (n[0]*16+8-x, n[1]*16+9-y)
        l = math.hypot(*d) or 1; return d[0]/l, d[1]/l
    def aims(s, x, y):
        """where it wants to be: a prize, the ring, a way out"""
        g = s.g
        for k in range(6):
            if g.get('it', k, 'k') > 2 and not s.aliens(): return g.get('it', k, 'x'), g.get('it', k, 'y')
        if g.get('sp_r') and math.hypot(x-g.get('sp_x'), y-g.get('sp_y')) > 22: return g.get('sp_x'), g.get('sp_y')
        w = [i for i in range(4) if g.get('sign', i)]
        if w: return [(128, 2), (253, 112), (128, 222), (2, 112)][w[(s.seed+g.get('depth')) % len(w)]]
        A = s.aliens(); h = sum(max(g.get('en', i, 'hp'), 0) for i, _, _ in A); s.quiet = 0 if h < s.sum else s.quiet+1; s.sum = h
        if g.get('bo_on') and y < g.get('by')+6: p = (g.get('bx'), min(g.get('by')+min(s.reach, 80), 206)); return p if math.hypot(p[0]-x, p[1]-y) > 26 else None        # not behind a giant
        N = [a for a in A if g.get('en', a[0], 'kind') == 21] or A
        if A and (s.quiet > 12 or N is not A or min(math.hypot(a[1]-x, a[2]-y) for a in A) > s.reach): a = min(N, key=lambda a: math.hypot(a[1]-x, a[2]-y)); return (a[1], a[2]+4) if math.hypot(a[1]-x, a[2]-y) > (24 if s.quiet > 90 else min(40, s.reach)) else None
        return None
    def rod(s, g, i, near):
        """the arc rod: every press puts it down anew. Plant it close to them, walk away, hold B as long as something stands on the line"""
        if not getattr(s, 'arc', 0):
            if g.get('pl', i, 'heat') < 90 and near < 66 and not g.get('pl', i, 'jam'): s.arc = 1; s.miss = 0; return True
            return False
        R = [(g.get('bu', k, 'x') >> 8, g.get('bu', k, 'y') >> 8) for k in range(16) if g.get('bu', k, 'k') == B_ROD and g.get('bu', k, 'own') == i]; x, y = g.get('pl', i, 'x') >> 8, (g.get('pl', i, 'y') >> 8)-9; s.miss += 1
        for a, b in R:
            n = max(1, (x-a)**2+(y-b)**2)
            for k, ax, ay in s.aliens(): t = min(1, max(0, ((ax-a)*(x-a)+(ay-b)*(y-b))/n)); s.miss = 0 if math.hypot(a+t*(x-a)-ax, b+t*(y-b)-ay) < g.get('er', k)+2 else s.miss
        if s.miss > 40 or g.get('pl', i, 'heat') > 235 or g.get('pl', i, 'jam'): s.arc = 0; return False
        return True
    def trigger(s, g, i, cool):
        """how each weapon wants to be used"""
        w = g.get('pl', i, 'wpn'); near = min((math.hypot(ax-(g.get('pl', i, 'x') >> 8), ay-(g.get('pl', i, 'y') >> 8)+6) for _, ax, ay in s.aliens()), default=99)
        if w == 4: return g.get('pl', i, 'chg') < 45 or s.t % 50 < 2 and False            # charge, let go
        if w == 6: s.w = (s.w+1) % 44; return s.w > 14                                    # sweep, let go
        if w == 8: s.w = (s.w+1) % 52; return s.w in (1, 2, 3) or s.w in (36, 37, 38)      # throw, burst
        if w == 10: s.w = (s.w+1) % 64; return s.w < 44                                   # stick some, blow them
        if w == 3: return s.rod(g, i, near)
        if w == 11: s.w = (s.w+1) % 30; return s.w < 3 and near < 60
        if w in (1, 2, 7): return cool and near < s.reach+14
        return cool
    def think(s):
        k = s.think_(); g = s.g; i = s.me(); j = g.get('pl', i, 'jam')
        if s.style in ('good', 'quick') and g.get('charge') >= 240 and s.t % 4 < 2:            # Skyfire: when the air is full, the pack is big, a giant storms, or it hurts
            A = len(s.aliens()); n = sum(1 for q in range(40) if g.get('sh', q, 'k') & 3)
            if A and (n > 14 or A > 5 or g.get('capt') != 255 or g.get('pl', i, 'hp') < 4 or (g.get('bo_on') and (g.rd(0xC460) or g.get('b_st') == 1))): return k.replace('e', '')+'e'
        if s.style in ('hold', 'run') or not j: s.plan = 0; return k
        k = k.replace('b', ''); rl = g.get('pl', i, 'rl')
        if s.style == 'mash': return k+('b' if s.t & 4 else '')
        if not s.plan: s.plan = round(s.r.gauss(8+AT[g.get('pl', i, 'wpn')]*16+7, 4)) if s.r.random() > .1 else 200; s.done[0] += 1
        return k+('b' if s.plan <= rl < s.plan+3 else '')
    def think_(s):
        g = s.g; s.t += 1; i = s.me(); x, y = g.get('pl', i, 'x') >> 8, g.get('pl', i, 'y') >> 8; A = s.aliens()
        s.reach = REACH[g.get('pl', i, 'wpn')]
        if s.style == 'hold' and A: s.keys = ''; return 'b'
        if s.style in ('good', 'quick') and g.get('bo_on') and g.get('who') == 7 and g.get('b_st') == 3 and 3 <= g.get('b_i') <= 6:      # the Climber's shadow: run, and dodge out of it when it stops
            bx, by = g.get('bx'), g.get('by'); f = lambda d: min(math.hypot(x+d[0]/math.hypot(*d)*40-bx, y+d[1]/math.hypot(*d)*40-by), 70)-(60 if s.solid(x+d[0]*12, y+d[1]*12) or s.solid(x+d[0]*24, y+d[1]*24) else 0)-.05*math.hypot(x+d[0]*40-128, y+d[1]*40-120)
            if s.t % 8 == 1 or not s.keys: s.dir = max(DIR, key=f); s.keys = DIR[s.dir]
            return s.keys+('a' if g.get('b_i') == 5 and s.t % 8 < 4 and math.hypot(x-bx, y-by) < 40 and not g.get('pl', i, 'dcd') else '')
        if s.t % 4 == 1 or not s.keys:
            best = None; go = s.aims(x, y); go = go and s.path(x, y, *go)
            S = [(g.get('sh', k, 'x') >> 8, g.get('sh', k, 'y') >> 8, g.get('sh', k, 'vx')/16, g.get('sh', k, 'vy')/16) for k in range(40) if g.get('sh', k, 'k') and not g.get('sh', k, 'k') & 4]
            if go and (not A or s.quiet > 60 and min(math.hypot(a[1]-x, a[2]-y+6) for a in A) > (24 if s.quiet > 90 else 44)) and (not S or s.quiet > 200): s.dir = min(DIR, key=lambda d: -(d[0]*go[0]+d[1]*go[1])/math.hypot(*d)); s.keys = DIR[s.dir]; s.near = 99; return s.keys+('b' if A and s.t % 50 < 26 else '')
            MK = [(g.get('mk_x', j), g.get('mk_y', j)) for j in range(6) if g.get('mk_t', j)] if g.get('mk_n') else []; bz = None
            if g.get('bo_on') and g.get('b_st') in s.ATT: bz = g.get('bx'), min(g.get('by')+16, 220)
            for d in list(DIR)+[(0, 0)]:
                n = math.hypot(*d) or 1; q = 0; nx, ny = x, y
                for st in (8, 18, 30):
                    px, py = x+d[0]/n*st, y+d[1]/n*st
                    if s.solid(px, py): q += {8: 30, 18: 6, 30: 1.5}[st]; break
                    nx, ny = px, py
                    for _, ax, ay in A: e = math.hypot(ax-px, ay-py+6); q += 900/(e*e+60)*(2.2 if e < 26 else 1)
                    for ax, ay in MK: e = math.hypot(ax-px, ay-py); q += 2600/(e*e+260) if e < 60 else 0
                    if bz: e = math.hypot(bz[0]-px, bz[1]-py); q += 9000/(e*e+900) if e < 100 else 0
                    for sx, sy, vx, vy in S: t = st/1.3; e = math.hypot(sx+vx*t-px, sy+vy*t-py+8); q += 260/(e*e+20)
                q += .012*math.hypot(nx-128, ny-112)+(.25 if d != s.dir else 0)+s.r.random()*.1
                if go: q -= (.22 if s.g.get('sp_r') else .07+min(s.quiet, 200)*.002 if A else .3)*((nx-x)*go[0]+(ny-y)*go[1])
                for k in range(6):
                    if g.get('it', k, 'k'): q += .012*math.hypot(nx-g.get('it', k, 'x'), ny-g.get('it', k, 'y'))
                if best is None or q < best[0]: best = (q, d)
            s.dir = best[1]; s.keys = DIR.get(s.dir, '')
            s.near = min([math.hypot(ax-x, ay-y+6) for _, ax, ay in A]+[math.hypot(a-x, b-y+8)+6 for a, b, _, _ in S], default=99)
        k = s.keys
        if s.style in ('good', 'quick'):
            if s.near < 20 and s.dir != (0, 0) and not g.get('pl', i, 'dcd') and s.busy == 0: s.busy = 6
            if s.busy: s.busy -= 1; return k+('a' if s.busy > 2 else '')
            heat = g.get('pl', i, 'heat')
            if s.hold > 0: s.hold -= 1
            elif s.hold < 0: s.hold += 1
            if s.hold == 0: s.hold = 34 if heat < 120 else -30
            if s.style == 'quick': s.hold = 34
            if A and s.trigger(g, i, s.hold > 0): k += 'b'
            if s.quiet > 240 and s.t % 200 == 0 and g.get('pl', i ^ 1, 'hp'): k += 'e'          # this gun won't do it
            elif g.get('pl', i, 'hp') < 3 and g.get('pl', i ^ 1, 'hp') > g.get('pl', i, 'hp') and s.t % 40 == 0: k += 'e'
        else: k += 'b' if A else ''
        return k
    def play(s, n, every=0, keep=None):
        for _ in range(n):
            s.g.run(1, s.think())
            if every and keep is not None and s.t % every == 0: keep.append(s.g.shot())
