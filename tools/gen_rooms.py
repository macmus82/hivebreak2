"""Rooms -> one ROM bank each."""
import inspect, sys
from multiprocessing import Pool
import numpy as np
import rooms as R, areas, quant
from field import tone
from pack import cached
SRC = ['field.py', 'quant.py']       # and the room's own plan and painter: see job()
NT = 432            # tiles a room may use; the rest is for the status bar and marks on the floor
STATES = [dict(), dict(lamp=.70, glow=.82), dict(lamp=1.25, glow=1.12), dict(sun=1.5, lamp=1.5, amb=(2.6, 2.1, 1.5), glow=1.2, tint=(.16, .09, .02)), dict(sun=4.2, lamp=1., amb=2.4, tint=(.05, .06, .10)),
          dict(sun=.25, lamp=.10, amb=.45, glow=.6), dict(sun=.5, lamp=.6, amb=.7, tint=(.30, .02, .03)), dict(sun=(.5, .8, 1.3), lamp=(.5, .7, 1.), amb=(.8, 1.3, 1.8), glow=.8)]
DOORS = [(14, 0, 4, 2), (30, 12, 2, 4), (14, 26, 4, 2), (0, 12, 2, 4)]            # north, east, south, west: x, y, w, h in tiles


def vram(n): return (n & 255, 8 if n >= 256 else 0)


def lay(v, A, amb):
    """puts the repeating floor into the finished pictures of an arena, in every light"""
    x0, y0, x1, y1 = [q*8 for q in A['zone']]; t = np.tile(R.deck16(A), (14, 16, 1))
    for i, s in enumerate(STATES): v[i][y0:y1, x0:x1] = relight(t, i)[y0:y1, x0:x1]
def relight(c, i):
    """what a colour of the arena's even light becomes in light i"""
    if i < 3: return np.asarray(c, float)         # lamps flicker at the edge only
    s = STATES[i]; g = np.ones(3)*(.45*np.asarray(s.get('sun', 1))+.25*np.asarray(s.get('amb', 1))+.3*np.asarray(s.get('lamp', 1)))+np.asarray(s.get('tint', (0, 0, 0)))*2; return np.clip(c*g**(1/1.35), 0, 1)
