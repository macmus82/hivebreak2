"""The giants' films -> ROM. One picture: at most 128 different tiles, then the places to hit, then rows of map to lay over the
arena. The first three palettes belong to the arena, the other four to the giant; the floor's gap and plate colours are in all of
the giant's palettes that reach the edge, so no blocks show round it."""
import inspect, sys
from multiprocessing import Pool
import numpy as np
import bosses as B, giants, rooms as R, gen_rooms as G, quant
from field import tone
from pack import cached
from quant import W as W0
CHROMA = 1.9                                  # small things in strong colours matter more here than in the rooms
W = W0*np.array([1., CHROMA, CHROMA]); WI = np.linalg.inv(W)
B.others()
SRC = ['rt.py', 'field.py', 'quant.py']      # and the giant's own model, its arena's floor and this file: see get()
NB = 128; NPAL = 4; GAIN = 1.25
TI = 1.5
def untone(c):
    """light that `tone` turns into this colour (greys and near greys are what floors are)"""
    c = np.asarray(c, float); g = np.linspace(0, 3, 4000); v = tone(np.repeat(g[:, None, None], 3, 2), GAIN, 1., 0)[:, 0, 0]; return np.interp(c, v, g)
def shoot(a):
    """bare ground keeps the floor's own colours; in the giant's shadow each becomes the next darker one, so a shadow has a sharp edge and no blocks show"""
    name, i = a; A = R.ARENA[B.BOSS[name][5]]; f = R.deck16(A); col = np.array(A['col'], float)/255; lin, parts, gr = B.frame(name, i, untone(f)); img = tone(lin, GAIN, 1.12, .45); h, w, _ = img.shape
    fl = np.tile(f, (h//16+1, w//16+1, 1))[:h, :w]; q = np.abs(fl[:, :, None]-col).sum(-1).argmin(-1); dark = col[np.maximum(q-1, 0)]; img = np.where((gr >= 0)[..., None], np.where((gr < .62)[..., None], dark, fl), img)
    same = np.abs(img-fl).max(-1) < .002; return img, quant.split(np.repeat(same[..., None], 3, 2)*1.)[..., 0].min(1) > .5, parts
def fit(a):
    """four palettes: the ones used on the edge keep the floor's two colours"""
    T, edge, floor, sd = a; X = T@W; pin = floor[:2]@W; best = None
    for sd in (sd,):
        r = np.random.default_rng(sd); P = np.zeros((NPAL, 4, 3)); F = np.hstack([np.median(X, 1), X.std(1)]); own = np.where(edge, 0, NPAL//2)
        for g, a in ((edge, 0), (~edge, NPAL//2)):
            C = quant._km(F[g], NPAL//2, sd); own[g] = a+((F[g][:, None]-C)**2).sum(-1).argmin(1)
        for it in range(14):
            for p in range(NPAL):
                m = np.where(own == p)[0]; k = 2 if p < NPAL//2 else 0
                if not len(m): continue
                Y = X[m].reshape(-1, 3)
                if len(Y) > 6000: Y = Y[r.choice(len(Y), 6000, False)]
                if it == 0:
                    if k: d = ((Y[:, None]-pin)**2).sum(-1).min(1); Y2 = Y[d > .004]; P[p] = np.vstack([pin, quant._km(Y2 if len(Y2) > 50 else Y, 2, sd+p)])
                    else: P[p] = quant._km(Y, 4, sd+p)
                for _ in range(2):
                    a = ((Y[:, None]-P[p])**2).sum(-1).argmin(1)
                    for j in range(k, 4):
                        if (a == j).any(): P[p][j] = Y[a == j].mean(0)
            E = np.stack([((X[:, :, None]-P[p])**2).sum(-1).min(-1).sum(-1) for p in range(NPAL)], 1); E[edge, NPAL//2:] *= 4; own = E.argmin(1)
        e = E.min(1).sum()
        if best is None or e < best[0]: best = (e, P.copy())
    return best[0], np.round(np.clip(best[1]@WI, 0, 1)*31)/31
def squeeze(a):
    img, clear, parts, PAL, FL = a
    if clear.all(): return b'', bytes(19)+b'\xff'*(img.shape[0]//8), img, 0
    T = quant.split(img)[~clear]; X = T@W; E = np.stack([((X[:, :, None]-PAL[p]@W)**2).sum(-1).min(-1).sum(-1) for p in range(NPAL)], 1); fl = np.abs(T[:, :, None]-np.asarray(FL)).max(-1).min(-1) < .02; E[fl.mean(1) > .08, NPAL//2:] *= 4; own = E.argmin(1)
    idx = quant.indices(T, PAL, own, 0.); nu = len(np.unique(idx, axis=0)); w = np.ones(len(T)); tiles, pick, fx, fy = quant.fold(T, idx, PAL, own, NB, w)
    f = tiles[pick].reshape(-1, 8, 8); f = np.where(fx[:, None, None] == 1, f[:, :, ::-1], f); f = np.where(fy[:, None, None] == 1, f[:, ::-1], f).reshape(-1, 64)
    h, wd = img.shape[0]//8, img.shape[1]//8; cell = np.full((h*wd, 2), -1); cell[~clear] = np.stack([pick, own+3 | fx << 5 | fy << 6], 1); rgb = quant.split(img).copy(); rgb[~clear] = np.take_along_axis(PAL[own], f[..., None], 1)
    # tiles, parts (x, y, reach) x 6 and 255, rows: (skip, count, ids, attributes)..., 255
    b = bytearray(quant.enc(tiles)); head = bytearray([len(tiles)])
    for x, y, r in parts: head += bytes((max(x, 0), max(y, 0), r))
    head += bytes((0, 0, 0))*(6-len(parts))
    for y in range(h):
        x = 0; last = 0
        while x < wd:
            if cell[y*wd+x, 0] < 0: x += 1; continue
            e = x
            while e < wd and cell[y*wd+e, 0] >= 0: e += 1
            q = cell[y*wd+x:y*wd+e]; head += bytes((x-last, e-x))+bytes(q[:, 0].tolist())+bytes(q[:, 1].tolist()); x = last = e
        head.append(255)
    return bytes(b), bytes(head), quant.join(rgb, wd), nu
def make(name):
    fn, mt, film, (w, h), _, arena = B.BOSS[name]; F = film()
    with Pool(6) as p:
        S = p.map(shoot, [(name, i) for i in range(len(F))], 1); A = R.ARENA[arena]; col = np.round(np.array(A['col'], float)/255*31)/31; T = []; E = []; r = np.random.default_rng(1)
        for img, clear, _ in S:
            t = quant.split(img)[~clear]; d = np.abs(t[:, :, None]-np.array(A['col'], float)/255).max(-1).min(-1) < .02; T.append(t); E.append(d.mean(1) > .08)
        T = np.concatenate(T); E = np.concatenate(E); sat = np.ptp(T, -1).mean(1)*1.; k = r.choice(len(T), min(2600, len(T)), False, (.12+sat)/(.12+sat).sum()); PAL = min(p.map(fit, [(T[k], E[k], col, sd) for sd in range(6)], 1), key=lambda q: q[0])[1]; out = p.map(squeeze, [(a, c, q, PAL, np.array(A['col'], float)/255) for a, c, q in S], 1)
    names = []
    for n, *_ in F:
        if n not in names: names.append(n)
    first = {n: [q[0] for q in F].index(n) for n in names}; pals = [np.stack([G.relight(PAL[p], i) for p in range(NPAL)]) for i in range(8)]
    return dict(out=[(a, b) for a, b, _, _ in out], pics=[c for _, _, c, _ in out], uses=[n for *_, n in out], first=first, n=len(F), PAL=PAL, pals=pals, wh=(w, h))
def get(name):
    fn, mt, film, *rest = B.BOSS[name]; src = [inspect.getsource(f) for f in (fn, film, B.photo, B.frame, B.spike, B.grain, giants.fan, shoot, fit, squeeze, make, G.relight, R.deck16)]
    return cached('boss-'+name, SRC, make, name, key=repr((src, rest, R.ARENA[rest[2]], G.STATES, NB, NPAL, GAIN, CHROMA, [(k, vars(v)) for k, v in mt.items()])))
def build(pk):
    for name, (*_, (cw, ch), _, arena) in B.BOSS.items():
        D = get(name); U = name.upper(); rows = [pk.add('_boss_'+name, a+b) for a, b in D['out']]; pk.add('FILM_'+U, b''.join(bytes((k, p & 255, p >> 8, len(a)//16)) for (k, p), (a, b) in zip(rows, D['out'])))        # bank, address, tiles
        for n, i in D['first'].items(): pk.define(f'{U}_{n.upper()}', i)
        z = R.ARENA[arena]['zone']
        for k, v in dict(W=cw, H=ch, CX=B.BOSS[name][4][0], CY=B.BOSS[name][4][1], X0=z[0], Y0=z[1], X1=z[2]-cw, Y1=z[3]-ch).items(): pk.define(f'{U}_{k}', v)
def light(arena):
    """colours of the giant that lives there, in every light: 8 x 4 palettes"""
    for n, v in B.BOSS.items():
        if v[5] == arena: return get(n)['pals']
if __name__ == '__main__':
    from PIL import Image; import time
    t = time.time(); D = get(sys.argv[2]); sel = [int(a) for a in sys.argv[3:]] or range(D['n']); L = [D['pics'][i] for i in sel]; print('tiles wanted', max(D['uses']), 'mean', np.mean(D['uses']), 'bytes', sum(len(a)+len(b) for a, b in D['out']), round(time.time()-t, 1), 's')
    print((D['PAL']*31).astype(int).tolist()); c = min(3, len(L)); L += [L[0]*0]*(-len(L) % c); a = np.vstack([np.hstack(L[i:i+c]) for i in range(0, len(L), c)]); im = Image.fromarray((a*255).astype(np.uint8)); z = 4 if len(L) < 5 else 2; im.resize((im.width*z, im.height*z), 0).save(sys.argv[1])
