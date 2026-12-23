"""Two consoles, one cable: connect through the menus, a bot on each side, and compare the whole simulation at every step.
usage: link.py seed ppm frames out.png [camp|stand|rush] [god] [swap] [hard] [area=N] [cut=N] [down] [skip]
ppm: how far the second console's crystal is off; cut: pull the cable after so many frames; down: one lies down and is lifted; skip: rooms open by themselves"""
import sys, time
from bot import *
t0 = time.time(); seed, ppm, N, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; opt = sys.argv[5:]; val = lambda n, d=0: next((int(o.split('=')[1]) for o in opt if o.startswith(n+'=')), d)
mode = next((m for m in ('stand', 'rush') if m in opt), 'camp'); L.m_idle.argtypes = (vp, C.c_int, C.c_int); L.m_snap.restype = u8p; L.m_snap.argtypes = (vp,); L.m_waits.argtypes = (vp,); L.m_ser.argtypes = (vp,); L.m_ser.restype = C.c_uint
a = GB(dirty=seed); b = GB(dirty=seed+9); L.m_run(b.m, 7+seed % 5); L.m_link(a.m, b.m); T = (a, b); I = []; bad = []
def both(n, ka=None, kb=None):
    if ka is not None: a.hold(ka)
    if kb is not None: b.hold(kb)
    L.m_run2(a.m, b.m, n, ppm)
def tap(ka, kb, after=12): both(4, ka, kb); both(after, '', '')
def pair():
    im = Image.new('RGB', (324, 144), (90, 90, 90)); im.paste(a.shot(), (0, 0)); im.paste(b.shot(), (164, 0)); I.append(im)
def w(g, n): return g.get(n) | g.get(n, 1) << 8
def fail(t): bad.append(t); print('FAIL', t)
both(200, '', ''); tap('s', 's', 30)
for _ in range(3): tap('r', 'r')
tap('a', 'a', 60); pair(); n = 0
while not (a.get('lk_on') and b.get('lk_on')) and n < 1200: both(5); n += 5
print('linked after', n, 'frames; me', a.get('me'), b.get('me'), 'co', a.get('co'), b.get('co')); pair()
if not a.get('co') or not b.get('co'): fail('no link'); sheet(I, 2, out, 2); sys.exit(1)
P1, P2 = (a, b) if a.get('me') == 0 else (b, a)
both(100)
for _ in range({'camp': 0, 'stand': 1, 'rush': 2}[mode]): tap('r', '')
pair(); tap('a', ''); 
if 'hard' in opt: tap('', 'r')
pair(); tap('', 'a'); pair()
if 'swap' in opt: tap('r', '')
pair(); tap('a', '', 80)
L.m_noise(val('noise'))
# what the simulation owns: struct arrays without the fields that only the picture uses
F = {n: fields(t) for n, t in (('pl', 'marine'), ('en', 'alien'), ('bu', 'bullet'), ('it', 'item'), ('hp_', 'helper'))}; NUM = dict(pl=2, en=16, bu=16, it=6, hp_=2)
VIS = dict(en=('shown', 'an', 'at', 'tile', 'cell', 'pal', 'flash'), bu=('tile', 'at'), pl=(), it=('a',), hp_=())
SINGLE = [('rs', 2), ('cores', 2), ('owned', 2), ('logs', 2), ('kills', 2), ('en_n', 1), ('bo_hp', 2), ('b_st', 1), ('b_i', 1), ('b_t', 1), ('bo_x', 1), ('bo_y', 1), ('bo_f', 1), ('bo_sf', 1), ('gst', 1), ('spawn_n', 1), ('combo', 1), ('area', 1), ('depth', 1), ('prog', 1), ('slow_t', 1), ('stop_t', 1), ('ex', 16), ('ey', 16), ('er', 16), ('sh', 24*8), ('cm', 224)]
MASK = {n: np.concatenate([np.array([not any(o <= k % F[n][1] < o+z for q in VIS[n] for o, z, _ in (F[n][0][q],)) for k in range(F[n][1]*NUM[n])])]) for n in F}
for g in T: L.m_idle(g.m, g.sym['_frame'] & 0xFFFF, (g.sym['_frame'] & 0xFFFF)+0x74); g.sn = L.m_snap(g.m)
def state(g):
    M = np.ctypeslib.as_array(g.sn, (0x2000,)); o = {}
    for n in F: q = g.ad(n)-0xC000; o[n] = M[q:q+len(MASK[n])][MASK[n]].tobytes()
    for n, k in SINGLE: q = g.ad(n)-0xC000; o[n] = M[q:q+k].tobytes()
    return o
