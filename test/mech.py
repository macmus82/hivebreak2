"""The things bullet storms are fought with, one by one. usage: mech.py near|cover|cut|dash|sky|nest|capt=AREA [out.png]
near: how close a shot has to pass to hit, to pay, to do nothing. cover: ducked behind every low wall of an area's rooms, shot at from 16 sides.
cut: the cutter against every kind of alien. dash: Cole's dash and Mara's through a wall of shots. sky: the Skyfire alone, with a dead partner, in an
empty room, with half a charge. nest: one blast shuts a nest. capt: the captain of an area comes, fights and falls."""
import re, sys, time
from start import *
t0 = time.time(); what = sys.argv[1]; out = next((a for a in sys.argv if a.endswith('.png')), None); bad = []; ims = []
KINDS = [k for k, _ in sorted(((m[0], int(m[1])) for m in re.findall(r'#define (K_\w+) (\d+)', open(os.path.join(ROOT, 'build', 'gen', 'assets.h')).read())), key=lambda q: q[1])]
def fail(*a): bad.append(a); print('FAIL', *a)
def quiet(area=1, depth=1, **k):
    """a room where nothing comes by itself"""
    g = start(area, depth, **k); g.set('dbg_pal', 255); g.set('dbg_n', 0); g.set('dbg_kind', 1); step(g, '', 30); assert not g.get('en_n'); return g
def put(g, x, y):
    for i in (0, 1): g.set('pl', x << 8, i, 'x'); g.set('pl', y << 8, i, 'y'); g.set('pl', 0, i, 'px'); g.set('pl', 0, i, 'py'); g.set('pl', 0, i, 'inv'); g.set('pl', 9, i, 'hp')
def bullet(g, x, y, vx, vy, k=1, n=0, t=90):
    for f, v in (('x', int(x*256)), ('y', int(y*256)), ('vx', vx), ('vy', vy), ('t', t), ('k', k)): g.set('sh', v, n, f)
def shots(g): return [g.get('sh', q, 'k') for q in range(40) if g.get('sh', q, 'k')]
def empty(g, x, y, r=20): return all(g.get('cm', ((y+b) & 0xF0) | (x+a) >> 4) == 0 for a in range(-r, r+1, 4) for b in range(-r, r+1, 4))
def place(g, r=20):
    q = [(x, y) for x in range(40, 217, 4) for y in range(48, 190, 4) if empty(g, x, y, r)]
    return min(q, key=lambda p: math.hypot(p[0]-128, p[1]-112)) if q else place(g, r-4)

if what == 'near':                                            # fly past at every distance, down, up and across
    g = quiet(); X, Y = place(g, 28)
    for name, fly in (('down', lambda d: (X+d, Y-8-24, 0, 32)), ('up', lambda d: (X+d, Y-8+24, 0, -32)), ('right', lambda d: (X-24, Y-8+d, 32, 0)), ('left', lambda d: (X+24, Y-8+d, -32, 0))):
        for kind in (1, 3):
            res = {}
            for d in range(-18, 19):
                put(g, X, Y); g.set('charge', 0); g.set('combo', 0); bullet(g, *fly(d), k=kind); hp = 18; step(g, '', 26); h = g.get('pl', 0, 'hp')+g.get('pl', 1, 'hp'); res[d] = 'H' if h < hp else 'n' if g.get('charge') == 4 else '.' if not g.get('charge') else '?'
                g.set('sh', 0, 0, 'k'); g.set('stop_t', 0); step(g, '', 6)
            s = ''.join(res[d] for d in sorted(res)); print(f'{name:5s} kind {kind}  -18 {s} 18'); m = re.fullmatch(r'(\.+)(n+)(H+)(n+)(\.+)', s)
            if not m or not 5 <= len(m[3]) <= 9 or min(len(m[2]), len(m[4])) < 6: fail(name, kind, s)
