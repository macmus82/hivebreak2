"""True-colour picture -> Game Boy Color background: a few palettes of four colours, one palette per 8x8 tile, and a
limited number of different tiles (mirrored copies count as one)."""
import numpy as np


def to555(c): return np.clip(np.round(np.asarray(c)*31), 0, 31).astype(int)
def word(c): c = to555(c); return c[..., 0] | c[..., 1] << 5 | c[..., 2] << 10
# how much a difference is seen: brightness, then red-green, then blue-yellow
W = np.array([[.36, .56, .16], [.62, -.55, -.07], [-.17, -.33, .50]]).T; WI = np.linalg.inv(W)


def _km(P, k, seed, it=14, w=None):
    r = np.random.default_rng(seed); w = np.ones(len(P)) if w is None else w
    C = P[r.choice(len(P), 1)]
    while len(C) < k:
        d = ((P[:, None]-C[None])**2).sum(-1).min(1)*w; s = d.sum(); C = np.vstack([C, P[r.choice(len(P), p=d/s) if s > 0 else 0]])
    for _ in range(it):
        a = ((P[:, None]-C[None])**2).sum(-1).argmin(1)
        for j in range(k):
            m = a == j
            if m.any(): C[j] = np.average(P[m], 0, w[m])
    return C


def palettes(tiles, npal, seed=0, iters=16, weight=None):
    """tiles: n x 64 x 3 (0..1). returns palettes npal x 4 x 3 (dark to light) and the palette of each tile"""
    T = tiles@W; n = len(T); r = np.random.default_rng(seed); mean = T.mean(1); sd = T.std(1)
    F = np.hstack([mean*1.6, sd*1.2]); wt = np.ones(n) if weight is None else weight; C = _km(F, npal, seed, w=wt); own = ((F[:, None]-C[None])**2).sum(-1).argmin(1)
    PAL = np.zeros((npal, 4, 3))
    for it in range(iters):
        for p in range(npal):
            m = np.where(own == p)[0]
            if not len(m): PAL[p] = _km(T[r.integers(n)], 4, seed); continue
            X = T[m].reshape(-1, 3); q = np.repeat(wt[m], 64)
            if len(X) > 5000: c = r.choice(len(X), 5000, False, q/q.sum()); X = X[c]; q = np.ones(5000)
            if it == 0: PAL[p] = _km(X, 4, seed+p, w=q)
            else:
                for _ in range(2):
                    a = ((X[:, None]-PAL[p][None])**2).sum(-1).argmin(1)
                    for j in range(4):
                        if (a == j).any(): PAL[p][j] = np.average(X[a == j], 0, q[a == j])
                        else: PAL[p][j] = X[((X[:, None]-PAL[p][None])**2).sum(-1).min(1).argmax()]
        E = np.stack([((T[:, :, None]-PAL[p][None, None])**2).sum(-1).min(-1).sum(-1) for p in range(npal)], 1); own = E.argmin(1)
    PAL = np.round(np.clip(PAL@WI, 0, 1)*31)/31
    for p in range(npal): PAL[p] = PAL[p][np.argsort(PAL[p]@W[:, 0], kind='stable')]
    return PAL, own


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16-.47


def indices(tiles, PAL, own, dither=0.):
    T = tiles@W; P = PAL[own]@W
    d = ((T[:, :, None]-P[:, None])**2).sum(-1); a = d.argmin(-1)
    if dither:                                    # mix the two nearest colours only where a pixel lies between them
        o = np.argsort(d, -1); d1 = np.sqrt(np.take_along_axis(d, o[..., :1], -1))[..., 0]; d2 = np.sqrt(np.take_along_axis(d, o[..., 1:2], -1))[..., 0]
        by = np.tile(BAYER, (2, 2)).reshape(-1); f = d1/(d1+d2+1e-9); a = np.where(f+by[None]*dither > .5, o[..., 1], a)
    return a


def fold(tiles, idx, PAL, own, limit, weight=None):
    """makes do with `limit` different tiles. returns patterns, and for each place: pattern, mirrored x, mirrored y"""
    n = len(idx); T = tiles@W; flips = [np.arange(64).reshape(8, 8)]; flips += [flips[0][:, ::-1], flips[0][::-1], flips[0][::-1, ::-1]]; flips = [f.reshape(-1) for f in flips]
    P = PAL[own]@W; cost = ((T[:, :, None]-P[:, None])**2).sum(-1)          # n x 64 x 4: price of each colour at each point
    uniq, inv = np.unique(idx, axis=0, return_inverse=True); inv = inv.reshape(-1); U = len(uniq)
    E = np.empty((n, U, 4), np.float32); one = np.eye(4, dtype=np.float32)
    C = cost.reshape(n, -1).astype(np.float32)
    for f in range(4): E[:, :, f] = C@one[uniq[:, flips[f]]].reshape(U, -1).T
    B = E.min(-1); alive = np.ones(U, bool); weight = np.ones(n) if weight is None else weight
    while alive.sum() > limit:                                             # drop the tile that will be missed least
        ids = np.where(alive)[0]; b = B[:, ids]; o = np.argpartition(b, 1, 1)[:, :2]; v = np.take_along_axis(b, o, 1); s = v[:, 0] > v[:, 1]; first = np.where(s, o[:, 1], o[:, 0]); loss = np.abs(v[:, 1]-v[:, 0])*weight
        L = np.bincount(first, loss, len(ids)); k = max(1, int((alive.sum()-limit)*.12)); alive[ids[np.argsort(L)[:k]]] = False
    ids = np.where(alive)[0]; pick = B[:, ids].argmin(1); fl = np.take_along_axis(E[:, ids], pick[:, None, None], 1)[:, 0].argmin(-1)
    return uniq[ids], pick, fl & 1, fl >> 1


def split(img): h, w, _ = img.shape; return img.reshape(h//8, 8, w//8, 8, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 64, 3)
def join(rgb, tw): n = len(rgb); return rgb.reshape(n//tw, tw, 8, 8, 3).transpose(0, 2, 1, 3, 4).reshape(n//tw*8, tw*8, 3)


def picture(img, npal=7, limit=440, seed=0, dither=0., iters=16, weight=None):
    """-> dict with everything the console needs, and `rgb`, what it will look like"""
    T = split(img); PAL, own = palettes(T, npal, seed, iters, weight); idx = indices(T, PAL, own, dither)
    pat, pick, fx, fy = fold(T, idx, PAL, own, limit, weight)
    f = pat[pick].reshape(-1, 8, 8); f = np.where(fx[:, None, None] == 1, f[:, :, ::-1], f); f = np.where(fy[:, None, None] == 1, f[:, ::-1], f)
    rgb = join(np.take_along_axis(PAL[own], f.reshape(-1, 64)[..., None], 1), img.shape[1]//8)
    return dict(pal=PAL, tiles=pat, map=pick, own=own, fx=fx, fy=fy, rgb=rgb, idx=idx)


def enc(pat):
    """n x 64 indices -> 16 bytes a tile"""
    p = np.asarray(pat).reshape(-1, 8, 8).astype(np.uint8); b = 1 << np.arange(7, -1, -1)
    return np.stack([((p & 1)*b).sum(-1), ((p >> 1 & 1)*b).sum(-1)], -1).astype(np.uint8).tobytes()
