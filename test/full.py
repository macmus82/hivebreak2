"""The whole campaign by an honest bot: NEW GAME to the ending, no help, no changed memory. It buys and changes weapons in the armoury, takes
the way to the evidence or keeps away from it, and tries again when both are down. usage: full.py seed easy|hard logs|nologs out.png [max minutes of play]"""
import sys, time
from bot import *
t0 = time.time(); seed, hard, logs, out = int(sys.argv[1]), sys.argv[2] == 'hard', sys.argv[3] == 'logs', sys.argv[4]; MAX = float(sys.argv[5])*3600 if len(sys.argv) > 5 else 1e9; r = random.Random(seed)
I_LOG = 4; W = lambda n: g.get(n) | g.get(n, 1) << 8
class B(Bot):
    def aims(s, x, y):
        g = s.g; w = [i for i in range(4) if g.get('sign', i)]
        if not s.aliens() and w and not any(g.get('it', k, 'k') > 2 for k in range(6)) and not g.get('sp_r'):
            e = [i for i in w if g.get('sign', i) == I_LOG]; o = [i for i in w if g.get('sign', i) != I_LOG]
            i = (e if logs and e else o or w)[(s.seed+g.get('depth')) % len(e if logs and e else o or w)]; return [(128, 2), (253, 112), (128, 222), (2, 112)][i]
        return super().aims(x, y)
g = GB(dirty=seed); g.watch(at='_frame'); g.run(150+seed*7); g.tap('s'); g.run(30)
g.tap('a'); g.run(16)
if hard: g.tap('r'); g.run(10)
ims = [g.shot()]; D = (0, 0, 0); g.tap('a'); g.run(40); ims.append(g.shot()); b = B(g, seed); T = 0; area = 0; f0 = 0; seen = []; last = 0; deaths = 0; song = 0; stuck = 0; end = 0; row = []
def state():
    print({n: g.get(n) for n in ('gst', 'task', 'cur', 'kills', 'en_n', 'camx', 'camy', 'room_n', 'spawn_n', 'prog', 'hold', 'on') if '_'+n in g.sym}); F = lambda n, t, k: [print(n, i, {q: g.get(n, i, q) for q in fields(t)[0]}) for i in range(k) if n != 'en' or g.get(n, i, 'kind')]
    F('pl', 'marine', 2); F('en', 'alien', 16)
while T < MAX:
    s = g.get('song_now')
    if g.get('wy') == 128:
        b.play(1); T += 1; song = 0
        if g.get('area') != area:
            if area: row.append(f'{area}: {(T-f0)/3600:.1f} min, {g.get("deaths")-deaths} defeats')
            area = g.get('area'); f0 = T; deaths = g.get('deaths'); print(row[-1:] or 'started', 'weapons', bin(W('owned')).count('1'), 'cores', W('cores'), 'logs', bin(W('logs')).count('1'), round(time.time()-t0), 's', flush=True); ims.append(g.shot())
        if T % 1200 == 0: k = (g.get('depth'), g.get('deaths'), g.get('kills'), g.get('kills', 1)); stuck = stuck+1 if k == last else 0; last = k
        if stuck == 8: ims.append(g.shot()); print('STUCK in area', area, 'room', g.get('depth')); state(); break
        continue
    if s == 15 and song != 15:                                   # the armoury: spend the cores, take other guns now and then
        g.run(50)
        if g.get('area') != area and W('logs') >> (g.get('area')-2) & 1: g.tap('s'); g.run(80)      # the evidence comes first
        for i in (0, 1):
            for _ in range(r.randrange(4)): g.tap('r'); g.run(14)
            g.tap('a'); g.run(10); g.tap('a'); g.run(10); g.tap('d'); g.run(10)
        ims.append(g.shot()); g.tap('s'); g.run(40); song = 15; continue
    if g.get('area') == 10 and not end: end = T; row.append(f'9: {(T-f0)/3600:.1f} min, {g.get("deaths")-deaths} defeats'); D = g.get('deaths'), bin(W('logs')).count('1'), g.get('secs') | g.get('secs', 1) << 8
    if end and s == 1: break
    if end and T > end+60 and len(ims) < 60: ims.append(g.shot())
    g.tap('s' if s == 15 else 'a'); g.run(40 if end else 12); T += 46 if end else 18
print(f"{sys.argv[2]} {sys.argv[3]} seed {seed}: {'reached the ending' if end and g.get('song_now') == 1 else 'did not finish'}, {T/3600:.0f} min, defeats {D[0]}, logs {D[1]}, clock {D[2]//60} min | "+'; '.join(row), {k: v for k, v in g.seen().items() if k in ('tiles', 'palettes', 'sprites', 'wild', 'frames', 'late', 'stack')}, round(time.time()-t0), 's'); ims.append(g.shot()); sheet(ims, 8, out, 1)
