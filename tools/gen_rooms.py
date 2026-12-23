"""Rooms -> one ROM bank each."""
import sys
from multiprocessing import Pool
import numpy as np
import rooms as R, quant
from field import tone
from pack import cached
SRC = ['field.py', 'quant.py', 'rooms.py', 'gen_rooms.py']
NT = 432            # tiles a room may use; the rest is for the status bar and marks on the floor
STATES = [dict(), dict(lamp=.70, glow=.82), dict(lamp=1.25, glow=1.12), dict(sun=1.5, lamp=1.5, amb=(2.6, 2.1, 1.5), glow=1.2, tint=(.16, .09, .02)), dict(sun=4.2, lamp=1., amb=2.4, tint=(.05, .06, .10)),
          dict(sun=.25, lamp=.10, amb=.45, glow=.6), dict(sun=.5, lamp=.6, amb=.7, tint=(.30, .02, .03)), dict(sun=(.5, .8, 1.3), lamp=(.5, .7, 1.), amb=(.8, 1.3, 1.8), glow=.8)]
DOORS = [(14, 0, 4, 2), (30, 12, 2, 4), (14, 26, 4, 2), (0, 12, 2, 4)]            # north, east, south, west: x, y, w, h in tiles


def vram(n): return (n & 255, 8 if n >= 256 else 0)


def make(name):
    area, plan, seed, extra, gain = R.ROOMS[name]
    v = {}
    for k in ('open', 'shut', 'broken'):
        r = R.build(area, plan, seed, extra, broken=k == 'broken', shut=k == 'shut'); r.f.render(); v[k] = [tone(r.f.mix(**s), gain) for s in (STATES if k == 'open' else STATES if k == 'shut' else STATES)]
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
    best = None
    for sd in range(4):                             # a few starts, keep the closest picture
        PAL, ow = quant.palettes(T, 7, sd, 14, wt); idx = quant.indices(T, PAL, ow, .5); e = (((np.take_along_axis(PAL[ow], idx[..., None], 1)-T)@quant.W)**2).sum((1, 2))@wt
        if best is None or e < best[0]: best = (e, PAL, ow, idx)
    _, PAL, ow, idx = best; tiles, pick, fx, fy = quant.fold(T, idx, PAL, ow, NT, wt)
    f = tiles[pick].reshape(-1, 8, 8); f = np.where(fx[:, None, None] == 1, f[:, :, ::-1], f); f = np.where(fy[:, None, None] == 1, f[:, ::-1], f).reshape(-1, 64)
    pals = []                                       # the colours in every light: what those very pixels look like then
    for s in range(8):
        X = np.stack([quant.split(v[k][s]) for k in ('open', 'shut', 'broken')]); K = {'open': 0, 'shut': 1, 'broken': 2}; X = np.stack([X[K[k]][p] for k, p in at]); P = np.zeros((8, 4, 3))
        for p in range(7):
            m = ow == p
            for c in range(4):
                q = (f[m] == c); P[p, c] = X[m][q].mean(0) if q.any() else PAL[p, c]
        pals.append(P)
    word = lambda P: quant.word(P).astype('<u2').tobytes()
    ta = [(int(pick[i]) & 255, int(ow[i]) | (8 if pick[i] >= 256 else 0) | int(fx[i]) << 5 | int(fy[i]) << 6) for i in range(len(at))]
    b = bytearray(0x3000); b[0:len(tiles)*16] = quant.enc(tiles)
    b[0x1C00:0x1F80] = bytes(t for t, a in ta[:896]); b[0x1F80:0x2300] = bytes(a for t, a in ta[:896]); b[0x2300:0x2500] = b''.join(word(P) for P in pals)
    b[0x2500:0x25E0] = bytes(cmap.reshape(-1).astype(np.uint8)); o = 0x2600; assert len(pat) <= 24, (name, len(pat))
    for c, l in pat:
        b[o] = c; b[o+1] = len(l); q = o+2
        for p, i in l: b[q:q+4] = bytes((p & 255, 0x98+(p >> 8), *ta[i])); q += 4
        o += 40
    b[o] = 255; o = 0x2A00
    for l in drs:
        for i in l: b[o], b[o+1] = ta[i]; o += 2
    b[0x2C00] = len(tiles) & 255; b[0x2C01] = len(tiles) >> 8
    rgb = quant.join(np.take_along_axis(PAL[ow], f[..., None], 1)[:896], 32)
    return bytes(b), rgb


def job(n): return n, cached('room-'+n, SRC, make, n)


def build(pk, names=None):
    names = names or list(R.ROOMS)
    with Pool(6) as p: out = dict(p.imap_unordered(job, names))
    rows = []
    for i, n in enumerate(names): pk.define('ROOM_'+n.upper(), i); rows.append(pk.add('_room_'+n, out[n][0], 0x4000))
    pk.table('rooms', rows); return out


if __name__ == '__main__':
    from pack import Pack
    from PIL import Image
    out = build(Pack(), sys.argv[2:] or None); L = [o[1] for o in out.values()]; n = 3 if len(L) > 2 else len(L)
    L += [L[0]*0]*(-len(L) % n); a = np.vstack([np.hstack(L[i:i+n]) for i in range(0, len(L), n)]); im = Image.fromarray((a*255).astype(np.uint8)); z = 3 if len(L) < 3 else 2; im.resize((im.width*z, im.height*z), 0).save(sys.argv[1])