def unify(g):                                                # frames of the game counted since the link, from the byte that wraps
    t = g.sn[g.ad('tick')-0xC000]; g.tk = getattr(g, 'tk', t); g.tk += (t-g.tk) & 255; return g.tk
if 'watch' in opt: a.watch(at='_frame')
A, B = Bot(a, seed), Bot(b, seed+50); A.me = lambda: a.get('cur'); B.me = lambda: b.get('cur'); hist = {}; cmp_ = diff = 0; f = 0; f0 = a.get('tick'); snap = 0; gf = vf = ff = fv = 0; cut = val('cut'); lifted = down = None; rooms = set(); lost = 0; seen_tk = [None, None]; IN = lambda g: g.get('wy') == 128; menus = 0; ended = 0; skipT = 0; mute = -1
P = np.zeros(0x400000, np.uint32); pst = 0; L.m_prof2.argtypes = (vp, vp, C.c_void_p, C.c_int, C.c_int, C.c_int); pover = val('over')/100
if 'diary' in opt:
    DN = [n for n in ('frame', 'half', 'link_pads', 'pop', 'step', 'draw', 'spent', 'hud_step') if '_'+n in a.sym]; DB = np.zeros((400000, 4), np.int32); L.m_diary.argtypes = (vp, vp, C.c_void_p, C.c_int, C.c_void_p, C.c_int); L.m_diary(a.m, b.m, np.array([a.sym['_'+n] for n in DN], np.int32).ctypes.data, len(DN), DB.ctypes.data, 400000)
