"""How smooth are the storms? A bot fights both storms of every giant, firing, with the Skyfire in the middle; hard. For each: pictures, the share that
showed a new step, and steps for each 100 pictures (the speed). usage: pace.py giants weapon weapon [easy] [nosky]
rooms: pace.py rooms areas weapon weapon [easy]: rooms 1 to 5 of these areas instead, 900 pictures of each"""
import sys, time
from start import *
t0 = time.time(); ROOMS = 'rooms' in sys.argv; ROOMS and sys.argv.remove('rooms'); WHO = [int(c) for c in sys.argv[1].split(',')]; WP = [int(c) for c in sys.argv[2:4]]; W = lambda g, n: g.get(n) | g.get(n, 1) << 8; low = []
for a in WHO if ROOMS else ():
    for d in range(1, 6):
        g = start(a, d, hard='easy' not in sys.argv, seed=a*5+d, w=WP); b = Bot(g, d, 'quick'); c = [0, 0, 0]; most = 0; ot, of = g.get('tick'), g.seen()['frames']; W10 = []
        for T in range(900):
            for i in (0, 1): g.set('pl', max(5, g.get('pl', i, 'hp')), i, 'hp')
            if g.get('wy') != 128 or g.get('gst') != 1: g.run(1, b.think()) if g.get('wy') == 128 else g.run(1, 'a' if T % 20 < 3 else ''); ot, of = g.get('tick'), g.seen()['frames']; continue
            g.run(1, b.think()); t, f = g.get('tick'), g.seen()['frames']; x = ((t-ot) & 255, f-of); ot, of = t, f; c[0] += 1; c[1] += x[1]; c[2] += x[0]; W10.append(x); most = max(most, len(b.aliens()))
        if c[0] < 60: continue
        w = min(sum(x[1] for x in W10[i:i+60]) for i in range(0, len(W10)-59, 10)); low.append(100*w//60)
        print(f'area {a} room {d} weapons {WP}: {c[0]:3} pictures {100*c[1]//c[0]:3}% drawn speed {100*c[2]//c[0]:3}%, worst second {100*w//60}% drawn, up to {most} aliens', flush=True)
for who in () if ROOMS else WHO:
    g = start(min(who, 8)+1, 6, hard='easy' not in sys.argv, seed=who+2); b = Bot(g, 3, 'quick'); k = 0
    def put(v): g.set('bo_hp', v & 255); g.set('bo_hp', v >> 8, 1)
    def full():
        for i in (0, 1): g.set('pl', 9, i, 'hp')
    for i in (0, 1): g.set('pl', WP[i], i, 'wpn')
    while not g.get('bo_on') or g.get('b_st') == 0: step(g); k += 1; assert k < 900, 'no giant'
    if who == 9:
        while g.get('who') != 9 or g.get('b_st') == 0: g.set('storms', 2); put(1) if g.get('who') == 8 else 0; full(); g.run(1, 'b' if k % 40 < 30 else ''); k += 1; assert k < 5000, 'no Voice'
    for n in (0, 1):
        g.set('storms', n); mx = W(g, 'bo_max'); k = 0
        while not g.rd(0xC460) and k < 1500: put(int(mx*(.6 if n == 0 else .3))) if not g.get('bev') and g.get('b_st') == 1 else 0; full(); step(g, b.think().replace('b', '')); k += 1
        A = [0, 0, 0]; B = [0, 0, 0]; ot, of = g.get('tick'), g.seen()['frames']; T = 0; most = 0
        while g.rd(0xC460) and T < 600:
            full(); put(int(mx*.29)) if W(g, 'bo_hp') < mx*.1 else 0
            if T == 150 and 'nosky' not in sys.argv: g.set('charge', 240)
            sky = g.get('sky_t') > 0; g.run(1, b.think()); T += 1; t, f = g.get('tick'), g.seen()['frames']; c = B if sky else A
            c[0] += 1; c[1] += f-of; c[2] += (t-ot) & 255; ot, of = t, f; most = max(most, sum(1 for q in range(40) if g.get('sh', q, 'k')))
        r = lambda c: f'{c[0]:3} pictures {100*c[1]//max(c[0], 1):3}% drawn speed {100*c[2]//max(c[0], 1):3}%'; low.append(100*A[1]//max(A[0], 1))
        print(f'giant {who} storm {n+1} weapons {WP}: {r(A)} | skyfire {r(B)} | up to {most} shots', flush=True)
print('least drawn', min(low), round(time.time()-t0, 1), 's')
