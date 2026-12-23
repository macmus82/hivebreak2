"""Ray-marches models made of soft primitives. Everything with a body in the game (marines, aliens, bosses, title, story
pictures) is built from these and photographed from every side.

World axes: x right, y south (down the screen), z up. One unit is one screen pixel. Models face SOUTH; yaw turns them
clockwise as seen on the screen: 0 south, 90 west, 180 north, 270 east.
"""
import math
import numpy as np
from numba import njit, prange

# primitive table columns: type, k, mat, r1, r2, | c(3) | h(3) | R(9)
NC = 20
ELL, CAP, BOX, TOR, CYL = range(5)


def rot(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    if axis == 'x': return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 'y': return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


class Model:
    """A list of primitives. push/pop place a group; every shape takes the current frame."""
    def __init__(s): s.p = []; s.R = np.eye(3); s.T = np.zeros(3); s.st = []; s.k = 0.0; s.sc = 1.0
    def push(s, at=(0, 0, 0), yaw=0, tilt=0, roll=0, sc=1.0):
        s.st.append((s.R, s.T, s.sc)); s.T = s.T + s.R@(np.array(at, float)*s.sc); s.sc = s.sc*sc
        s.R = s.R@rot('z', yaw)@rot('x', tilt)@rot('y', roll); return s
    def pop(s): s.R, s.T, s.sc = s.st.pop(); return s
    def _put(s, t, m, c, h, R, r1=0., r2=0., k=None):
        k = (s.k if k is None else k)*s.sc
        s.p.append([t, k, m, r1*s.sc, r2*s.sc, *c, *h, *R.T.ravel()]); return s
    def ell(s, m, c, r, k=None, yaw=0, tilt=0, roll=0):
        r = (r, r, r) if np.isscalar(r) else r
        return s._put(ELL, m, s.T+s.R@(np.array(c, float)*s.sc), np.array(r, float)*s.sc, s.R@rot('z', yaw)@rot('x', tilt)@rot('y', roll), k=k)
    def cap(s, m, a, b, r1, r2=None, k=None):
        a = s.T+s.R@(np.array(a, float)*s.sc); b = s.T+s.R@(np.array(b, float)*s.sc)
        return s._put(CAP, m, a, b, np.eye(3), r1, r1 if r2 is None else r2, k)
    def box(s, m, c, h, rnd=0.3, k=None, yaw=0, tilt=0, roll=0):
        return s._put(BOX, m, s.T+s.R@(np.array(c, float)*s.sc), np.array(h, float)*s.sc, s.R@rot('z', yaw)@rot('x', tilt)@rot('y', roll), rnd, k=k)
    def tor(s, m, c, R, r, k=None, yaw=0, tilt=0, roll=0):
        return s._put(TOR, m, s.T+s.R@(np.array(c, float)*s.sc), np.array((R, 0, 0), float)*s.sc, s.R@rot('z', yaw)@rot('x', tilt)@rot('y', roll), r, k=k)
    def cyl(s, m, c, r, hz, k=None, yaw=0, tilt=0, roll=0, rnd=0.2):
        return s._put(CYL, m, s.T+s.R@(np.array(c, float)*s.sc), np.array((r, r, hz), float)*s.sc, s.R@rot('z', yaw)@rot('x', tilt)@rot('y', roll), rnd, k=k)
    def limb(s, m, pts, r0, r1, k=None):
        n = len(pts)-1
        for i in range(n): s.cap(m, pts[i], pts[i+1], r0+(r1-r0)*i/n, r0+(r1-r0)*(i+1)/n, k)
        return s
    def arr(s): return np.array(s.p, np.float64).reshape(-1, NC)


@njit(cache=True, fastmath=True, inline='always')
def _one(P, i, x, y, z):
    t = P[i, 0]
    if t == 1:
        ax, ay, az = P[i, 5], P[i, 6], P[i, 7]; bx, by, bz = P[i, 8]-ax, P[i, 9]-ay, P[i, 10]-az
        px, py, pz = x-ax, y-ay, z-az; L = bx*bx+by*by+bz*bz+1e-9
        h = (px*bx+py*by+pz*bz)/L; h = 0. if h < 0 else 1. if h > 1 else h
        dx, dy, dz = px-h*bx, py-h*by, pz-h*bz
        return math.sqrt(dx*dx+dy*dy+dz*dz)-(P[i, 3]+(P[i, 4]-P[i, 3])*h)
    px, py, pz = x-P[i, 5], y-P[i, 6], z-P[i, 7]
    qx = P[i, 11]*px+P[i, 12]*py+P[i, 13]*pz; qy = P[i, 14]*px+P[i, 15]*py+P[i, 16]*pz; qz = P[i, 17]*px+P[i, 18]*py+P[i, 19]*pz
    a, b, c = P[i, 8], P[i, 9], P[i, 10]
    if t == 0:
        k0 = math.sqrt((qx/a)**2+(qy/b)**2+(qz/c)**2); k1 = math.sqrt((qx/(a*a))**2+(qy/(b*b))**2+(qz/(c*c))**2)+1e-9
        return k0*(k0-1)/k1
    r = P[i, 3]
    if t == 2:
        dx, dy, dz = abs(qx)-a+r, abs(qy)-b+r, abs(qz)-c+r
        m = max(dx, max(dy, dz)); dx, dy, dz = max(dx, 0.), max(dy, 0.), max(dz, 0.)
        return math.sqrt(dx*dx+dy*dy+dz*dz)+min(m, 0.)-r
    if t == 3:
        d = math.sqrt(qx*qx+qy*qy)-a
        return math.sqrt(d*d+qz*qz)-r
    d = math.sqrt(qx*qx+qy*qy)-a+r; e = abs(qz)-c+r
    m = max(d, e); d, e = max(d, 0.), max(e, 0.)
    return math.sqrt(d*d+e*e)+min(m, 0.)-r


@njit(cache=True, fastmath=True)
def dist(P, x, y, z):
    d = 1e9
    for i in range(P.shape[0]):
        e = _one(P, i, x, y, z); k = P[i, 1]
        if k > 0 and abs(d-e) < k:
            h = (k-abs(d-e))/k; d = min(d, e)-h*h*k*0.25
        elif e < d: d = e
    return d


@njit(cache=True, fastmath=True)
def which(P, x, y, z):
    d = 1e9; b = 0
    for i in range(P.shape[0]):
        e = _one(P, i, x, y, z)
        if e < d: d = e; b = i
    return b


@njit(cache=True, fastmath=True, parallel=False)
def march(P, w, h, ss, ax, ay, yaw, pitch, L, shade, far=400., persp=0.):
    """photographs P. returns per sub-sample: primitive (or -1), diffuse light, occlusion, shadow, depth, normal, point"""
    H, W = h*ss, w*ss
    pr = np.full((H, W), -1, np.int32); out = np.zeros((H, W, 10))
    sp, cp = math.sin(pitch), math.cos(pitch); cy, sy = math.cos(yaw), math.sin(yaw)
    # view ray (into the screen): from the south and above, looking north and down
    dx0, dy0, dz0 = 0., -cp, -sp
    ux, uy, uz = 0., -sp, cp                      # "up the screen"
    # everything is turned into model space instead of turning the model
    def_rx, def_ry = cy, sy
    lx, ly, lz = L[0]*cy+L[1]*sy, -L[0]*sy+L[1]*cy, L[2]
    for j in range(H):
        for i in range(W):
            sx = (i+.5)/ss-ax; sv = -((j+.5)/ss-ay)
            ox, oy, oz = sx+ux*sv-dx0*far*.5, uy*sv-dy0*far*.5, uz*sv-dz0*far*.5
            dx, dy, dz = dx0, dy0, dz0
            if persp > 0:
                dx += sx*persp; dy += uy*sv*persp; dz += uz*sv*persp; n = 1/math.sqrt(dx*dx+dy*dy+dz*dz); dx *= n; dy *= n; dz *= n
            ox, oy = ox*cy+oy*sy, -ox*sy+oy*cy; dx, dy = dx*cy+dy*sy, -dx*sy+dy*cy
            t = 0.; hit = False
            for _ in range(160):
                d = dist(P, ox+dx*t, oy+dy*t, oz+dz*t)
                if d < 0.02: hit = True; break
                t += d*0.9
                if t > far: break
            if not hit: continue
            x, y, z = ox+dx*t, oy+dy*t, oz+dz*t; e = 0.05
            nx = dist(P, x+e, y, z)-dist(P, x-e, y, z); ny = dist(P, x, y+e, z)-dist(P, x, y-e, z); nz = dist(P, x, y, z+e)-dist(P, x, y, z-e)
            n = 1/(math.sqrt(nx*nx+ny*ny+nz*nz)+1e-9); nx *= n; ny *= n; nz *= n
            pr[j, i] = which(P, x, y, z)
            ao = 0.
            for q in (1.0, 2.2, 4.0): ao += min(max(dist(P, x+nx*q, y+ny*q, z+nz*q)/q, 0.), 1.)
            s = 1.
            if shade:
                u = .6
                for _ in range(24):
                    d = dist(P, x+nx*.2+lx*u, y+ny*.2+ly*u, z+nz*.2+lz*u); s = min(s, 6*d/u); u += max(d, .4)
                    if s < 0.02 or u > 60: break
                s = max(s, 0.)
            o = out[j, i]; o[0] = nx*lx+ny*ly+nz*lz; o[1] = ao/3; o[2] = s; o[3] = t
            # normal back in world space, and the point (model space)
            o[4] = nx*cy-ny*sy; o[5] = nx*sy+ny*cy; o[6] = nz; o[7] = x; o[8] = y; o[9] = z
    return pr, out


LIGHT = np.array([-.52, .22, .82]); LIGHT = LIGHT/np.linalg.norm(LIGHT)
PITCH = math.radians(50)


def shoot(model, w, h, ax, ay, yaw=0, ss=4, pitch=PITCH, light=LIGHT, shade=True, persp=0., far=400.):
    P = model if isinstance(model, np.ndarray) else model.arr()
    return march(P, w, h, ss, float(ax), float(ay), math.radians(yaw), pitch, np.asarray(light, float), shade, far, persp)


class Mat:
    """how a stuff turns light into one of the sprite's colours. tones: index for dark, mid, light; t1, t2: where they
    change; pri: how strongly it claims a pixel; ov: its light part belongs to the second sprite layer"""
    def __init__(s, idx, t1=.42, t2=.74, pri=1., rgb=None, ov=0, spec=0., glow=0.): s.idx, s.t1, s.t2, s.pri, s.rgb, s.ov, s.spec, s.glow = idx, t1, t2, pri, rgb, ov, spec, glow


def pixels(pr, o, mats, P, w, h, ss, cover=.45, edge=2.2, outline=True, bias=0., amb=.30):
    """-> index picture (0 = clear, 1..3 first palette, 5..7 second palette). Colour 1 is the darkest: also the outline"""
    n = ss*ss
    A = pr.reshape(h, ss, w, ss).transpose(0, 2, 1, 3).reshape(h, w, n)
    O = o.reshape(h, ss, w, ss, 10).transpose(0, 2, 1, 3, 4).reshape(h, w, n, 10)
    img = np.zeros((h, w), np.uint8); D = np.full((h, w), 1e9); pm = P[:, 2].astype(int)
    for y in range(h):
        for x in range(w):
            hit = A[y, x] >= 0
            if hit.mean() < cover: continue
            mm = pm[A[y, x][hit]]; q = O[y, x][hit]; best = -1; bs = -1
            for m in np.unique(mm):
                s = (mm == m).sum()*mats[m].pri
                if s > bs: bs, best = s, m
            M = mats[best]; q = q[mm == best]
            v = (amb+(1-amb)*np.clip(q[:, 0], 0, 1)*(.35+.65*q[:, 2]))*(.45+.55*q[:, 1])+bias
            v = v.mean(); img[y, x] = M.idx[0] if v < M.t1 else M.idx[1] if v < M.t2 else M.idx[2]
            D[y, x] = O[y, x][hit][:, 3].min()
    if edge:                                       # a dark line where something stands in front of something else
        o2 = img.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            S = np.full_like(D, 1e9); I = np.zeros_like(img)
            S[max(0, -dy):h-max(0, dy), max(0, -dx):w-max(0, dx)] = D[max(0, dy):h+min(0, dy), max(0, dx):w+min(0, dx)]
            I[max(0, -dy):h-max(0, dy), max(0, -dx):w-max(0, dx)] = img[max(0, dy):h+min(0, dy), max(0, dx):w+min(0, dx)]
            o2[(img > 0) & (I > 0) & (D-S > edge) & (img < 5)] = 1
        img = o2
    if outline: img = ring(img)
    return img


def ring(img, c=1):
    s = np.pad(img, 1) > 0; near = s[:-2, 1:-1] | s[2:, 1:-1] | s[1:-1, :-2] | s[1:-1, 2:]
    out = img.copy(); out[(img == 0) & near] = c; return out
