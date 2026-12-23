"""The giants. Each is a model that takes a pose, a film (the list of poses the game can show) and the places where it can be hit.
They live on the background: every picture is the giant standing on its arena's floor, with its shadow."""
import math, sys
import numpy as np
from rt import Model, shoot, rot
S, C, PI = math.sin, math.cos, math.pi
from scipy.ndimage import map_coordinates
class M:
    """a stuff in full colour: body, shine, own light; dirt: how blotchy; bump: how rough; vein: colour that shows in its cracks"""
    def __init__(s, rgb, spec=.3, glow=0., rim=.16, gloss=18, dirt=.8, bump=.5, scale=5., vein=None, crack=.0): s.rgb = np.array(rgb)/255; s.spec, s.glow, s.rim, s.gloss, s.dirt, s.bump, s.scale, s.vein, s.crack = spec, glow, rim, gloss, dirt, bump, scale, None if vein is None else np.array(vein)/255, crack
_L = np.random.default_rng(11).random((24, 24, 24))
def grain(p, sc): return (map_coordinates(_L, (p/sc).T % 24, order=1, mode='grid-wrap')*.62+map_coordinates(_L, (p*2.1/sc+7).T % 24, order=1, mode='grid-wrap')*.38)
GROUND = 0
def mix(a, b, k): return a+(b-a)*k
def pt(a, b, k): return tuple(mix(np.array(a, float), np.array(b, float), k))

