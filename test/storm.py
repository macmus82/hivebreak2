"""Can the storms be survived? A careful player who looks 48 steps ahead goes through both storms of every giant without firing a shot. usage: storm.py giants easy|hard [good] [out.png]
good: the ordinary bot instead, firing. Prints for every storm: steps, most shots at once, times shot, times bitten by the giant's brood (the careful one never shoots them)."""
import sys, time
from start import *
t0 = time.time(); WHO = [int(c) for c in sys.argv[1].split(',')]; HARD = sys.argv[2] == 'hard'; GOOD = 'good' in sys.argv; out = next((a for a in sys.argv if a.endswith('.png')), None)
MOVE = [(0, 0)]+list(DIR); D2 = {(0, 0): ''}; D2.update(DIR); Q = 4; H = 12
class Care(Bot):
    """moves so that it is still unhurt after 48 steps, if there is such a way, and as far from everything as it can"""
    def think(s):
        g = s.g; s.t += 1
        if s.t % 2 == 0 and s.keys is not None: return s.keys
        i = s.me(); X, Y = g.get('pl', i, 'x')/256, g.get('pl', i, 'y')/256; sp = (1.25, 1.5)[i]*Q; n = 25
        S = np.array([(g.get('sh', k, 'x')/256, g.get('sh', k, 'y')/256, g.get('sh', k, 'vx')/16, g.get('sh', k, 'vy')/16) for k in range(40) if g.get('sh', k, 'k') & 7 in (1, 2, 3)]).reshape(-1, 4)
        B = [(g.get('ex', k), g.get('ey', k), g.rd(0xC430+k)) for k in range(16) if g.rd(0xC430+k)]
        px = X+(np.arange(-n, n+1))*sp/2; py = Y+(np.arange(-n, n+1))*sp/2; gx, gy = np.meshgrid(px, py)
        ok = np.ones(gx.shape, bool)
        for dx in (-6, 5):
            for dy in (-4, 3):
                cx, cy = ((gx+dx).astype(int) >> 4), ((gy+dy).astype(int) >> 4); inn = (cx >= 0) & (cx < 16) & (cy >= 0) & (cy < 14); c = np.where(inn, s.cm[np.clip(cy, 0, 13)*16+np.clip(cx, 0, 15)], 1); ok &= (c & 5) == 0
        for a, b, r in B: ok &= np.maximum(abs(a-gx), abs(b-gy+3)) > r+3
        V = -.004*np.hypot(gx-128, gy-150)-.03*np.maximum(0, 46-np.hypot(gx-g.get('ex', 0), gy-8-g.get('ey', 0))); best = None; L = []
        for k in range(H, 0, -1):
            c = np.full(gx.shape, 9.)
            for f in ((k-1)*Q+2, k*Q):
                if len(S): c = np.minimum(c, np.min(np.maximum(abs(S[:, 0, None, None]+S[:, 2, None, None]*f-gx)-3.5, abs(S[:, 1, None, None]+S[:, 3, None, None]*f-gy+8)-4.5), 0))
            c = np.where(ok, c, -5); V = V+np.where(c < 1, -40./(1+k*.12), np.minimum(c, 7)*.05)
            if k == 1: break
            P = np.pad(V, 2, constant_values=-99); m = P[2:-2, 2:-2].copy()
            for dx, dy in DIR: z = 2 if not (dx and dy) else 1; m = np.maximum(m, P[2+dy*z:P.shape[0]-2+dy*z, 2+dx*z:P.shape[1]-2+dx*z])
            V = m
        q = []
        for d in MOVE: z = 2 if not (d[0] and d[1]) else 1; q.append((V[n+d[1]*z, n+d[0]*z]+(.03 if d == s.dir else 0), d))
        s.dir = max(q)[1]; s.keys = D2[s.dir]; return s.keys
bad = 0; ims = []; W = lambda g, n: g.get(n) | g.get(n, 1) << 8
for who in WHO:
    g = start(min(who, 8)+1, 6, hard=HARD, seed=who+2); b = (Bot if GOOD else Care)(g, 3); line = []
    def put(v): g.set('bo_hp', v & 255); g.set('bo_hp', v >> 8, 1)
    def full():
        for i in (0, 1): g.set('pl', 9, i, 'hp')
    k = 0
    while not g.get('bo_on') or g.get('b_st') == 0: step(g); k += 1; assert k < 900, 'no giant'
    if who == 9:                                              # the Voice steps out of the Caller
        while g.get('who') != 9 or g.get('b_st') == 0: g.set('storms', 2); put(1) if g.get('who') == 8 else 0; full(); g.run(1, 'b' if k % 40 < 30 else ''); k += 1; assert k < 5000, 'no Voice'
    b.cm = np.array([g.get('cm', i) for i in range(224)])
    for n in (0, 1):
        g.set('storms', n); mx = W(g, 'bo_max'); k = 0
        while not g.rd(0xC460) and k < 1500: put(int(mx*(.6 if n == 0 else .3))) if not g.get('bev') and g.get('b_st') == 1 else 0; full(); step(g, b.think().replace('b', '')); k += 1
        if not g.rd(0xC460): line.append('NEVER CAME'); bad += 1; continue
        T = most = hits = bites = 0; hp = 18
        while g.rd(0xC460) and T < 700:
            step(g, b.think() if GOOD else b.think().replace('b', '')); T += 1; h = g.get('pl', 0, 'hp')+g.get('pl', 1, 'hp'); 
            if h < hp:                                          # bitten by one of its brood, or by a shot?
                i = b.me(); X, Y = g.get('pl', i, 'x')/256, g.get('pl', i, 'y')/256
                if any(max(abs(g.get('ex', q)-X), abs(g.get('ey', q)-Y)) < g.rd(0xC430+q)+9 for q in range(16) if g.rd(0xC430+q)): bites += 1
                else: hits += 1
            hp = h
            if h < 9: full(); hp = 18
            most = max(most, sum(1 for q in range(40) if g.get('sh', q, 'k') & 3))
            if T % 60 == 0: ims.append(g.shot())
        for q in range(3): step(g)
        st = g.get('b_st'); left = sum(1 for q in range(40) if g.get('sh', q, 'k') & 3)
        line.append(f'{T} steps, {most} shots, shot {hits}, bitten {bites}'); 
        if st != 8 and not GOOD: bad += 1; line.append(f'NOT DOWN state {st}')
        if left: line.append(f'{left} SHOTS LEFT'); bad += 1
        if not GOOD and hits > 1: bad += 1
        full()
        for q in range(200): step(g, b.think().replace('b', ''))
    s = g.seen(); print(f"giant {who} {'hard' if HARD else 'easy'}:", ' / '.join(line), '' if not s['tiles']+s['palettes']+s['sprites']+s['wild'] else s, g.busy())
if out: sheet(ims[:24], 6, out, 2)
print('storms:', 'ok' if not bad else f'{bad} bad', round(time.time()-t0, 1), 's')