if what == 'cover':
    A = [int(a) for a in sys.argv[2].split(',')]; n = blocked = 0; rooms = 0
    for area in A:
        for depth in range(1, 6):
            g = quiet(area, depth, seed=depth); rooms += 1; low = [i for i in range(224) if g.get('cm', i) & 136]; r = random.Random(area*9+depth); r.shuffle(low); k = 0
            for c in low:
                x, y = (c & 15)*16+8, (c >> 4)*16+8
                for dx, dy in ((-13, 1), (13, 1), (0, 13), (0, -11)):
                    px, py = x+dx, y+dy; free = lambda q: q & 0xF7 in (0,) and q == 0
                    if not g.get('cm', c) & 136: break                 # shot to pieces by now
                    if k > 4 or not (24 < px < 232 and 40 < py < 200) or not all(free(g.get('cm', ((py+b) & 0xF0) | (px+a) >> 4)) for a in (-5, 4) for b in (-3, 2)): continue
                    k += 1; put(g, px, py); [g.set('pl', 0, i, 'still') for i in (0, 1)]; step(g, '', 7); c_ = g.get('cur'); cov = g.get('pl', c_, 'cov')
                    if not cov: fail('no cover at', area, depth, px, py); continue
                    if len(ims) < 12: ims.append(g.shot())
                    for a in range(0, 64, 4):                 # flies the way of angle a; 0 is north? found out below from its speed
                        vx, vy = round(math.sin(a*math.pi/32)*30), round(-math.cos(a*math.pi/32)*30)
                        want = bool((2*abs(vx) >= abs(vy) and cov & (2 if vx < 0 else 8)) or (2*abs(vy) >= abs(vx) and cov & (4 if vy < 0 else 1)))
                        for trig in (0, 1):
                            g.set('pl', 9, c_, 'hp'); g.set('pl', 0, c_, 'inv'); g.set('charge', 0); g.set('stop_t', 0); g.set('pl', 0, c_, 'px'); g.set('pl', 0, c_, 'py'); g.set('pl', px << 8, c_, 'x'); g.set('pl', py << 8, c_, 'y')
                            if trig: step(g, 'b', 2)
                            bullet(g, px-vx/16*3, py-8-vy/16*3, vx, vy); step(g, 'b' if trig else '', 5); hurt = g.get('pl', c_, 'hp') < 9; n += 1; blocked += not hurt; g.set('sh', 0, 0, 'k')
                            wall = g.get('cm', ((py-8-vy//16*3+6) & 0xF0) | int(px-vx/16*3) >> 4 & 15) & 2
                            if hurt and want and not trig: fail('hit through cover', area, depth, px, py, 'cov', cov, 'v', vx, vy)
                            if not hurt and (trig or not want) and not wall: fail('stopped by nothing', area, depth, px, py, 'cov', cov, 'v', vx, vy, 'firing' if trig else 'ducked')
                            if hurt: step(g, '', 8)
                            if trig: step(g, '', 8); 
    print(rooms, 'rooms,', n, 'shots at someone behind something low,', blocked, 'stopped')
if what == 'cut':
    part = sys.argv[2] if len(sys.argv) > 2 and '.' not in sys.argv[2] else '0/1'; p, q_ = map(int, part.split('/'))
    for kn in range(1, len(KINDS)+1):
        nm = KINDS[kn-1]
        if kn % q_ != p or nm in ('K_NEST',): continue
        for who in (0, 1):
            g = quiet(1+kn % 9, 1, seed=kn+who*40); X, Y = place(g, 24); g.set('dbg_n', 1); g.set('dbg_kind', kn); k = 0
            if who: step(g, 'e', 2); step(g, '', 30)
            while not g.get('er', 0) and not any(g.get('er', i) for i in range(16)) and k < 400: put(g, X, Y); step(g); k += 1
            v = next((i for i in range(16) if g.get('er', i)), None)
            if v is None: print(nm, 'does not come by itself'); break
            g.set('dbg_n', 0); step(g, '', 40); c = g.get('cur'); hp0 = None; k = 0; done = 0
            while k < 3000 and not done:
                if not g.get('er', v): put(g, X, Y); g.set('dbg_n', int(not g.get('en', v, 'kind'))); step(g); k += 1; v = next((i for i in range(16) if g.get('er', i)), v); continue
                g.set('dbg_n', 0)
                fl = g.get('en', v, 'flags')
                if fl & 72: put(g, X, Y); g.set('pl', 60, c, 'inv'); step(g); k += 1; continue
                ex, ey, er = g.get('ex', v), g.get('ey', v), g.get('er', v); ux, uy = ((1, 0), (-1, 0), (0, 1), (0, -1))[k % 4]; put(g, min(max(ex+ux*(er+7), 24), 232), min(max(ey+9+uy*(er+7), 36), 204)); hp0 = g.get('en', v, 'hp'); g.set('charge', 0); g.set('pl', 90, c, 'heat'); step(g, 'b'); k += 1
                if g.get('pl', c, 'act') == 1 and g.get('pl', c, 'ddir') == 64: done = 1
                else: step(g, '')
            if not done: fail(nm, 'could not be cut'); continue
            t = 0; 
            while g.get('pl', c, 'act') == 1 and t < 60: step(g, ''); t += 1; t == 10 and ims.append(g.shot())
            dead = not g.get('er', v); left = g.get('en', v, 'hp') if not dead else 0; hurt = 9-g.get('pl', c, 'hp')
            print(f'{nm:12s} {"Mara" if who else "Cole"} health {hp0:4d} -> {left:4d} in {t:2d} steps, charge {g.get("charge"):3d} heat {g.get("pl", c, "heat")} hurt {hurt}')
            if hurt or t > 30: fail(nm, 'hurt', hurt, 'steps', t)
            if dead and (g.get('charge') < 24 or g.get('pl', c, 'heat') > 0): fail(nm, 'no reward')
            if not dead and hp0-left < 60: fail(nm, 'only', hp0-left)
if what == 'dash':
    for who in (0, 1):
        for way, dx, dy in (('r', 1, 0), ('l', -1, 0), ('d', 0, 1), ('u', 0, -1)):
            g = quiet(1, 1, seed=3+who); X, Y = place(g, 30)
            if who: step(g, 'e', 2); step(g, '', 40)
            c = g.get('cur'); assert c == who; put(g, X, Y); g.set('charge', 0); g.set('pl', 0, c, 'dcd')
            for q in range(8): bullet(g, X+dx*(20+q % 2*5)+dy*(q//2*7-10), Y-8+dy*(20+q % 2*5)+dx*(q//2*7-10), -dx*12, -dy*12, k=1+2*(q % 2), n=q)
            step(g, way+'a', 2); m = back = 0
            for q in range(14): step(g, way); back = max(back, sum(1 for i in range(16) if g.get('bu', i, 'k') == 1)); q == 6 and ims.append(g.shot())
            hurt = 9-g.get('pl', c, 'hp'); print('Mara' if who else 'Cole', way, 'hurt', hurt, 'shots left', len(shots(g)), 'sent back', back, 'charge', g.get('charge'))
            if hurt or (who == 0 and back < 3) or (who == 1 and g.get('charge') < 24): fail('dash', who, way)
if what == 'sky':
    def fight(seed, n=5, **k):
        g = quiet(3, 1, seed=seed, **k); g.set('dbg_kind', 1); g.set('dbg_n', n); q = 0
        while g.get('en_n') < n and q < 500: [g.set('pl', 9, i, 'hp') for i in (0, 1) if g.get('pl', i, 'hp')]; step(g); q += 1
        g.set('dbg_n', 0); return g
    g = fight(4); X, Y = place(g); put(g, X, Y); [bullet(g, 30+q*10, 60+q*3, 0, 4, k=1+2*(q & 1), n=q) for q in range(12)]; g.set('charge', 240); c = g.get('cur'); step(g, 'e', 1); step(g, '', 2); ims.append(g.shot())
    k = shots(g); print('struck: sky_t', g.get('sky_t'), 'charge', g.get('charge'), 'marine', c, '->', g.get('cur'), 'shots', k)
    if not g.get('sky_t') or g.get('cur') == c or [q for q in k if q & 7 in (1, 2, 3)]: fail('the strike')
    for q in range(150):
        step(g); q % 15 == 9 and ims.append(g.shot())
    print('after it: alive', g.get('en_n'), 'gold left', len(shots(g)), 'charge back', g.get('charge')); 
    if g.get('en_n') > 1 or g.get('sky_t') or shots(g) or not g.get('charge'): fail('the beam')
    g = fight(5); c = g.get('cur'); [g.set('pl', v, c ^ 1, f) for f, v in (('hp', 0),)]; g.set('charge', 240); step(g, 'e', 1); step(g, '', 3); print('partner dead: sky_t', g.get('sky_t'), 'still', g.get('cur') == c, 'act', g.get('pl', c, 'act'))
    if not g.get('sky_t') or g.get('cur') != c: fail('partner dead')
    step(g, '', 160); print('   alive after it', g.get('en_n'))
    g = quiet(3, 1, seed=6); c = g.get('cur'); g.set('charge', 240); step(g, 'e', 3); step(g, '', 30); print('empty room: sky_t', g.get('sky_t'), 'charge', g.get('charge'), 'swapped', g.get('cur') != c)
    if g.get('sky_t') or g.get('charge') != 240 or g.get('cur') == c: fail('wasted on an empty room')
    g = fight(7); c = g.get('cur'); g.set('charge', 239); step(g, 'e', 3); step(g, '', 3); print('239 of 240: sky_t', g.get('sky_t'), 'swapped', g.get('cur') != c)
    if g.get('sky_t') or g.get('cur') == c: fail('too early')
    g = fight(8, w=(11, 11)); g.set('charge', 240); step(g, 'e', 1); step(g, '', 60); hp = [g.get('pl', i, 'hp') for i in (0, 1)]; print('health after a minute under it', hp)
if what == 'nest':
    g = start(1, 2, seed=2); q = 0
    while not g.get('en_n') and q < 300: step(g); q += 1
    g.set('dbg_n', 0); g.set('dbg_kind', 1); step(g, '', 90); v = next(i for i in range(16) if g.get('er', i) and g.get('en', i, 'kind') == 21); hp = g.get('en', v, 'hp'); ex, ey = g.get('ex', v), g.get('ey', v); put(g, 60 if ex > 128 else 200, 180); step(g, '', 60); ims.append(g.shot())
    for f, u in (('x', (ex-20) << 8), ('y', ey << 8), ('vx', 40), ('vy', 0), ('t', 60), ('dmg', 20), ('own', 0), ('hits', 1), ('a', 16), ('k', 6)): g.set('bu', u, 0, f)
    step(g, '', 14); ims.append(g.shot()); print('nest with', hp, 'health; after one rocket', g.get('en', v, 'hp') if g.get('er', v) else 'gone')
    if g.get('er', v): fail('the nest lives')
if what.startswith('capt'):
    a = int(what.split('=')[1]); src = open(os.path.join(ROOT, 'src', 'play.c')).read(); P = re.search(r'plan_\[9\]\[\w*\]\s*=\s*\{(.*?)\};', src, re.S); rows = re.findall(r'\{([^{}]*)\}', P.group(1)) if P else []; depth = [x.strip() for x in rows[a-1].split(',')].index('O_ELITE') if rows else 5
    g = start(a, depth, seed=a+3); b = Bot(g, 3); n = 0; seen = most = 0; c0 = None
    while g.get('capt') != 255: g.run(1)
    for f in range(12000):
        for i in (0, 1): g.set('pl', 9, i, 'hp')
        g.set('charge', 0); b.play(1); q = g.get('capt')
        if q != 255:
            if not n: c0 = g.get('cores') | g.get('cores', 1) << 8; kind = g.get('en', q, 'kind'); hp = g.get('en', q, 'hp')
            n += 1; seen += bool(g.rd(0xC460)); most = max(most, sum(1 for z in range(40) if g.get('sh', z, 'k') & 3)); n % 60 == 0 and len(ims) < 12 and ims.append(g.shot())
        elif n: g.run(2, ''); break                          # to the end of that step
        elif f > 900 and f % 150 == 0:                        # the waves before it fall quickly
            for i in range(16): g.get('er', i) and g.set('en', 1, i, 'hp')
    m = sum(1 for i in range(6) if g.get('it', i, 'k') == 1); gold = sum(1 for z in range(40) if g.get('sh', z, 'k') & 4); other = sum(1 for z in range(40) if g.get('sh', z, 'k') & 3)
    if not n or g.get('capt') != 255: fail('no captain, or it never fell', n)
    else: print(f'area {a} room {depth}: {KINDS[kind-1]} with {hp} health, {n} frames, storm on for {seen}, up to {most} shots; left {m} medkits, {(g.get("cores") | g.get("cores", 1) << 8)-c0} cores, {gold} gold, {other} other shots', g.seen()['tiles'], g.busy()); m < 1 and fail('no medkit'); seen < 30 and fail('no storm')
print(what+':', 'ok' if not bad else f'{len(bad)} bad', round(time.time()-t0, 1), 's')
if out and ims: sheet(ims[:24], 6 if len(ims) > 8 else 4, out, 2)
