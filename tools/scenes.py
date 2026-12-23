"""Title and story pictures: skies, cities, fire and fog painted in layers, with models photographed into them.
Everything is in screen pixels, 0..1 colour, linear; tone() makes the final picture."""
import math, sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from rt import Model, shoot, march
from bosses import M, grain, mix
S, C, PI = math.sin, math.cos, math.pi
SS = 3
c255 = lambda c: np.array(c, float)/255


class Pic:
    def __init__(s, w=160, h=96, seed=1):
        s.w, s.h = w, h; s.r = np.random.default_rng(seed); s.I = np.zeros((h*SS, w*SS, 3)); s.hit = np.zeros((h*SS, w*SS)); y, x = np.mgrid[0:h*SS, 0:w*SS]; s.x = (x+.5)/SS; s.y = (y+.5)/SS
    def lay(s, a, c):
        c = np.asarray(c, float); c = c/255 if c.max() > 1.5 else c; a = np.clip(a, 0, 1)[..., None]; s.I = s.I*(1-a)+c*a; return s
    def add(s, a, c): c = np.asarray(c, float); c = c/255 if c.max() > 1.5 else c; s.I = s.I+a[..., None]*c; return s
    def sky(s, stops):
        ys = [q[0] for q in stops]; cs = np.array([q[1] for q in stops], float)/255; s.I = np.stack([np.interp(s.y, ys, cs[:, i]) for i in range(3)], -1); return s
    def noise(s, sx, sy, seed=0, oct=4, dx=0.):
        """soft clouds, 0..1"""
        o = np.zeros_like(s.x); a = 1.; t = 0
        for k in range(oct):
            g = np.random.default_rng(seed*7+k).random((32, 32)); o += a*map_coordinates(g, [(s.y/sy*2**k+3) % 32, ((s.x+dx*s.y)/sx*2**k+5) % 32], order=1, mode='grid-wrap'); t += a; a *= .5
        return o/t
    def clouds(s, c, sx=60, sy=14, lo=.45, hi=.75, y0=-999, y1=999, k=1., seed=1, soft=14, dx=0.):
        n = np.clip((s.noise(sx, sy, seed, dx=dx)-lo)/(hi-lo), 0, 1); m = np.clip((s.y-y0)/soft, 0, 1)*np.clip((y1-s.y)/soft, 0, 1); return s.lay(n*m*k, c)
    def stars(s, n, y1, c=(255, 255, 255)):
        for _ in range(n): x, y, b = s.r.random()*s.w, s.r.random()*y1, s.r.random()**2; s.add(((abs(s.x-int(x)-.5) < .5) & (abs(s.y-int(y)-.5) < .5))*(.25+.75*b), c)
        return s
    def glow(s, x, y, r, c, k=1., sq=1.): d = np.hypot(s.x-x, (s.y-y)/sq); return s.add(k*np.exp(-(d/r)**2*2.2), c)
    def disc(s, x, y, r, c, a=1.): return s.lay(np.clip((r-np.hypot(s.x-x, s.y-y))*2+.5, 0, 1)*a, c)
    def poly(s, pts, c, a=1.):
        m = np.zeros_like(s.x, bool); n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i+1) % n]
            if y0 == y1: continue
            m ^= ((s.y >= min(y0, y1)) & (s.y < max(y0, y1))) & (s.x < x0+(s.y-y0)*(x1-x0)/(y1-y0))
        return s.lay(m*a, c)
    def rect(s, x0, y0, x1, y1, c, a=1.): return s.lay(((s.x >= x0) & (s.x < x1) & (s.y >= y0) & (s.y < y1))*a, c)
    def line(s, x0, y0, x1, y1, w, c, a=1., add=False, w1=None):
        dx, dy = x1-x0, y1-y0; L = dx*dx+dy*dy+1e-9; t = np.clip(((s.x-x0)*dx+(s.y-y0)*dy)/L, 0, 1); d = np.hypot(s.x-x0-t*dx, s.y-y0-t*dy); ww = w if w1 is None else w+(w1-w)*t; m = np.clip((ww/2-d)*2+.5, 0, 1)*a
        return s.add(m, c) if add else s.lay(m, c)
    def city(s, base, hmin, hmax, wmin, wmax, c, win=None, dens=.3, x0=0, x1=None, seed=1, rim=None, gap=.1, peak=None, cell=(3, 3), ant=.3):
        """a row of buildings down to `base`; win: colour of lit windows; peak: x where they are tallest"""
        r = np.random.default_rng(seed); x = x0-r.random()*6; x1 = x1 or s.w
        while x < x1:
            w = wmin+r.random()*(wmax-wmin); k = r.random(); k = k if peak is None else k*.35+.65*math.exp(-((x+w/2-peak)/(s.w*.28))**2); h = hmin+(hmax-hmin)*k; x_, w_, t = round(x), round(w), round(base-h)
            s.rect(x_, t, x_+w_, base, c)
            if r.random() < .4: s.rect(x_+w_*.25, t-3-r.random()*4, x_+w_*.7, t, c)
            if r.random() < ant: s.rect(x_+w_//2, t-8-r.random()*6, x_+w_//2+1, t, c)
            if rim is not None: s.rect(x_, t, x_+1, base, rim, .8); s.rect(x_, t, x_+w_, t+1, rim, .8)
            if win is not None:
                for yy in range(t+3, int(base)-2, cell[1]):
                    for xx in range(x_+2, x_+w_-2, cell[0]):
                        if r.random() < dens: s.rect(xx, yy, xx+1, yy+1, win, .55+.45*r.random())
            x += w*(1-gap+r.random()*2*gap)
        return s
    def smoke(s, x, y, w, h, c, k=.9, seed=1, lean=0., grow=2.2):
        t = np.clip((y-s.y)/h, 0, 1); cx = x+lean*(y-s.y)+S(1)*0; ww = w*(1+grow*t); n = s.noise(13, 13, seed, 4); d = np.abs(s.x-cx-(n-.5)*26*t)/ww; m = np.clip(1.25-d-(n-.35)*.9, 0, 1)*np.clip((y-s.y)/4+1, 0, 1)*(1-t**2.2); sh = np.clip(.45+(n-.4)*1.5+(cx-s.x)/ww*.35, 0, 1)
        c = np.asarray(c, float)/255; a = (m*k)[..., None]; s.I = s.I*(1-a)+(c*(.35+.95*sh[..., None]))*a; return s
    def fire(s, x, y, r, k=1., seed=1, core=(255, 246, 190), mid=(255, 150, 40), out=(190, 44, 18), sq=1.):
        """a burst: ragged, white in the middle"""
        n = s.noise(r*.55, r*.55, seed, 4); d = np.hypot(s.x-x, (s.y-y)/sq)/r+(n-.5)*1.25
        for q, c in ((1., out), (.72, mid), (.42, core)): s.lay(np.clip((q-d)*7, 0, 1)*k, c)
        return s.glow(x, y, r*2.1, (255, 120, 40), .45*k)
    def embers(s, n, c=(255, 170, 70), y0=0, y1=None, x0=0, x1=None):
        for _ in range(n): x, y = int(x0+s.r.random()*((x1 or s.w)-x0)), int(y0+s.r.random()*((y1 or s.h)-y0)); s.rect(x, y, x+1, y+1, c, .5+.5*s.r.random())
        return s
    def rain(s, n, c=(170, 210, 240), a=.5, L=5, lean=-.35):
        for _ in range(n): x, y = s.r.random()*s.w*1.1, s.r.random()*s.h; s.line(x, y, x+lean*L, y+L, .8, c, a)
        return s
    def fog(s, y0, y1, c, k=1., seed=5):
        n = s.noise(50, 9, seed, 3); m = np.clip((s.y-y0)/(y1-y0), 0, 1)*(.55+.9*(n-.2)); return s.lay(np.clip(m, 0, 1)*k, c)
    def mirror(s, y, k=.55, c=(20, 40, 60), wob=1.4):
        """still water below y"""
        yy = 2*y-s.y; xx = s.x+np.sin(s.y*2.3+s.noise(20, 2, 9)*9)*wob*(np.clip((s.y-y)/20, .2, 1.5)); q = np.stack([map_coordinates(s.I[..., i], [np.clip(yy*SS, 0, s.h*SS-1), np.clip(xx*SS, 0, s.w*SS-1)], order=1) for i in range(3)], -1)
        m = s.y >= y; s.I = np.where(m[..., None], q*k+np.array(c)/255*(1-k), s.I); return s
    def model(s, m, mats, ax, ay, yaw=0, pitch=10, key=(-.6, .5, .6), sun=(1.2, 1.1, 1.), amb=(.2, .22, .32), rim=(.2, .3, .5), rimdir=(.8, -.4, .3), far=500., persp=0., flat=None, keep=1.):
        """photographs a model into the picture; flat: only its outline, in that colour"""
        P = m.arr(); L = np.array(key, float); L /= np.linalg.norm(L); pr, o = shoot(P, s.w, s.h, ax, ay, yaw=yaw, ss=SS, pitch=math.radians(pitch), light=L, far=far, persp=persp); hit = pr >= 0
        if flat is not None: return s.lay(hit*1., flat)
        s.hit = np.maximum(s.hit, hit*keep); mid = P[:, 2].astype(int)[np.maximum(pr, 0)]; p_ = math.radians(pitch); V = np.array((0, C(p_), S(p_))); H = L+V; H /= np.linalg.norm(H); R = np.array(rimdir, float); R /= np.linalg.norm(R); out = s.I.copy()
        for i, x in mats.items():
            q = hit & (mid == i)
            if not q.any(): continue
            n = o[q][:, 4:7]; p = o[q][:, 7:10]; g = grain(p, x.scale)
            if x.bump: n = n-x.bump*2.*np.stack([grain(p+np.eye(3)[j]*.7, x.scale)-g for j in range(3)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True)
            nl = np.clip(n@L, 0, 1); nh = np.clip(n@H, 0, 1); sh = o[q][:, 2]; ao = o[q][:, 1][:, None]; back = np.clip(n@R, 0, 1)[:, None]**1.5
            d = (nl*(.15+.85*sh))[:, None]; c = x.rgb*(1-x.dirt*.5+x.dirt*g)[:, None]*(d*np.array(sun)*1.2+np.array(amb)*(.4+.6*ao)*(.6+.4*n[:, 2:3]))+x.spec*(nh**x.gloss*(.3+.7*sh))[:, None]*np.array(sun)+back*np.array(rim)*(.4+.6*ao)
            if x.glow: c = c+x.rgb*x.glow
            out[q] = c
        s.I = out; return s
    def cel(s, m, tones, ax, ay, yaw=0, pitch=4, key=(-.6, .5, .6), t=(.34, .66), line=(12, 8, 16), rimdir=None, rim=None, wd=1.1, inner=1.6):
        """the same, but each stuff has just three flat tones and there is a dark line round everything: for pictures where colours are scarce"""
        P = m.arr(); L = np.array(key, float); L /= np.linalg.norm(L); pr, o = shoot(P, s.w, s.h, ax, ay, yaw=yaw, ss=SS, pitch=math.radians(pitch), light=L, far=600.); hit = pr >= 0; mid = P[:, 2].astype(int)[np.maximum(pr, 0)]
        from scipy.ndimage import binary_dilation as dil, maximum_filter as mx
        n = int(round(wd*SS)); disk = np.hypot(*np.mgrid[-n:n+1, -n:n+1]) <= n; s.lay(dil(hit, disk)*1., line); v = np.clip(o[..., 0], 0, 1)*(.25+.75*o[..., 2])*.8+.2*o[..., 1]; pic = np.zeros_like(s.I)
        if rimdir is not None: R = np.array(rimdir, float); R /= np.linalg.norm(R); back = o[..., 4:7]@R
        for i, (a, b, c) in tones.items(): q = hit & (mid == i); pic[q] = np.where((v[q] < t[0])[:, None], np.array(a)/255, np.where((v[q] < t[1])[:, None], np.array(b)/255, np.array(c)/255))
        if rim is not None: pic[hit & (back > .72)] = np.array(rim)/255
        z = np.where(hit, o[..., 3], 1e3); e = hit & (mx(-z, 3) > -z+inner); e |= hit & (mx(mid, 3) != mid) & np.isin(mid, (VISOR, SKIN, HAIR)); pic[e] = np.array(line)/255
        s.hit = np.maximum(s.hit, hit*1.2); s.I = np.where(hit[..., None], pic, s.I); return s
    def bloom(s, k=.35, r=5, t=.75): b = np.clip(s.I-t, 0, 4); s.I = s.I+k*np.stack([gaussian_filter(b[..., i], r*SS) for i in range(3)], -1)*3; return s
    def done(s, gain=1., sat=1.12, con=.18):
        a = s.I.reshape(s.h, SS, s.w, SS, 3).mean((1, 3))*gain; a = np.clip(a, 0, 4); a = np.where(a > .8, .8+.2*np.tanh((a-.8)/.35), a); g = a.mean(-1, keepdims=True); a = g+(a-g)*sat; a = np.clip(a, 0, 1); a = np.clip(a+con*(a*a*(3-2*a)-a), 0, 1)
        return a, 1+3.5*s.hit.reshape(s.h//8, 8*SS, s.w//8, 8*SS).mean((1, 3)).ravel()          # and how much each tile's colours matter


# ---------------------------------------------------------------- people and things
ARM, PLATE, CLOTH, DARK, STEEL, SKIN, GLOW, HAIR, VISOR, GUN, STRAP = range(1, 12)
def suit(who):
    a = (74, 122, 66) if who == 'cole' else (56, 92, 168); p = (122, 170, 96) if who == 'cole' else (112, 160, 220)
    return {ARM: M(a, .35, dirt=.7, bump=.35, gloss=20), PLATE: M(p, .5, dirt=.6, bump=.25, gloss=24), CLOTH: M((40, 44, 52), .1, dirt=.6, bump=.5, scale=2), DARK: M((26, 28, 34), .4, dirt=.4, bump=.2), STEEL: M((120, 126, 142), .8, dirt=.5, bump=.2, gloss=34),
        SKIN: M((226, 164, 126), .2, dirt=.25, bump=.1), GLOW: M((255, 170, 60), .4, .8, dirt=.1, bump=0), HAIR: M((226, 178, 92), .5, dirt=.8, bump=.7, scale=2), VISOR: M((255, 150, 40), 1., .55, dirt=.2, bump=0, gloss=40), GUN: M((70, 74, 88), .8, dirt=.4, bump=.2, gloss=30), STRAP: M((86, 66, 44), .2, dirt=.6, bump=.3)}


def marine(who, sc=1., yaw=0, pose='stand', gun=True, helm=True, m=None, at=(0, 0, 0)):
    """a whole marine about 24 units tall, with more detail than the small ones in the game. Faces south"""
    c = who == 'cole'; m = m or Model(); m.push(at, yaw=yaw, sc=sc); b = 1. if c else .86; hip = 11.5
    st = 2.6 if pose != 'run' else 5.5
    for s in (1, -1):
        fy = (st if s > 0 else -st)*(.35 if pose == 'stand' else 1.); x = s*(2.3*b+(.5 if pose == 'stand' else 0)); kz = 6.4; ky = fy*.45+1.2
        m.cap(CLOTH, (s*1.7*b, 0, hip), (x, ky, kz), 2.1*b, 1.6*b, k=.5); m.cap(CLOTH, (x, ky, kz), (x, fy, 1.8), 1.7*b, 1.3*b, k=.5)
        m.box(PLATE, (x, ky-.0, kz+2.4), (1.75*b, 1.8*b, 1.7), .7, tilt=-8); m.ell(PLATE, (x, ky+1.1, kz), (1.35*b, 1., 1.5)); m.box(ARM, (x, fy+.4, 3.6), (1.45*b, 1.55*b, 2.1), .6); m.box(DARK, (x, fy+.8, .9), (1.5*b, 2.6*b, .95), .6)
    m.ell(CLOTH, (0, 0, hip+.6), (3.1*b, 2.2*b, 1.9)); m.box(STRAP, (0, .1, hip+1.6), (3.2*b, 2.3*b, .6), .3)
    for s in (-1.8, 0, 1.8): m.box(DARK, (s*b, 2.3*b, hip+1.4), (.7, .5, .9), .2)
    m.box(ARM, (0, 0, hip+5.2), (3.9*b, 2.5*b, 3.5), 1.5); m.box(PLATE, (1.75*b, 2.0*b, hip+6), (1.6*b, 1., 1.9), .5, tilt=8); m.box(PLATE, (-1.75*b, 2.0*b, hip+6), (1.6*b, 1., 1.9), .5, tilt=8); m.box(PLATE, (0, 2.1*b, hip+3), (2.2*b, .7, 1.), .4)
    m.box(DARK, (0, -3.2*b, hip+5.4), (2.9*b, 1.6, 3.2), .7); m.box(GLOW, (1.2, -4.8*b, hip+7), (.7, .4, .5), .2); m.box(GLOW, (2.9*b, 2.9*b, hip+7.2), (.35, .3, .35), .1)
    sh = hip+7.6
    for s in (1, -1): m.ell(PLATE, (s*5.1*b, 0, sh), (2.3*b, 2.5*b, 2.2)); m.ell(ARM, (s*5.3*b, 0, sh-1.6), (1.9*b, 2.1*b, 1.6))
    if gun:
        if pose == 'aim': g = (1.6, 6.5, hip+6.4); gt = -4
        elif pose == 'high': g = (4.6, 3.4, hip+7.5); gt = -78
        else: g = (.4, 4.2, hip+2.6); gt = 28
        m.push(g, tilt=gt, yaw=0 if pose == 'aim' else 38 if pose != 'high' else 0)
        m.box(GUN, (0, 0, 0), (.9, 4.6, 1.2), .3); m.cap(GUN, (0, 4, .4), (0, 9.4, .4), .75); m.cap(STEEL, (0, 8, .4), (0, 10, .4), .95); m.box(DARK, (0, .4, -1.9), (.6, 1., 1.7), .2); m.box(DARK, (0, -5.4, -.4), (.7, 2., 1.1), .3); m.box(DARK, (0, 0, 1.6), (.5, 1.8, .5), .2); m.box(GLOW, (0, 1.9, 1.7), (.3, .3, .3), .1)
        m.pop(); R = m.T
        q = {'aim': ((1.9, 4.4, hip+5.2), (1.2, 9., hip+5.6)), 'high': ((4.4, 3.4, hip+4.6), (4.4, 3.2, hip+8)), 'stand': ((2.4, 3.2, hip+2.8), (-1.6, 6.2, hip+1.2)), 'run': ((2.4, 3.2, hip+2.8), (-1.6, 6.2, hip+1.2))}[pose]
    else: q = ((5.6*b, 1., hip-.6), (-5.6*b, 1., hip-.6))
    for s, hnd in ((1, q[0]), (-1, q[1])):
        a = np.array((s*5.3*b, .2, sh-1.2)); h = np.array(hnd, float); e = (a+h)/2+np.array((s*1.5, -.6, -1.6)); m.cap(CLOTH, tuple(a), tuple(e), 1.6*b, 1.4*b, k=.4); m.cap(ARM, tuple(e), tuple(h), 1.65*b, 1.25*b, k=.4); m.ell(DARK, tuple(h), 1.35*b)
    m.push((0, .4, sh+3.6)); m.cap(CLOTH, (0, 0, -3), (0, 0, 0), 1.5)
    if c or helm == 2:
        m.ell(ARM, (0, -.2, .9), (3.1, 3.4, 3.3)); m.ell(VISOR, (0, 1.2, .7), (2.7, 2.6, 1.45)); m.box(DARK, (0, 2.7, -1.6), (1.8, 1.1, 1.), .6); m.cyl(STEEL, (.9, 3.5, -1.7), .6, .5, tilt=90); m.cyl(STEEL, (-.9, 3.5, -1.7), .6, .5, tilt=90); m.box(PLATE, (0, -.4, 3.8), (.7, 2.6, .7), .3); m.cyl(STEEL, (3.1, -.2, .9), 1., .5, roll=90); m.cyl(STEEL, (-3.1, -.2, .9), 1., .5, roll=90); m.cap(DARK, (3.3, -.8, 1.5), (3.6, -1.4, 5.6), .22)
    else:                                                    # Mara: hood of hair, goggles pushed up, a breather
        m.ell(SKIN, (0, .8, .2), (2.35, 2.5, 2.9), k=.4); m.ell(HAIR, (0, -.6, 1.2), (2.95, 3., 2.9), k=.5); m.ell(HAIR, (0, 1.3, 2.6), (2.5, 1.9, 1.1), k=.5)
        for s in (1, -1): m.ell(HAIR, (s*2.35, .7, -.2), (.8, 1.2, 2.3), k=.5); m.ell(DARK, (s*.95, 2.95, .35), (.5, .4, .32)); m.box(HAIR, (s*.95, 3.05, 1.), (.62, .3, .18), .1)
        m.ell(SKIN, (0, 3.3, -.25), (.38, .5, .6), k=.3); m.box(STRAP, (0, 3., -1.6), (.8, .3, .2), .1); m.tor(DARK, (0, -.1, 2.2), 2.95, .4, tilt=14)
        for s in (1, -1): m.ell(VISOR, (s*1.15, 2.6, 3.), (1.0, .7, .75)); m.tor(STEEL, (s*1.15, 2.7, 3.), .95, .28, tilt=70)
        m.limb(HAIR, [(0, -3., 1.4), (0, -4.7, -.4), (0, -4.6, -4)], 1.5, .7)
    m.pop(); m.pop(); return m