def photo(m, mats, w, h, ax, ay, floor, ss=3, sun=(1., .97, 1.08), amb=(.30, .32, .46), key=(-.52, .30, .80)):
    """-> picture 0..1 before the film curve. floor: h x w x 3, seen where nothing stands, darkened by the shadow"""
    P0 = np.array([[2, 0, GROUND, 0, 0, 0, 0, -30., 400, 400, 30., *np.eye(3).ravel()]]); P = np.vstack([P0, m.arr()]); L = np.array(key, float); L /= np.linalg.norm(L)
    pr, o = shoot(P, w, h, ax, ay, ss=ss, light=L); mid = P[:, 2].astype(int)[np.maximum(pr, 0)]; nl = np.clip(o[..., 0], 0, 1); ao = o[..., 1]; sh = o[..., 2]; N = o[..., 4:7]; V = np.array((0, C(math.radians(50)), S(math.radians(50))))
    H = L+V; H /= np.linalg.norm(H); nh = np.clip(N@H, 0, 1); nv = np.clip(N@V, 0, 1); fl = np.repeat(np.repeat(floor, ss, 0), ss, 1); out = np.zeros(fl.shape)
    g = (pr >= 0) & (mid == GROUND) | (pr < 0); k = np.where(pr < 0, 1., (.34+.66*sh)*(.25+.75*np.clip(ao*1.15, 0, 1))); W_, H_ = w*ss, h*ss; X_ = np.minimum(np.arange(W_), W_-1-np.arange(W_)); Y_ = np.minimum(np.arange(H_), H_-1-np.arange(H_)); k = 1-(1-k)*np.clip(np.minimum(X_[None], Y_[:, None])/(13.*ss), 0, 1); out[g] = (fl*k[..., None])[g]
    for i, x in mats.items():
        q = (pr >= 0) & (mid == i)
        if not q.any(): continue
        n = N[q]; p = o[q][:, 7:10]; g0 = grain(p, x.scale)
        if x.bump: e = .7; n = n-x.bump*2.2*np.stack([grain(p+np.eye(3)[j]*e, x.scale)-g0 for j in range(3)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True)
        N[q] = n; nl[q] = np.clip(n@L, 0, 1); nh[q] = np.clip(n@H, 0, 1)
        d = nl[q]*(.2+.8*sh[q]); a = (.35+.65*ao[q])[:, None]; back = np.clip(N[q]@np.array((.75, -.35, .45)), 0, 1)[:, None]
        c = x.rgb*(1-x.dirt*.5+x.dirt*1.0*g0)[:, None]*(d[:, None]*np.array(sun)*1.25+np.array(amb)*a*(.6+.4*N[q][:, 2:3])+back*np.array((.10, .16, .34))*a)*(.4+.6*a)+x.spec*(nh[q]**x.gloss*(.3+.7*sh[q]))[:, None]*np.array(sun)+x.rim*((1-nv[q])**3)[:, None]*np.array((.25, .32, .55))*a
        if x.crack: v = np.clip(1-np.abs(grain(p+40, x.scale*2.2)-.5)/x.crack, 0, 1)[:, None]; c = c*(1-v*.85)+(0 if x.vein is None else x.vein*v**2*1.3)
        hot = np.clip((nh[q]*.9+nv[q]*.5-.35), 0, 1)[:, None]; out[q] = c*(1-min(1, x.glow))+x.glow*(x.rgb*np.array((1., .55, .2))*(1-hot)+x.rgb*np.array((1.5, 1.75, 1.6))*hot)
    G_ = np.where(g, k, 0.).reshape(h, ss, w, ss).sum((1, 3)); n_ = g.reshape(h, ss, w, ss).sum((1, 3))          # how much light the bare ground gets, and where it is bare
    return out.reshape(h, ss, w, ss, 3).mean((1, 3)), np.where(n_ > ss*ss*.55, G_/np.maximum(n_, 1), -1.)

def spike(m, mat, a, b, r): m.cap(mat, a, b, r, r*.18)

# ------------------------------------------------------------ 1 THE HARROWER, a crab that wears the marines' own dropship
CHIT, CHIT2, HORN, FLSH, MAW, EYE, LEGM, HULL, STRP, GLAS, DARK, HRN2 = range(1, 13)
def harrower(ph=0., move='', L=(0, 0, 0), R=(0, 0, 0), openL=.35, openR=.35, maw=0., lift=0., lean=0., crack=0., sink=0., hull=1):
    """L, R: how far each claw is from its rest place; maw: 0 shut, 1 wide; lean: forward; crack: how far the thing in the hull swells"""
    m = Model(); m.sc = .88; b = 2.0*S(ph*4*PI) if move else 0; z = 19+lift+b-sink; yb = -6+lean; V = lambda *a: np.array(a, float)
    m.parts = [(0, yb+24, z-5, 9+maw*3), (3, yb-6, z+27, 11), (-28, yb-4, z+14, 16), (24, yb-4, z+14, 16)]
    m.k = 3; m.ell(CHIT, (0, yb, z), (38, 22, 9)); m.ell(CHIT, (0, yb+9, z+2), (28, 13, 8)); m.k = 0
    for i in range(-5, 6):                                                                            # a saw of thorns along the front edge
        a = i*.29; x, y = 38*S(a), 22*C(a); n = 9+(i*i*7 % 5); spike(m, HORN if i % 2 else HRN2, (x*.9, yb+y*.86, z+1), (x*.9+S(a)*n*1.1, yb+y*.86+C(a)*n*.55, z+4+n*.35), 3.4)
    for s in (1, -1): m.ell(CHIT2, (s*19, yb+13, z+8), (13, 8, 4), yaw=-s*26, roll=s*10)
    if hull:                                                                                          # the wreck on its back, lying across
        m.push((0, yb-8, z+16), yaw=-7, roll=5+b*.8); m.k = 1.2
        m.cap(HULL, (-30, 0, 0), (27, 0, 0), 14.5, 12.5); m.ell(HULL, (-42, 1, -2), (13, 11.5, 10.5)); m.k = 0
        for x in (-22, -9, 16, 26): m.tor(DARK, (x, 0, 0), 13.6-(x+22)*.03, .9, roll=90)
        m.box(STRP, (-16, 5.5, 13.2), (5, 6, 1.0), .3, tilt=-24); m.box(STRP, (21, 5, 12.2), (3.6, 6, 1.0), .3, tilt=-24)
        m.ell(GLAS, (-46, 6.5, 4), (7, 5.5, 4.5), yaw=20); m.box(HULL, (-46, 7, 4.6), (.7, 6, 5), .2, yaw=20)
        m.box(HULL, (30, -5, 17), (8, 1.4, 12), .4, roll=16); m.box(STRP, (33.5, -4.6, 25), (5, 1.6, 3), .3, roll=16)       # tail fin
        m.box(HULL, (-14, 15, -3), (13, 6, 1.4), .3, tilt=24, roll=-8)                                                     # a torn wing hangs over the front
        m.cyl(DARK, (40, 0, -1), 10, 5, roll=90); m.ell(MAW, (44.5, 0, -1), (2.5, 7, 7))
        m.ell(DARK, (3, 3, 9.5), (12, 9, 6.5)); sw = 1+crack*.45                                                          # the hole, and what grows in it
        for x, y, zz, r in ((0, 4, 12, 6.2), (8, 3, 11.5, 4.6), (4, -2, 14, 5), (-6, 1, 12, 3.8)): m.ell(MAW if crack > .25 else FLSH, (x, y, zz), (r*sw, r*sw*.9, r*sw*.9))
        for k in range(5): a = k*1.25+.4; spike(m, HULL, (3+12*C(a), 3+8*S(a), 10), (3+17*C(a), 3+11*S(a), 18), 2.4)
        m.pop()
    else:
        for x, y, zz, r in ((0, -6, 9, 11), (14, -8, 7, 8), (-13, -8, 7, 8.5), (4, -15, 8, 8)): m.ell(MAW if crack > .25 else FLSH, (x, yb+y, z+zz), (r, r*.9, r*.8*(1+crack*.3)))
    m.k = 1.5; m.ell(FLSH, (0, yb+20, z-6), (15, 9, 7)); m.k = 0; j = maw*7                             # the face
    m.ell(MAW, (0, yb+26, z-8), (5+maw*6, 4+maw*2, 1.4+maw*6.5))
    for s in (1, -1):
        m.limb(HRN2, [(s*(12+j*.6), yb+22, z-3), (s*(14+j), yb+31, z-8-j*.4), (s*(4+j), yb+36, z-13-j*.6)], 3.6, 1.0)
        for k in range(3): spike(m, HORN, (s*(1.8+k*3.6), yb+26, z-4+maw*3), (s*(1.6+k*3.4), yb+30+maw, z-9.5+maw*2.4), 1.5)
        for x, y, zz, r in ((5, 26, .5, 2.1), (10, 24.5, 2.6, 1.8), (15, 22, 4.5, 1.5)): m.ell(EYE, (s*x, yb+y, z+zz), r)
        m.cap(CHIT2, (s*2, yb+27, z+3), (s*19, yb+20, z+9), 2.4, 3.2)                                   # angry brows
    for s, D, op in ((-1, L, openL), (1, R, openR)):                                                  # left: a crusher; right: a scythe
        sh_ = V(s*32, yb+9, z-2); w = V(s*49., 23., 13.)+V(*D); e = (sh_+w)/2+V(s*11, -4, 13)
        m.parts.append((*w, 15 if s < 0 else 12))
        m.k = 1.; m.cap(LEGM, sh_, e, 6, 5); m.cap(CHIT, e, w+V(0, -7, 3), 5.4, 7.); m.k = 0; spike(m, HORN, e, e+V(s*7, -4, 11), 3.6)
        if s < 0:
            m.k = 2; m.ell(CHIT, w, (14, 15, 10), yaw=12); m.ell(CHIT, w+V(-5, 6, 2), (9, 9, 8)); m.k = 0; m.ell(CHIT2, w+V(-3, -3, 6), (9, 9, 5), yaw=14)
            a = .22+op*.8; o = w+V(-7, 9, 0); i_ = w+V(7, 9, -1)
            m.limb(HRN2, [o, o+V(-(4+7*a), 11, -1), o+V(4-5*a, 24, -4)], 7, 1.4); m.limb(HRN2, [i_, i_+V(3+7*a, 8, -1), i_+V(-1+6*a, 19, -4)], 5.4, 1.2)
            for k in range(3): spike(m, HORN, w+V(-10-k*1.5, -6+k*6, 5-k), w+V(-20-k, -10+k*6, 9-k*2), 2.8)
        else:
            m.k = 1.5; m.ell(CHIT, w, (9, 10, 8), yaw=-12); m.k = 0; m.ell(CHIT2, w+V(2, -2, 5), (7, 7, 4)); t = op*10
            m.limb(HRN2, [w+V(0, 4, 0), w+V(9+t*.6, 13, 3), w+V(9+t, 24, 0), w+V(2+t*.7, 35, -7)], 6, .9); m.limb(HORN, [w+V(-5, 5, 0), w+V(-9-t*.3, 11, -2), w+V(-6, 17, -5)], 3.2, .9)
            for k in range(2): spike(m, HORN, w+V(7, -5+k*6, 5), w+V(17-k*2, -9+k*7, 9), 2.6)
    for s in (1, -1):                                                                                  # three pairs of legs
        for i, (y, w, ln) in enumerate(((7, 59, 1.), (-7, 66, 1.05), (-20, 58, 1.))):
            a = ph*2*PI+i*2*PI/3+(PI if s < 0 else 0); k = S(a); up = max(0, C(a))*7 if move else 0; dx = k*8 if move == 'x' else 0; dy = k*7 if move == 'y' else 0
            hip = V(s*28, yb+y*.8, z-3); knee = V(s*48+dx*.6, yb+y*1.1+dy*.6, z+14-abs(sink)*.3+up*.6); foot = V(s*w+dx, -4+y*1.25+dy, 1.0+up)
            m.cap(LEGM, hip, knee, 5.4, 3.6); m.cap(CHIT, (hip+knee)/2+V(0, 0, 1), knee+V(0, 0, 1), 4.4, 4.2); m.cap(HRN2, knee, foot, 3.8, .9); spike(m, HORN, knee, knee+V(s*7, -2, 8), 2.8)
    return m
HMAT = {CHIT: M((74, 11, 15), .22, dirt=1.2, bump=1., scale=5, rim=.05, vein=(255, 92, 18), crack=.03), CHIT2: M((116, 22, 18), .3, dirt=1.1, bump=.8, rim=.05), HORN: M((214, 172, 92), .3, dirt=.9, bump=.4, scale=4, rim=.05), HRN2: M((150, 98, 52), .35, dirt=1.3, bump=.6, scale=5, rim=.05),
    FLSH: M((122, 30, 46), .8, dirt=1., bump=.8, scale=3), MAW: M((255, 140, 30), 0, 1.), EYE: M((255, 226, 90), 0, 1.), LEGM: M((38, 10, 16), .25, dirt=1., bump=.8, rim=.05), HULL: M((148, 156, 172), .5, 0, .1, 30, dirt=.9, bump=.25, scale=7), STRP: M((214, 84, 30), .4, dirt=.9, bump=.2), GLAS: M((40, 92, 120), 1.2, .1, .4, 40, dirt=.2, bump=0), DARK: M((26, 24, 32), .2, dirt=.6)}
def film_harrower():
    F = []; add = lambda name, x=0, y=0, **k: F.append((name, x, y, k))
    for i in range(8): add('side', i*4 % 16, 0, ph=i/8, move='x')
    for i in range(8): add('fwd', 0, i*4 % 16, ph=i/8, move='y')
    for i in range(4): add('idle', 0, 0, lift=1.6*S(i*PI/2), maw=.08+.08*S(i*PI/2), openL=.35+.1*S(i*PI/2), openR=.35-.1*S(i*PI/2))
    for n, s in (('slamL', 0), ('slamR', 1)):
        for d, op, lean, lf in (((2, -10, 20), .6, -4, 3), ((4, -14, 40), 1., -8, 6), ((-8, 12, 18), .9, 4, 1), ((-12, 22, -7), .1, 9, -4), ((-12, 22, -8), .05, 9, -5), ((-6, 8, 6), .3, 3, 0)):
            q = tuple(np.array(d)*np.array((-1 if s == 0 else 1, 1, 1))*1.) if 1 else d; r = (0, -5, 3)
            add(n, 0, 0, **({'L': q, 'openL': op, 'R': r} if s == 0 else {'R': q, 'openR': op, 'L': r}), lean=lean, lift=lf)
    for mw, lf, cr in ((.35, 3, .3), (.7, 5, .6), (1., 6, 1.), (1., 4, 1.)): add('spit', 0, 0, maw=mw, lift=lf, crack=cr, L=(6, -4, 4), R=(-6, -4, 4), openL=.8, openR=.8, lean=-2)
    for i in range(3): add('stun', 0, 0, maw=.9+.1*S(i*2), sink=9+S(i*2.1), crack=1., L=(4, 6, -8), R=(-4, 6, -8), openL=.1, openR=.1, lean=4)
    for i, (sk, mw, cr) in enumerate(((4, 1., 1.), (8, .8, 1.2), (13, .9, 1.4), (17, .5, 1.), (19, .3, .6))): add('die', 0, 0, sink=sk, maw=mw, crack=cr, L=(6+i*2, 6+i*2, -5-i), R=(-6-i*2, 6+i*2, -5-i), openL=.9-.2*i, openR=.9-.2*i, lean=2+i)
    return F
#           model, stuffs, film, canvas in tiles (w, h), where the middle of the giant is in it (pixels), its arena
BOSS = {'harrower': (harrower, HMAT, film_harrower, (20, 15), (72, 60), 'boss1')}
def others():
    import giants as G
    BOSS.update(undertow=(G.undertow, G.UMAT, G.film_undertow, (18, 15), (72, 80), 'boss2'), chaser=(G.chaser, G.CMAT, G.film_chaser, (20, 14), (80, 80), 'boss3'), matron=(G.matron, G.MMAT, G.film_matron, (16, 15), (64, 82), 'boss4'), bloom=(G.bloom, G.BMAT, G.film_bloom, (18, 15), (72, 70), 'boss5'),
        smelter=(G.smelter, G.SMAT, G.film_smelter, (18, 15), (72, 88), 'boss6'), walker=(G.walker, G.WMAT, G.film_walker, (16, 15), (64, 90), 'boss7'), climber=(G.climber, G.LMAT, G.film_climber, (20, 14), (80, 74), 'boss8'),
        caller=(G.caller, G.KMAT, G.film_caller, (18, 15), (72, 88), 'boss9'), voice=(G.voice, G.VMAT, G.film_voice, (18, 15), (72, 88), 'boss10'))
def frame(name, i, floor, ss=3):
    """floor: 16 x 16 x 3, repeated. -> canvas picture (linear), places to hit (x, y, reach)"""
    if name not in BOSS: others()
    fn, mt, fl, (w, h), (ax, ay), _ = BOSS[name]; _, x, y, k = fl()[i]; f = np.tile(floor, (h//2+1, w//2+1, 1))[:h*8, :w*8]
    if k is None: return f, [], np.ones(f.shape[:2])
    m = fn(**k)
    pic, gr = photo(m, mt, w*8, h*8, ax+x, ay+y, f, ss); return pic, [(round(ax+x+a*m.sc), round(ay+y+b*m.sc*.766-c*m.sc*.643), round(r*m.sc)) for a, b, c, r in m.parts], gr
if __name__ == '__main__':
    others()
    from PIL import Image; from field import tone; from multiprocessing import Pool
    import time; n = sys.argv[2]; F = BOSS[n][2](); sel = [int(a) for a in sys.argv[3:]] or range(len(F)); t = time.time(); fl = np.full((16, 16, 3), (.10, .10, .15)); fl[0] *= .8; fl[:, 0] *= .8
    with Pool(6) as p: L = p.starmap(frame, [(n, i, fl) for i in sel])
    out = []
    for a, P, _ in L:
        a = tone(a, 1.25)
        for x, y, r in P if '-p' in sys.argv else []: a[max(y-r, 0):y+r, [max(x-r, 0), x+r-1]] = (1, 1, 0); a[[max(y-r, 0), min(y+r-1, len(a)-1)], max(x-r, 0):x+r] = (1, 1, 0)
        out.append(a)
    L = out; c = min(4, len(L)); L += [L[0]*0]*(-len(L) % c); a = np.vstack([np.hstack(L[i:i+c]) for i in range(0, len(L), c)]); im = Image.fromarray((a*255).astype(np.uint8)); z = 3 if len(L) < 5 else 2; im.resize((im.width*z, im.height*z), 0).save(sys.argv[1]); print(len(F), 'pictures', round(time.time()-t, 1), 's')
