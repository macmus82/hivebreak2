"""Rooms are pictures: a height field with stuffs painted on it, lit by coloured lamps that cast shadows, seen from above
and a little from the south."""
import math
import numpy as np
from numba import njit, prange
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
K = .62            # how far one unit of height moves a point up the screen
SS = 3


def noise(h, w, scale, seed=0, octaves=4, fall=.5):
    r = np.random.default_rng(seed); out = np.zeros((h, w)); a = 1.; tot = 0
    for o in range(octaves):
        s = max(scale/2**o, 1.); gh, gw = int(h/s)+4, int(w/s)+4; g = r.random((gh, gw))
        y = np.arange(h)/s+1; x = np.arange(w)/s+1
        out += a*map_coordinates(g, np.meshgrid(y, x, indexing='ij'), order=3, mode='reflect'); tot += a; a *= fall
    return np.clip(out/tot, 0, 1)


def cells(h, w, scale, seed=0):
    """distance to the nearest and second nearest scattered point, and which one"""
    r = np.random.default_rng(seed); gh, gw = int(h/scale)+3, int(w/scale)+3; P = r.random((gh, gw, 2))
    y, x = np.mgrid[0:h, 0:w]/scale; iy, ix = y.astype(int), x.astype(int); d1 = np.full((h, w), 9.); d2 = d1.copy(); who = np.zeros((h, w), int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cy, cx = (iy+dy) % gh, (ix+dx) % gw; q = P[cy, cx]; d = np.hypot(y-(iy+dy+q[..., 0]), x-(ix+dx+q[..., 1]))
            n = d < d1; d2 = np.where(n, d1, np.minimum(d2, d)); who = np.where(n, cy*gw+cx, who); d1 = np.where(n, d, d1)
    return d1*scale, d2*scale, who


@njit(cache=True, fastmath=True)
def look(H, h, w, ss, zmax, k):
    """for every point of the picture: where its ray meets the ground"""
    Y = np.zeros((h, w), np.float64); Z = np.zeros((h, w), np.float64); Hh, Hw = H.shape; oy = (Hh-h)//2; ox = (Hw-w)//2
    for i in range(w):
        for j in range(h):
            z = zmax; st = .34
            while True:
                y = j+oy+z*k*ss; iy = int(y)
                if iy >= Hh: z -= st; continue
                hh = H[iy, i+ox] if iy >= 0 else 0.
                if hh >= z or z <= -12: break
                z -= st
            Y[j, i] = y; Z[j, i] = min(z, max(hh, -12.))
    return Y, Z


@njit(cache=True, fastmath=True)
def bilin(H, y, x):
    a, b = H.shape; y = min(max(y, 0.), a-1.001); x = min(max(x, 0.), b-1.001); i, j = int(y), int(x); u, v = y-i, x-j
    return (H[i, j]*(1-v)+H[i, j+1]*v)*(1-u)+(H[i+1, j]*(1-v)+H[i+1, j+1]*v)*u


@njit(cache=True, fastmath=True, parallel=False)
def light(H, Y, Z, NX, NY, NZ, ss, Ls, spec, soft):
    """Ls rows: x, y, z, r, g, b, reach, directional. returns diffuse rgb and shine"""
    h, w = Y.shape; out = np.zeros((2, h, w, 3)); shine = np.zeros((2, h, w, 3)); ox = (H.shape[1]-w)//2
    for j in range(h):
        for i in range(w):
            y, x, z = Y[j, i], float(i+ox), Z[j, i]+.4; nx, ny, nz = NX[j, i], NY[j, i], NZ[j, i]
            for l in range(Ls.shape[0]):
                gr = 0 if Ls[l, 7] > 0 else 1
                if Ls[l, 7] > 0: dx, dy, dz = Ls[l, 0], Ls[l, 1], Ls[l, 2]; dist = 60.; att = 1.
                else:
                    dx, dy, dz = Ls[l, 0]-x/ss, Ls[l, 1]-y/ss, Ls[l, 2]-z; dist = math.sqrt(dx*dx+dy*dy+dz*dz)
                    if dist > Ls[l, 6]: continue
                    q = dist/Ls[l, 6]; att = (1-q*q)**2; dx /= dist; dy /= dist; dz /= dist
                nl = nx*dx+ny*dy+nz*dz
                if nl <= 0: continue
                s = 1.; t = 1.2; n = 0
                while t < dist and n < 60:
                    hz = z+dz*t
                    if hz > 60: break
                    g = hz-bilin(H, y+dy*t*ss, x+dx*t*ss); s = min(s, .5+g*soft/t)
                    if s <= 0: break
                    t += max(.7, t*.09); n += 1
                if s <= 0: continue
                s = min(s, 1.); f = nl*att*s
                for c in range(3): out[gr, j, i, c] += f*Ls[l, 3+c]
                if spec[j, i] > 0:            # half way between the lamp and the eye
                    hx, hy, hzv = dx, dy+.53, dz+.85; q = math.sqrt(hx*hx+hy*hy+hzv*hzv); v = max((nx*hx+ny*hy+nz*hzv)/q, 0.)**24*att*s*spec[j, i]
                    for c in range(3): shine[gr, j, i, c] += v*Ls[l, 3+c]
    return out, shine


class Field:
    """a room under construction, in subsamples. Coordinates given to the drawing calls are screen pixels"""
    PAD = 40
    def __init__(s, w=256, h=224, seed=0, ss=SS):
        s.w, s.h, s.ss, s.seed = w, h, ss, seed; s.H = np.zeros(((h+2*s.PAD)*ss, (w+2*s.PAD)*ss)); s.RGB = np.zeros(s.H.shape+(3,)); s.G = np.zeros_like(s.RGB); s.S = np.zeros_like(s.H); s.L = np.zeros_like(s.H)          # L: where the moving liquid is
        y, x = np.mgrid[0:s.H.shape[0], 0:s.H.shape[1]]; s.y = (y+.5)/ss-s.PAD; s.x = (x+.5)/ss-s.PAD; s.lamps = []; s.amb = np.array((.2, .22, .3)); s.rng = np.random.default_rng(seed); s.n = 0
    def noise(s, scale, octaves=4, fall=.5): s.n += 1; return noise(*s.H.shape, scale*s.ss, s.seed*131+s.n, octaves, fall)
    def cells(s, scale): s.n += 1; a, b, c = cells(*s.H.shape, scale*s.ss, s.seed*131+s.n); return a/s.ss, b/s.ss, c
    def paint(s, mask, rgb=None, h=None, add=None, spec=None, glow=None, top=False):
        """mask 0..1. h: set the height; add: raise by; top: only where that is higher than what is there"""
        m = np.clip(mask, 0, 1)
        if h is not None:
            if top: m = m*(h > s.H-1e-6)
            s.H = np.where(m > .5, h, s.H)
        if add is not None: s.H = s.H+add*m
        if rgb is not None: s.RGB += (np.asarray(rgb, float)/(255 if np.max(rgb) > 1.5 else 1)-s.RGB)*m[..., None]
        if spec is not None: s.S += (spec-s.S)*m
        if glow is not None: s.G += (np.asarray(glow, float)/255-s.G)*m[..., None]
        elif rgb is not None: s.G *= (1-m)[..., None]
    def rect(s, x0, y0, x1, y1, soft=.35): return np.clip(np.minimum(np.minimum(s.x-x0, x1-s.x), np.minimum(s.y-y0, y1-s.y))/soft+.5, 0, 1)
    def disc(s, x, y, r, soft=.35): return np.clip((r-np.hypot(s.x-x, s.y-y))/soft+.5, 0, 1)
    def seg(s, ax, ay, bx, by):
        dx, dy = bx-ax, by-ay; t = np.clip(((s.x-ax)*dx+(s.y-ay)*dy)/(dx*dx+dy*dy+1e-9), 0, 1); return np.hypot(s.x-ax-t*dx, s.y-ay-t*dy), t
    def lamp(s, x, y, z, rgb, reach, power=1.): s.lamps.append((x+s.PAD, y+s.PAD, z, *(np.array(rgb)/255*power), reach, 0.))
    def sun(s, d, rgb, power=1.): d = np.array(d, float); d /= np.linalg.norm(d); s.lamps.append((*d, *(np.array(rgb)/255*power), 0., 1.))
    def render(s, zmax=46, soft=9., ao=1.):
        ss = s.ss; hh, ww = s.h*ss, s.w*ss; Y, Z = look(s.H, hh, ww, ss, float(zmax), K); X = np.broadcast_to(np.arange(ww)+s.PAD*ss, Y.shape).astype(float)
        gy, gx = np.gradient(s.H*1., 1/ss); gx = gx.clip(-6, 6); gy = gy.clip(-6, 6); at = lambda A, o=1: map_coordinates(A, (Y, X), order=o, mode='nearest')
        nx, ny = -at(gx), -at(gy); side = (np.abs(at(s.H, 0)-Z) > 1.2)          # on an upright face: it looks south
        nx = np.where(side, 0, nx); ny = np.where(side, 1., ny); nz = np.where(side, .12, 1.); n = np.sqrt(nx*nx+ny*ny+nz*nz); nx, ny, nz = nx/n, ny/n, nz/n
        rgb = np.stack([at(s.RGB[..., c], 1) for c in range(3)], -1); spec = at(s.S); glow = np.stack([at(s.G[..., c]) for c in range(3)], -1)
        occ = np.zeros_like(s.H)
        for r in (2, 5, 11): occ += np.clip((gaussian_filter(s.H, r*ss/2)-s.H)/(r*1.1), 0, 1)
        o = np.clip(1-ao*at(occ)*.75, .12, 1); o = np.where(side, np.clip(.45+(Z/18), .3, 1)*np.clip(o, .5, 1), o)
        d, sh = light(s.H, Y, Z, nx, ny, nz, ss, np.array(s.lamps or [(0,)*8], float), spec, soft)
        sm = lambda A: A.reshape(s.h, ss, s.w, ss, -1).mean((1, 3))
        a = (.65+.35*nz)[..., None]*o[..., None]
        s.part = [sm((rgb*d[0]+sh[0])*o[..., None]), sm((rgb*d[1]+sh[1])*o[..., None]), sm(rgb*a), sm(glow), sm(Z)]; s.liq = sm(np.where(side, 0., at(s.L)) > .5)[..., 0]*1.
        return s.mix()
    def mix(s, sun=1., lamp=1., amb=1., glow=1., tint=(0, 0, 0)):
        """the same room in another light"""
        p = s.part; return p[0]*np.asarray(sun)+p[1]*np.asarray(lamp)+p[2]*(s.amb*np.asarray(amb)+np.asarray(tint))+p[3]*glow


def tone(img, gain=1., sat=1.12, sharp=.55):
    """film curve, a little more colour, crisp edges -> 0..1"""
    v = np.clip(img*gain, 0, None); v = v*(1+v*.18)/(1+v*.62); g = v.mean(-1, keepdims=True); v = np.clip(g+(v-g)*sat, 0, 1)**(1/1.5)
    if sharp: v = v+sharp*(v-np.stack([gaussian_filter(v[..., c], .9) for c in range(3)], -1))
    return np.clip(v, 0, 1)