def make(name):
    area, plan, seed, extra, gain = R.ROOMS[name]; A = R.ARENA.get(name); NP, LIM = (3, 200) if A else (7, NT); vid = (lambda i: i+128 if i < 128 else i+256) if A else (lambda i: i)
    lq = areas.LIQ.get(area % 10) if 'w' in ''.join(plan) else None
    if lq: LIM -= 16; NP -= 1; li, lc = areas.liquid(lq[0]); lt = np.tile(lc[li[0]], (7, 8, 1))
    v = {}
    for k in ('open', 'shut', 'broken'):
        r = R.build(area, plan, seed, extra, broken=k == 'broken', shut=k == 'shut', name=name); r.f.render()
        v[k] = [tone(r.f.mix(**s), gain) for s in STATES]
        if lq: v[k] = [a*(1-r.f.liq[..., None])+relight(lt, i)*r.f.liq[..., None] for i, a in enumerate(v[k])]
        if A: lay(v[k], A, r.f.amb)
        if k == 'open': g = r.g; cmap = r.cm
    base = v['open']; T = quant.split(base[0]); at = [('open', i) for i in range(896)]
    props = [(x, y) for y in range(14) for x in range(16) if g[y, x] in 'cf']
    own = {}
    for i, (x, y) in enumerate(props):
        for t in ((x*2, y*2-1), (x*2+1, y*2-1), (x*2, y*2), (x*2+1, y*2), (x*2, y*2+1), (x*2+1, y*2+1)): own.setdefault(t, i)
    pat = []
    for i, (x, y) in enumerate(props):
        l = []
        for dy in (-1, 0, 1):
            for dx in (0, 1, 2):
                t = (x*2+dx, y*2+dy)
                if t[0] < 32 and own.get(t, i) == i: l.append((t[1]*32+t[0], len(at))); at.append(('broken', t[1]*32+t[0]))
        pat.append((y*16+x, l))
    drs = []
    for st in ('shut', 'open'):
        for x, y, w, h in DOORS:
            l = []
            for b in range(h):
                for a in range(w): p = (y+b)*32+x+a; l.append(len(at) if st == 'shut' else p); (at.append(('shut', p)) if st == 'shut' else None)
            drs.append(l)
    S = {k: quant.split(v[k][0]) for k in v}; T = np.stack([S[k][p] for k, p in at])
    wt = np.ones(len(at)); wt[896:] = 3
    for y in range(14):
        for x in range(16):
            if g[y, x] in 'cf~oL':
                for a in range(-1, 2): wt[max(y*2+a, 0)*32+x*2:max(y*2+a, 0)*32+x*2+2] = 4
    full = np.zeros(len(at), bool)
    if lq: full[:896] = quant.split(np.repeat(r.f.liq[..., None], 3, -1)).min((1, 2)) > .99; wt[full] = 1e-6
    best = None
    for sd in range(4):                             # a few starts, keep the closest picture
        PAL, ow = quant.palettes(T, NP, sd, 14, wt); idx = quant.indices(T, PAL, ow, .5); e = (((np.take_along_axis(PAL[ow], idx[..., None], 1)-T)@quant.W)**2).sum((1, 2))@wt
        if best is None or e < best[0]: best = (e, PAL, ow, idx)
    _, PAL, ow, idx = best
    if lq:                                          # the liquid's own colours; its shores may use them too
        PAL = np.concatenate([PAL, np.round(lc[None]*31)/31]); E = np.stack([((T[:, :, None]@quant.W-(PAL[p]@quant.W)[None, None])**2).sum(-1).min(-1).sum(-1) for p in range(NP+1)], 1); ow = E.argmin(1); ow[full] = NP; idx = quant.indices(T, PAL, ow, .5); idx[full] = 0; NP += 1
    tiles, pick, fx, fy = quant.fold(T, idx, PAL, ow, LIM, wt)
    f = tiles[pick].reshape(-1, 8, 8); f = np.where(fx[:, None, None] == 1, f[:, :, ::-1], f); f = np.where(fy[:, None, None] == 1, f[:, ::-1], f).reshape(-1, 64)
    pals = []                                       # the colours in every light: what those very pixels look like then
    for s in range(8):
        X = np.stack([quant.split(v[k][s]) for k in ('open', 'shut', 'broken')]); K = {'open': 0, 'shut': 1, 'broken': 2}; X = np.stack([X[K[k]][p] for k, p in at]); P = np.zeros((8, 4, 3))
        for p in range(NP):
            m = ow == p
            for c in range(4):
                q = (f[m] == c)
                if lq and p == NP-1: P[p, c] = relight(lc[c], s); continue
                P[p, c] = X[m][q].mean(0) if q.any() else PAL[p, c]
        pals.append(P)
    word = lambda P: quant.word(P).astype('<u2').tobytes()
    pick = np.array([vid(i) for i in range(len(tiles))])[pick]
    ta = [(int(pick[i]) & 255, int(ow[i]) | (8 if pick[i] >= 256 else 0) | int(fx[i]) << 5 | int(fy[i]) << 6) for i in range(len(at))]
    if lq:
        ln = (184 if A else 160); hw = li.reshape(4, 4, 8, 4, 8).transpose(0, 1, 3, 2, 4).reshape(4, 16, 64)
        for i in np.where(full)[0]: ta[i] = (ln+(i >> 5) % 4*4+i % 4, (NP-1) | 8)
    b = bytearray(0x3100); b[0:len(tiles)*16] = quant.enc(tiles)
    b[0x1C00:0x1F80] = bytes(t for t, a in ta[:896]); b[0x1F80:0x2300] = bytes(a for t, a in ta[:896]); b[0x2300:0x2500] = b''.join(word(P) for P in pals)
    b[0x2500:0x25E0] = bytes(cmap.reshape(-1).astype(np.uint8)); o = 0x2600; assert len(pat) <= 24, (name, len(pat))
    for c, l in pat:
        b[o] = c; b[o+1] = len(l); q = o+2
        for p, i in l: b[q:q+4] = bytes((p & 255, 0x98+(p >> 8), *ta[i])); q += 4
        o += 40
    b[o] = 255; o = 0x2A00
    for l in drs:
        for i in l: b[o], b[o+1] = ta[i]; o += 2
    b[0x2C00] = len(tiles) & 255; b[0x2C01] = len(tiles) >> 8; b[0x2C02] = 1 if A else 0
    if lq: b[0x2C03] = lq[1]; b[0x2C04] = ln; b[0x2C40:0x3040] = quant.enc(hw.reshape(-1, 64))
    if lq: k = np.where(full)[0]; f[k] = hw[0][(k >> 5) % 4*4+k % 4]
    rgb = quant.join(np.take_along_axis(PAL[ow], f[..., None], 1)[:896], 32)
    return (bytes(b), rgb, pals) if A else (bytes(b), rgb)


