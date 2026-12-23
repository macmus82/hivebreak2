"""The other ways to play. usage: modes.py stand|rush|options|pause seed frames out.png [god] [dirty]
stand and rush: a bot plays, and at the end lies down; the record has to be in the cartridge afterwards."""
import sys, time
from bot import *
t0 = time.time(); what, seed, N, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; god = 'god' in sys.argv; g = GB(dirty=seed if 'dirty' in sys.argv else 0); g.watch(at='_frame'); ims = []
def w(n): return g.get(n) | g.get(n, 1) << 8
def snap(): ims.append(g.shot())
def to(n):                                                    # to the n-th entry of the title
    g.run(150); g.tap('s'); g.run(30)
    for _ in range(n): g.tap('r'); g.run(8)
IN = lambda: g.get('wy') == 128 and g.get('gst') < 4
if what in ('stand', 'rush'):
    to(1 if what == 'stand' else 2); snap(); g.tap('a'); g.run(20); g.tap('a'); g.run(90); b = Bot(g, seed); last = None; n = 0; still = 0; down = 0; prev = None
    while n < N:
        if g.get('wy') == 128:
            g.run(1, b.think()); n += 1; 
            if god:
                for i in (0, 1): g.set('pl', g.get('pl', i, 'hpmax'), i, 'hp')
            if n % 300 == 150: snap()
            if what == 'rush' and god and n % 700 == 699: g.set('bo_hp', 1); g.set('bo_hp', 0, 1)
        else:
            g.hold(''); g.run(30); n += 30; a = np.array(g.shot())
            if prev is not None and np.abs(a.astype(int)-prev.astype(int)).mean() < .5 and a.max() > 60:
                snap()
                if g.get('song_now') == 15: g.tap('s')
                elif g.get('song_now') != 1 and n < N-60: g.tap('a')
                else: break
            prev = a
    if g.get('wy') == 128:                                    # enough: both lie down
        for i in (0, 1): g.set('pl', 0, i, 'hp'); g.set('pl', 3, i, 'act'); g.set('pl', 95, i, 't')
        g.hold(''); g.run(400); snap()
        g.tap('a'); g.run(150)
    snap(); p = C.c_int(); m = L.m_dir(g.m, 2, C.byref(p)); rec = [bytes(m[0x200+256*i:0x20e+256*i]).hex() for i in (0, 1)]
    print(what, seed, 'frames', n, 'secs', w('secs'), 'kills', w('kills'), 'rec', rec, 'song', g.get('song_now'))
elif what == 'options':
    to(4); snap(); g.tap('a'); g.run(20); snap()
    for i in range(3): g.tap('a'); g.run(10); snap(); g.tap('r'); g.run(10)
    snap(); print('opt now', g.get('opt'), '(0)'); g.tap('b'); g.run(20); snap()
    p = C.c_int(); m = L.m_dir(g.m, 2, C.byref(p)); mem = bytes(m[:p.value]); h = GB(boot=0); q = L.m_dir(h.m, 2, C.byref(p)); C.memmove(q, mem, p.value); h.run(330); print('opt after switching off and on', h.get('opt'), '(0)')
else:
    to(0); g.tap('a'); g.run(20); g.tap('a'); g.run(60)
    while g.get('wy') != 128: g.tap('s'); g.run(30)
    g.run(100); s0 = w('secs'); g.tap('s'); g.run(40); snap(); s0 = w('secs'); g.run(200); print('time stands still:', w('secs') == s0); g.tap('s'); g.run(40); snap(); g.run(100); print('goes on:', w('secs') > s0)
    g.tap('s'); g.run(40); g.tap('e'); g.run(20); snap(); g.tap('e'); g.run(120); snap(); g.tap('s'); g.run(30); snap(); print('back at the title, continue offered:', g.get('sv', 2) == 1)
print({k: v for k, v in g.seen().items() if k in ('tiles', 'palettes', 'sprites', 'stack', 'wild', 'frames', 'late')}, round(time.time()-t0, 1), 's'); sheet(ims, 8, out, 1)
