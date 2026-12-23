"""Does anything stay on the floor that doesn't belong there? Every picture, each of the 896 places of the map in video memory is compared with the room's own map
in work memory (stains and wreckage are in both); only the giant's own rectangle may differ. A place that is wrong for more than
8 pictures counts: a leftover of a giant, a lost stain. The giants are fought down from full health, so that every move of theirs is seen.
usage: ghosts.py giants seed [easy] [out.png]     ghosts.py rooms areas seed     (giants 0-9, areas 1-9)"""
import re, sys, time
from start import *
t0 = time.time(); ROOMS = 'rooms' in sys.argv; ROOMS and sys.argv.remove('rooms'); WHO = [int(c) for c in sys.argv[1].split(',')]; seed = int(sys.argv[2]); out = next((a for a in sys.argv if a.endswith('.png')), None); bad = 0; ims = []
A = open(os.path.join(ROOT, 'build/gen/assets.h')).read(); NM = 'HARROWER UNDERTOW CHASER MATRON BLOOM SMELTER WALKER CLIMBER CALLER VOICE'.split(); DIM = [[int(re.search(rf'#define {n}_{q} (\d+)', A).group(1)) for q in 'WH'] for n in NM]
def views(g):
    n = C.c_int(); p = L.m_dir(g.m, 3, C.byref(n)); g.vr = np.ctypeslib.as_array(p, (n.value,)); p = L.m_dir(g.m, 1, C.byref(n)); g.wr = np.ctypeslib.as_array(p, (n.value,)); g.old = np.zeros((28, 32), int)
def look(g, who):
    """how long each place of the map has been wrong"""
    v = g.vr[0x1800:0x1B80].reshape(28, 32).astype(int) | g.vr[0x3800:0x3B80].reshape(28, 32).astype(int) << 8; r = g.wr[0x2000:0x2380].reshape(28, 32).astype(int) | g.wr[0x2380:0x2700].reshape(28, 32).astype(int) << 8; w = v != r
    if who is not None:
        x, y = g.get('bo_sx'), g.get('bo_sy'); W_, H_ = DIM[who]; w[y:y+H_, x:x+W_] = False
        if not g.get('fs') and g.get('bo_sf') != 255:           # nothing under way: the picture put together last is in work memory, and what is in the rectangle has to be it
            r = g.get('film_r'); b = g.wr[0x2700:0x2700+544].reshape(17, 32).astype(int) | g.wr[0x2A00:0x2A00+544].reshape(17, 32).astype(int) << 8; m = np.full((28, 32), -1); m[r:r+17] = b; w[y:y+H_, x:x+W_] = (v != m)[y:y+H_, x:x+W_]
    g.old = np.where(w, g.old+1, 0); return g.old
def report(g, what, n, st):
    global bad
    ys, xs = np.nonzero(g.old == 9); bad += 1; print(f'FAIL {what}: {len(ys)} places wrong from picture {n}, rows {ys.min()}-{ys.max()}, columns {xs.min()}-{xs.max()}', st, flush=True); len(ims) < 24 and ims.append(g.shot())
P = 0
for a in WHO if ROOMS else ():
    for d in range(0, 6):
        g = start(a, d, hard=True, seed=a*5+d+seed, w=(1, 10)); b = Bot(g, d, 'good'); views(g); n = 0; on = False
        for T in range(1300):
            for i in (0, 1): g.set('pl', max(5, g.get('pl', i, 'hp')), i, 'hp')
            if g.get('wy') != 128: g.old[:] = 0; on = False; g.run(1, 'a' if T % 20 < 3 else ''); continue
            g.run(1, b.think()); n += 1; P += 1
            if not on: on = not look(g, None).any(); g.old[:] = 0; assert on or n < 200, 'the room was never drawn'; continue
            if (look(g, None) == 9).any(): report(g, f'area {a} room {d}', n, '')
for who in () if ROOMS else WHO:
    g = start(min(who, 8)+1, 6, hard='easy' not in sys.argv, seed=who+seed); b = Bot(g, seed, 'quick'); k = 0; views(g)
    hp = lambda: g.get('bo_hp') | g.get('bo_hp', 1) << 8
    def put(v): g.set('bo_hp', v & 255); g.set('bo_hp', v >> 8, 1)
    def full():
        for i in (0, 1): g.set('pl', 9, i, 'hp')
    while not g.get('bo_on') or g.get('b_st') == 0: step(g); k += 1; assert k < 900, 'no giant'
    if who == 9:
        while g.get('who') != 9 or g.get('b_st') == 0: g.set('storms', 2); put(1) if g.get('who') == 8 else 0; full(); g.run(1, 'b' if k % 40 < 30 else ''); k += 1; assert k < 5000, 'no Voice'
    mx = g.get('bo_max') | g.get('bo_max', 1) << 8; seen = set(); far = 0; oy = g.get('bo_sy'); n = 0
    while g.get('bo_on') and g.get('who') == who and n < 6500:
        full(); lim = mx*(6000-n)//6000                      # its health falls evenly, whatever the bot does, over a hundred seconds
        if g.get('b_st') and (hp() > lim or hp() < lim*3//4) and lim > 40 and not g.get('bev'): put(max(lim, 1))
        g.run(1, b.think()); n += 1; P += 1; seen.add(g.get('bo_sf')); y = g.get('bo_sy'); far = max(far, abs(y-oy)); oy = y
        if (look(g, who) == 9).any(): report(g, NM[who], n, dict(st=g.get('b_st'), pose=g.get('bo_sf'), y=y, fs=g.get('fs')))
    if g.get('who') == who and not g.get('bo_on'):           # it is dead: its wreck stays where it fell, and nothing anywhere else
        g.old[:] = 0; x, y = g.get('bo_sx'), g.get('bo_sy'); W_, H_ = DIM[who]
        for i in range(400):
            if g.get('wy') != 128: break                     # the marines are leaving
            full(); g.run(1, ''); n += 1; P += 1; o = look(g, None); o[y:y+H_, x:x+W_] = 0
            if (o == 9).any(): report(g, NM[who]+' after its end', n, '')
    print(f'{NM[who]}: {n} pictures, {len(seen)} poses seen, farthest jump {far} rows', flush=True)
print(f'{P} pictures looked at: {bad} bad' if bad else f'{P} pictures looked at: ok', round(time.time()-t0, 1), 's')
if out and ims: sheet(ims, 6, out, 2)
sys.exit(bool(bad))
