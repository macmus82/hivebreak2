"""Two consoles, one cable: connect through the menus, a bot on each side, and compare the whole simulation at every step.
usage: link.py seed ppm frames out.png [camp|stand|rush] [god] [swap] [hard] [area=N] [depth=N] [charge] [cut=N] [down] [skip] [quick]
ppm: how far the second console's crystal is off; cut: pull the cable after so many frames; down: one lies down and is lifted; skip: rooms open by themselves;
quick: both fire until the gun runs hot and time their reloads; charge: the Skyfire is ready again every five seconds;
depth=6: the giant of that area, brought to its storms sooner"""
import sys, time
from bot import *
t0 = time.time(); seed, ppm, N, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; opt = sys.argv[5:]; val = lambda n, d=0: next((int(o.split('=')[1]) for o in opt if o.startswith(n+'=')), d)
mode = next((m for m in ('stand', 'rush') if m in opt), 'camp'); L.m_steps.argtypes = (C.c_int, vp, C.c_int, C.c_int); L.m_stepr.restype = u8p; L.m_stepr.argtypes = (C.c_int, C.c_uint, C.POINTER(C.c_int)); L.m_poked.argtypes = (C.c_int,); L.m_ser.argtypes = (vp,); L.m_ser.restype = C.c_uint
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
first = val('area')
if first:                                                    # a saved game for two that starts at this area
    d = [0, 0, first, int('hard' in opt), val('depth'), 2, 1, *range(6), 0, 1, 6, 6, 6, 6, 0, *[0]*12, 60, 0, 255, 15, (1 << first-1) & 255 and ((1 << first-1)-1) & 255 or 255, 0, 10, 0, 5, 0, 0]
    for g in T:
        for i, v in enumerate(d): g.set('sv', v, i)
both(100)
for _ in range({'camp': 0, 'stand': 1, 'rush': 2}[mode]): tap('r', '')
pair(); tap('a', ''); 
if not first:
    if 'hard' in opt: tap('', 'r')
    pair(); tap('', 'a'); pair()
if 'swap' in opt: tap('r', '')
pair(); tap('a', '', 80)
L.m_noise(val('noise'))
# what the simulation owns: struct arrays without the fields that only the picture uses
F = {n: fields(t) for n, t in (('pl', 'marine'), ('en', 'alien'), ('bu', 'bullet'), ('it', 'item'), ('hp_', 'helper'))}; NUM = dict(pl=2, en=16, bu=16, it=6, hp_=2)
VIS = dict(en=('shown', 'an', 'at', 'tile', 'cell', 'pal', 'flash'), bu=('tile', 'at'), pl=(), it=('a',), hp_=())
SINGLE = [('rs', 2), ('cores', 2), ('marks', 12), ('secs', 2), ('owned', 2), ('logs', 2), ('kills', 2), ('en_n', 1), ('bo_hp', 2), ('b_st', 1), ('b_i', 1), ('b_t', 1), ('bo_x', 1), ('bo_y', 1), ('bo_f', 1), ('bo_sf', 1), ('gst', 1), ('spawn_n', 1), ('combo', 1), ('area', 1), ('depth', 1), ('prog', 1), ('slow_t', 1), ('stop_t', 1), ('ex', 16), ('ey', 16), ('er', 16), ('sh', 40*8), ('cm', 224), ('charge', 1), ('sky_t', 1), ('sky_x', 1), ('sky_y', 1), ('capt', 1), ('capt_w', 1), ('gold_n', 1), ('sh_i', 1), ('storms', 1), ('sto', 11)]
MASK = {n: np.concatenate([np.array([not any(o <= k % F[n][1] < o+z for q in VIS[n] for o, z, _ in (F[n][0][q],)) for k in range(F[n][1]*NUM[n])])]) for n in F}
for i, g in enumerate(T): L.m_steps(i, g.m, g.ad('pads'), g.ad('tick')); g.sl = 0; g.tk = None      # the memory of both at the end of every single step
def state(g, M):
    o = {}
    for n in F: q = g.ad(n)-0xC000; o[n] = M[q:q+len(MASK[n])][MASK[n]].tobytes()
    for n, k in SINGLE: q = g.ad(n)-0xC000; o[n] = M[q:q+k].tobytes()
    return o