def srcs(fn, got=None):
    """the source of a painter and of everything of ours it calls"""
    got = {} if got is None else got; todo = [fn.__code__]
    if fn.__name__ in got: return got
    got[fn.__name__] = inspect.getsource(fn)
    while todo:
        c = todo.pop(); todo += [k for k in c.co_consts if inspect.iscode(k)]
        for n in c.co_names:
            q = getattr(areas, n, None) or getattr(R, n, None)
            if inspect.isfunction(q) and q.__module__ in ('areas', 'rooms'): srcs(q, got)
            elif n.isupper() and q is not None and n not in ('ROOMS', 'AREAS', 'ARENA'): got[n] = repr(q)
    return got
def job(n):
    a, plan, seed, extra, gain = R.ROOMS[n]; src = {}
    for q in (R.AREAS[a], R.build, areas.liquid)+((extra,) if extra else ()): srcs(q, src)
    src = sorted(src.items())+[inspect.getsource(q) for q in (R.Room, make, lay, relight)]+[areas.LIQ.get(a % 10)]
    return n, cached('room-'+n, SRC, make, n, key=repr((src, plan, seed, gain, R.ARENA.get(n), R.KIND, R.GATES, STATES, NT, DOORS)))


def build(pk, names=None):
    names = names or list(R.ROOMS); bad = R.check(); assert not bad, bad
    with Pool(6) as p: out = dict(p.imap_unordered(job, names))
    rows = []
    for n in names:
        if n in R.ARENA:                             # the giant's colours, in every light
            import gen_bosses; P = gen_bosses.light(n); b = bytearray(out[n][0])
            for s in range(8): b[0x2300+s*64+24:0x2300+s*64+56] = quant.word(P[s]).astype('<u2').tobytes()
            F = P[0].copy(); keep = (np.abs(F[:, :, None]-np.array(R.ARENA[n]['col'])[None, None]/255).max(-1) < .07).any(-1) | (F.max(-1) < .2)      # the ground stays as it is
            b[0x2C10:0x2C30] = quant.word(np.where(keep[..., None], F, F*.4+np.array((1, .83, .70))*.6)).astype('<u2').tobytes()          # when it is hit
            assert not any(b[0x3100:0x3200]), n
            for s in range(8):                       # burnt out, in every light
                q = P[s]; g = (q*np.array((.3, .5, .2))).sum(-1, keepdims=True); b[0x3100+s*32:0x3120+s*32] = quant.word(np.clip(np.where(keep[..., None], q, g*np.array((.36, .33, .34))+q*.06), 0, 1)).astype('<u2').tobytes()
            out[n] = (bytes(b), out[n][1])
    for a, l in R.plans.AREA.items(): pk.define(f'ROOMS_{a}', '{'+','.join(str(names.index(n)) for n in l)+'}')
    for i, n in enumerate(names): pk.define('ROOM_'+n.upper(), i); rows.append(pk.add('_room_'+n, out[n][0], 0x4000))
    pk.table('rooms', rows); return out


if __name__ == '__main__':
    from pack import Pack
    from PIL import Image
    out = build(Pack(), sys.argv[2:] or None); L = [o[1] for o in out.values()]; n = 3 if len(L) > 2 else len(L)
    L += [L[0]*0]*(-len(L) % n); a = np.vstack([np.hstack(L[i:i+n]) for i in range(0, len(L), n)]); im = Image.fromarray((a*255).astype(np.uint8)); z = 3 if len(L) < 3 else 2; im.resize((im.width*z, im.height*z), 0).save(sys.argv[1])
