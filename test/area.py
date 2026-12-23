"""A bot plays one whole area alone, six rooms and the giant, with the gear a player would have by then and no help.
usage: area.py area seed easy|hard [style] [boss] [once] [w=A,B m=N] [out=png] [max=frames]    prints one line of numbers"""
import sys, time
from bot import *
t0 = time.time(); area, seed, hard = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3] == 'hard'; opt = sys.argv[4:]; val = lambda n, d: next((o.split('=')[1] for o in opt if o.startswith(n+'=')), d)
sty = next((o for o in opt if o in ('good', 'hold', 'run', 'quick', 'runq', 'mash')), 'good'); N = int(val('max', 60000)); r = random.Random(seed*31+area)
NAMES = 'rifle breacher dragon arc longbolt ripsaw swarm frost singularity thresher stickies edge'.split(); ORDER = [1, 2, 5, 3, 10, 4, 9, 11, 6, 8]
g = GB(dirty=seed); g.run(150+seed)
have = [0, 7]+ORDER[:min(10, (area-1)*3//2)]; w = [r.choice(have), r.choice(have)]; w = [w[0], w[1] if w[1] != w[0] else 0]
if val('w', ''): w = [int(v) for v in val('w', '').split(',')]
marks = [0]*12; up = min(4, (area-1)*2//3)                       # what the cores of the areas before pay for
for i in range(up): marks[w[i % 2]] = min(2, marks[w[i % 2]]+1)
if val('m', ''): marks = [int(val('m', 0))]*12
own = sum(1 << k for k in set(have+w)); hx = [6+(area > 4), 4+(area > 4)]; od = list(range(6)); area > 1 and r.shuffle(od)
d = [0, 0, area, int(hard), 6 if 'boss' in opt else 0, 2, 1, *od, *w, *hx, *hx, 0, *marks, 0, 0, own & 255, own >> 8, 0, 0, 0, 0, 0, 0, 0, 0, 0]
for i, v in enumerate(d): g.set('sv', v, i)
g.tap('s'); g.run(30)
ims = [g.shot()]
W = lambda n: g.get(n) | g.get(n, 1) << 8
g.tap('a'); g.run(80); ims.append(g.shot()); n = 0
while g.get('wy') != 128 and n < 40: g.run(20); n += 1
if g.get('area') != area: sheet(ims, 4, 'build/area_bad.png', 1); sys.exit(f'did not start: area {g.get("area")}')
b = Bot(g, seed, sty); rooms = []; cur = None; T = 0; deaths = 0; hurt = 0; hp = None; f0 = 0; swaps = 0; pc = None; boss = 0; res = 'time ran out'; act = Counter = {}
while T < N:
    if g.get('wy') != 128:
        s = g.get('song_now')
        if g.get('area') != area: res = 'done'; break
        if s == 15:                                          # other weapons after a defeat
            g.run(90)
            for _ in range(r.randrange(1, 5)): g.tap('r'); g.run(20)
            g.tap('d'); g.run(12)
            for _ in range(r.randrange(1, 5)): g.tap('r'); g.run(20)
            g.tap('s'); g.run(90); T += 300; hp = None; continue
        g.tap('a' if s else 'r'); g.run(12); T += 18; hp = None; continue
    k = (g.get('depth'), g.get('task'))
    if k != cur:
        if cur: rooms.append((cur, T-f0, hurt))
        cur = k; f0 = T; hurt = 0
    b.play(1); T += 1; h = g.get('pl', 0, 'hp')+g.get('pl', 1, 'hp')
    if hp is not None and h < hp: hurt += hp-h
    hp = h; c = g.get('cur'); swaps += c != pc; pc = c
    if g.get('deaths') != deaths: deaths = g.get('deaths'); cur = None; hp = None
    if deaths and 'once' in opt: res = 'fell'; break
    if T % 3000 == 0 and val('out', ''): ims.append(g.shot())
if cur: rooms.append((cur, T-f0, hurt))
w = [g.get('pl', i, 'wpn') for i in (0, 1)]
print(f"area {area} {'hard' if hard else 'easy'} seed {seed} {sty:4s} {NAMES[w[0]]}+{NAMES[w[1]]}: {res}, {T/3600:.1f} min, deaths {deaths}, tags {swaps-1}, cores {W('cores')}, logs {bin(W('logs')).count('1')}, rooms", ' '.join(f"{'CHNLEB'[k[1]]}{t//60}s-{h}" for k, t, h in rooms), f'({time.time()-t0:.0f} s)')
if val('out', ''): ims.append(g.shot()); sheet(ims, 8, val('out', ''), 1)