def steps(keep):                                             # takes over what both did since the last call; steps are counted from the byte that wraps
    for i, g in enumerate(T):
        n = L.m_stepn(i); t = C.c_int(); assert n-g.sl < 64
        while g.sl < n:
            r = L.m_stepr(i, g.sl, C.byref(t)); g.sl += 1; g.tk = t.value if g.tk is None else g.tk+((t.value-g.tk) & 255)
            if keep: hist.setdefault(g.tk, {})[i] = state(g, np.ctypeslib.as_array(r, (0x2000,)))
if 'watch' in opt: a.watch(at='_post')
A, B = [Bot(q, z, 'quick' if 'quick' in opt else 'good') for q, z in ((a, seed), (b, seed+50))]; A.me = lambda: a.get('cur'); B.me = lambda: b.get('cur'); hist = {}; cmp_ = diff = alone_ = 0; f = 0; f0 = a.get('tick'); snap = 0; gf = vf = ff = fv = 0; cut = val('cut'); lifted = down = None; rooms = set(); lost = 0; seen_tk = [None, None]; IN = lambda g: g.get('wy') == 128; menus = 0; ended = 0; skipT = godT = 0; until = val('until'); chT = -200; stT = 0; sky = sto_ = most = 0; left = giants = 0; rk = random.Random(seed); quits = 0
P = np.zeros(0x400000, np.uint32); pst = 0; L.m_prof2.argtypes = (vp, vp, C.c_void_p, C.c_int, C.c_int, C.c_int); pover = val('over')/100
if 'diary' in opt:
    DN = [n for n in ('frame', 'half', 'link_pads', 'pop', 'step', 'draw', 'spent', 'hud_step') if '_'+n in a.sym]; DB = np.zeros((400000, 4), np.int32); L.m_diary.argtypes = (vp, vp, C.c_void_p, C.c_int, C.c_void_p, C.c_int); L.m_diary(a.m, b.m, np.array([a.sym['_'+n] for n in DN], np.int32).ctypes.data, len(DN), DB.ctypes.data, 400000)