while f < N:
    if IN(a) and IN(b):
        rooms.add((a.get('area'), a.get('depth')))
        if 'down' in opt and f > 700 and down is None and a.get('gst') == 1 and hist and max(hist)-min(hist) < 9: down = f
        ka, kb = A.think(), B.think()
        if down is not None and lifted is None and P2.get('pl', P1.get('cur'), 'act') == 3:       # the other one walks to the fallen partner and stays there
            c = P1.get('cur'); x, y = P2.get('pl', c, 'x') >> 8, P2.get('pl', c, 'y') >> 8; mx, my = P2.get('pl', c ^ 1, 'x') >> 8, P2.get('pl', c ^ 1, 'y') >> 8; k = B if P2 is b else A; d = k.path(mx, my, x, y); d = d or (0, 0)
            q = ('r' if x-mx > 5 else 'l' if x-mx < -5 else '')+('d' if y-my > 5 else 'u' if y-my < -5 else '') if math.hypot(x-mx, y-my) < 22 else ('r' if d[0] > .4 else 'l' if d[0] < -.4 else '')+('d' if d[1] > .4 else 'u' if d[1] < -.4 else '')
            if P2 is b: kb = q
            else: ka = q
        a.hold(ka); b.hold(kb); t1 = a.get('tick')
        if 'prof' in opt and a.get('gst') != 1: both(2); f += 2; continue
        if 'prof' in opt: pst += L.m_prof2(a.m, b.m, P.ctypes.data, 2, int(pover*140448), a.sym['_frame']); f += 2; continue
        for _ in range(2):
            both(1); f += 1
            for i, g in enumerate(T): unify(g) > mute and hist.setdefault(g.tk, {}).__setitem__(i, state(g))
        q = (a.get('tick')-t1) & 255; gf += q; vf += 2
        if a.get('gst') == 1: ff += q; fv += 2
        same = L.m_waits(a.m) and L.m_waits(b.m) and a.sn[a.ad('tick')-0xC000] == b.sn[b.ad('tick')-0xC000] and a.get('tick') == b.get('tick')
        hands = 0
        if same and ('god' in opt or down is not None):      # change both at the same step
            for i in (0, 1):
                if 'god' in opt and all(g.get('pl', i, 'act') < 3 for g in T):
                    if any(g.get('pl', i, 'hp') != g.get('pl', i, 'hpmax') for g in T):
                        hands = 1
                        for g in T: g.set('pl', g.get('pl', i, 'hpmax'), i, 'hp')
            if down is not None and f == down+f % 2 and all(g.get('pl', P1.get('cur'), 'act') == 0 for g in T):
                for g in T: g.set('pl', 0, P1.get('cur'), 'hp'); g.set('pl', 3, P1.get('cur'), 'act'); g.set('pl', 0, P1.get('cur'), 't'); g.set('pl', 0, P1.get('cur'), 'step')
                down = f; hands = 1; pair()
        if down is not None and f > down+40 and lifted is None and a.get('pl', P1.get('cur'), 'act') < 3: lifted = f; pair()
        if 'skip' in opt and same and f-skipT > 240 and not cut:
            skipT = f; hands = 1
            for g in T:
                if g.get('bo_on'): g.set('bo_hp', 1); g.set('bo_hp', 0, 1)
                elif g.get('gst') < 3: g.set('gst', 3)
                if not g.get('bo_on') and g.get('task') != 5: g.set('pl', 5 << 8, 0, 'y'); g.set('pl', 128 << 8, 0, 'x')
        if hands: hist.pop(a.tk, None); hist.pop(a.tk+1, None); mute = a.tk+1     # what the test itself changed between two looks
    else:
        menus += 1; k = menus % 4; both(3, 's' if k == 0 else '', 's' if k == 2 else ''); both(9, '', ''); f += 12
        for i, g in enumerate(T): unify(g)
        if menus % 6 == 0: pair()
    for k in [k for k in hist if k < max(hist)-6]:
        h = hist.pop(k)
        if len(h) == 2:
            cmp_ += 1
            if h[0] != h[1]:
                diff += 1
                if diff < 4:
                    print('DIFF at step', k, 'frame', f, [n for n in h[0] if h[0][n] != h[1][n]], 'area', a.get('area'), b.get('area'))
                    for n in h[0]:
                        if h[0][n] != h[1][n] and diff == 1: d = [(i, x, y) for i, (x, y) in enumerate(zip(h[0][n], h[1][n])) if x != y][:6]; print('   ', n, d, 'size', len(h[0][n]))
    if cut and f >= cut and not lost: L.m_cut(a.m, b.m); lost = f; print('cable pulled at', f, 'room', a.get('area'), a.get('depth'), 'in room', IN(a), IN(b))
    if lost and f > lost+100: break
    if not cut and not (a.get('lk_on') and b.get('lk_on')): ended = 1; print('link ended at', f, 'why', a.get('lk_why'), b.get('lk_why')); break
    if f-snap > max(N//14, 300): snap = f; pair()
print(f'{mode} seed {seed} ppm {ppm}: {len(rooms)} rooms, last {max(rooms) if rooms else 0}, kills {w(a, "kills")}, compared {cmp_} steps, {diff} differ, damaged bytes {a.get("lk_bad")} {b.get("lk_bad")}, speed {100*gf//max(vf, 1)}%, in fights {100*ff//max(fv, 1)}%', 'lost' if lost else '')
if 'prof' in opt:
    import bisect, prof
    s = prof.names(a); at = [x[0] for x in s]; T_ = {}
    for i in np.nonzero(P)[0]: k = s[bisect.bisect_right(at, i)-1][1]; T_[k] = T_.get(k, 0)+int(P[i])
    print(pst, 'steps of', f-(f % 12), 'frames; sum', round(sum(T_.values())/max(pst, 1)/1404.48, 1))
    for k, p in sorted(T_.items(), key=lambda x: -x[1])[:val('top', 34)]: print(f'{p/max(pst, 1)/1404.48:6.1f}  {k}')
    sys.exit()
if 'diary' in opt: np.save(out+'.npy', DB[:L.m_diary_n()]); print(DN)
if 'watch' in opt: print('frame use', a.busy(), a.seen()); print('held', w(a, 'skipped'), w(b, 'skipped'))
if diff or not (cmp_ or lost): fail('the two games differ')
if 'down' in opt and lifted is None: fail(f'nobody was lifted (down at {down})')
elif 'down' in opt: print('down at', down, 'lifted at', lifted)
if ended and 'skip' not in opt: fail('the link ended')
if lost:                                                     # each one must be able to go on alone
    for g, k in ((a, A), (b, B)):
        g.hold(''); L.m_run(g.m, 260); g.w0 = g.get('wy')
    pair(); print('co', a.get('co'), b.get('co'), 'lk_on', a.get('lk_on'), b.get('lk_on'), 'cur', a.get('cur'), b.get('cur'))
    if a.get('co') or b.get('co') or a.get('lk_on') or b.get('lk_on'): fail('still believes in the cable')
    for g, k in ((a, A), (b, B)):
        m = 0
        for q in range(2400):
            if IN(g): k.play(1); m += 1
            else: g.tap('s' if q % 2 else 'a'); L.m_run(g.m, 20)
            if m > 700: break
        print('went on alone for', m, 'frames, kills', w(g, 'kills'), 'hp', [g.get('pl', i, 'hp') for i in (0, 1)])
        if m < 200: fail('could not go on alone')
    pair()
pair(); print('ok' if not bad else 'FAILED '+str(bad), round(time.time()-t0, 1), 's'); sheet(I, 4, out, 1)