while f < N:
    if IN(a) and IN(b):
        rooms.add((a.get('area'), a.get('depth')))
        if 'down' in opt and f > 700 and down is None and a.get('gst') == 1 and hist and max(hist)-min(hist) < 20: down = f
        ka, kb = A.think(), B.think()
        if down is not None and lifted is None and P2.get('pl', P1.get('cur'), 'act') == 3:       # the other one walks to the fallen partner and stays there
            c = P1.get('cur'); x, y = P2.get('pl', c, 'x') >> 8, P2.get('pl', c, 'y') >> 8; mx, my = P2.get('pl', c ^ 1, 'x') >> 8, P2.get('pl', c ^ 1, 'y') >> 8; k = B if P2 is b else A; d = k.path(mx, my, x, y); d = d or (0, 0)
            q = ('r' if x-mx > 5 else 'l' if x-mx < -5 else '')+('d' if y-my > 5 else 'u' if y-my < -5 else '') if math.hypot(x-mx, y-my) < 22 else ('r' if d[0] > .4 else 'l' if d[0] < -.4 else '')+('d' if d[1] > .4 else 'u' if d[1] < -.4 else '')
            if P2 is b: kb = q
            else: ka = q
        a.hold(ka); b.hold(kb); t1 = a.get('tick')
        if 'prof' in opt and a.get('gst') != 1: both(2); f += 2; continue
        if 'prof' in opt: pst += L.m_prof2(a.m, b.m, P.ctypes.data, 2, int(pover*140448), a.sym['_post']); f += 2; continue
        for _ in range(2):
            both(1); f += 1
            lost or steps(True)
        q = (a.get('tick')-t1) & 255; gf += q; vf += 2
        if a.get('gst') == 1: ff += q; fv += 2
        W = []; free = L.m_poked(0) and L.m_poked(1)             # changes, made on both at the same step
        if free and 'god' in opt and f-godT > 20: godT = f; W += [('pl', 6, i, 'hp') for i in (0, 1)]
        if free and down is not None and f == down+f % 2 and all(g.get('pl', P1.get('cur'), 'act') == 0 for g in T): u_ = P1.get('cur'); W += [('pl', 0, u_, 'hp'), ('pl', 3, u_, 'act'), ('pl', 0, u_, 't'), ('pl', 0, u_, 'step')]; down = f; pair()
        elif down is not None and f == down+f % 2: down += 2
        if down is not None and f > down+40 and lifted is None and a.get('pl', P1.get('cur'), 'act') < 3: lifted = f; pair()
        if free and 'skip' in opt and f-skipT > (110 if a.get('gst') < 3 else 20) and not cut and not (until and a.get('area') >= until):
            skipT = f; u_ = int(a.get('pl', 0, 'act') > 2); W += [('gst', 3, 0, None)]
            if a.get('task') == 5: giants += bool(a.get('bo_on')); a.get('bo_on') and pair(); W += [('bo_on', 0, 0, None)]
            else: W += [('pl', 5 << 8, u_, 'y'), ('pl', 128 << 8, u_, 'x')]
        if free and 'charge' in opt and f-chT > 300: chT = f; W += [('charge', 240, 0, None)]
        if free and val('depth') == 6 and a.get('bo_on') and a.get('b_st') == 1 and a.get('storms') < 2 and not a.rd(0xC460) and f-stT > 400: stT = f; mx = w(a, 'bo_max')*(6 if a.get('storms') == 0 else 3)//10; W += [('bo_hp', mx & 255, 0, None), ('bo_hp', mx >> 8, 1, None)]
        sky += bool(a.get('sky_t')); sto_ += bool(a.rd(0xC460)); most = max(most, sum(1 for q in range(40) if a.get('sh', q, 'k')))
        if W: poke_both(T, W, own=(a,) if 'watch' in opt else ())
        if until and a.get('area') >= until and a.get('gst') == 1:
            left += 2
            if left > 200: break
    else:
        menus += 1; k = menus % 8; q = lambda j: 's' if k == j else rk.choice('lraua') if k in (1, 2, 3, 5, 6) and rk.random() < .5 else ''; both(3, q(0), q(4)); both(9, '', ''); f += 12
        steps(False)
        if menus % 6 == 0: pair()
    for k in [k for k in hist if k < max(hist)-12]:
        h = hist.pop(k); alone_ += len(h) == 1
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
print(f'{mode} seed {seed} ppm {ppm}: {len(rooms)} rooms, {giants} giants, {menus} looks at screens, last {max(rooms) if rooms else 0}, kills {w(a, "kills")}, compared {cmp_} steps ({alone_} seen on one side only), {diff} differ, damaged bytes {a.get("lk_bad")} {b.get("lk_bad")}, speed {100*gf//max(vf, 1)}%, in fights {100*ff//max(fv, 1)}%', 'lost' if lost else '')
if 'prof' in opt:
    import bisect, prof
    s = prof.names(a); at = [x[0] for x in s]; T_ = {}
    for i in np.nonzero(P)[0]: k = s[bisect.bisect_right(at, i)-1][1]; T_[k] = T_.get(k, 0)+int(P[i])
    print(pst, 'steps of', f-(f % 12), 'frames; sum', round(sum(T_.values())/max(pst, 1)/1404.48, 1))
    for k, p in sorted(T_.items(), key=lambda x: -x[1])[:val('top', 34)]: print(f'{p/max(pst, 1)/1404.48:6.1f}  {k}')
    sys.exit()
if 'diary' in opt: np.save(out+'.npy', DB[:L.m_diary_n()]); print(DN)
if 'charge' in opt or val('depth') == 6: print('skyfire', sky*2, 'frames, storms', sto_*2, 'frames, up to', most, 'shots, giants down', w(a, 'kills')); (sky or 'charge' not in opt) and (sto_ or val('depth') != 6) or fail('no skyfire or no storm')
if 'quick' in opt: print('timed reloads', A.done[0], B.done[0]); A.done[0] and B.done[0] or fail('nobody reloaded')
if 'watch' in opt:
    s_ = a.seen(); print('frame use', a.busy(), s_)
    if s_['tiles']+s_['palettes']+s_['sprites']+s_['wild']: fail('writes were dropped')
if diff: fail('the two games differ')
if 'prof' not in opt and cmp_ < (.5*min(f, lost or f) if menus < 3 else 300): fail(f'only {cmp_} steps compared')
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
