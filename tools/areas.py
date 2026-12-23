"""The look of areas 2 to 9, and their landmarks. Each painter gets a Room and fills its height field with stuffs and lamps."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter
C = 16


# ---------------------------------------------------------------- pieces many use
def hashy(i, j, s=1): return ((np.sin(i*127.1+j*311.7+s*74.7)*43758.5453) % 1+1) % 1
def flat(r, col, vary=.2, bump=.5, big=46, spec=0.):
    f = r.f; n1 = f.noise(big, 4); n2 = f.noise(5, 3); f.RGB[:] = np.array(col)/255*(1-vary/2+vary*n1+vary*.5*(n2-.5))[..., None]; f.H[:] = n2*bump; f.S[:] = spec; return n1, n2
def plates(r, col, w=16, h=16, vary=.14, gap=.55, depth=.8, spec=.25, off=0, rivet=True, seam=(.45, .45, .5)):
    """a floor of metal or stone slabs"""
    f = r.f; j = np.floor(f.y/h).astype(int); x = f.x+(j % 2)*off; i = np.floor(x/w).astype(int); u, v = x-i*w, f.y-j*h; t = hashy(i, j, r.seed)
    f.RGB[:] = np.array(col)/255*(1-vary/2+vary*t)[..., None]; e = np.minimum(np.minimum(u, w-u), np.minimum(v, h-v)); m = np.clip((gap-e)/.4+.5, 0, 1); f.H[:] = 1; f.H -= m*depth; f.RGB *= 1-m[..., None]*(1-np.array(seam)); f.S[:] = spec*(1-m)
    if rivet: q = np.hypot(np.minimum(u, w-u)-2.6, np.minimum(v, h-v)-2.6) < .8; f.paint(q, np.array(col)*1.25, add=.5)
    return t, e
def wear(r, col, amount=.5, scale=14, add=0.):
    f = r.f; n = f.noise(scale, 4); m = np.clip((n-(1-amount))*7, 0, 1); f.paint(m*.8, col, add=add); return m
def crisp(r, ch): f = r.f; pad = f.PAD*f.ss; g = np.isin(r.g, list(ch)).astype(float); return np.pad(np.kron(g, np.ones((C*f.ss, C*f.ss))), pad, mode='edge') > .5
def edge_in(r, m):
    """how far inside the shape, in pixels (up to about 8)"""
    from scipy.ndimage import distance_transform_edt as E
    return E(m)/r.f.ss
def walls(r, col, h=22, lip=2.2, lipcol=None, ribs=0, ribcol=None, spec=.3, ch='#', vary=.12):
    """upright walls with a raised rim; ribs: ridges every so many pixels"""
    f = r.f; m = crisp(r, ch); d = edge_in(r, m); n = f.noise(18, 3); f.H = np.where(m, h, f.H); f.G[m] = 0; f.paint(m, np.array(col), spec=spec); f.RGB[m] *= (1-vary/2+vary*n[m])[:, None]
    f.paint(m & (d > lip+.6), np.array(col)*.62, add=-2.2)
    if lipcol is not None: f.paint(m & (d < lip), lipcol, spec=spec)
    if ribs: q = m & (d > lip+.6) & ((((f.x+f.y*0) % ribs) < 1.6) | ((f.y % ribs) < 1.6)); f.paint(q, ribcol or np.array(col)*.9, add=1.6)
    return m, d
def pipe(r, x0, y0, x1, y1, rad, col, base=0, bands=12):
    f = r.f; d, t = f.seg(x0, y0, x1, y1); L = math.hypot(x1-x0, y1-y0); m = d < rad; hh = base+rad+np.sqrt(np.clip(rad*rad-d*d, 0, None)); f.H = np.where(m, np.maximum(hh, f.H), f.H); f.paint(m, col, spec=.6)
    if bands: f.paint(m & (np.abs((t*L+3) % bands-bands/2) < .9), np.array(col)*.55, add=.4)
def box(r, x0, y0, x1, y1, h, col, top=None, spec=.3, rim=1.2):
    f = r.f; m = f.rect(x0, y0, x1, y1) > .5; f.G[m] = 0; f.H = np.where(m, h, f.H); f.paint(m, col, spec=spec); i = f.rect(x0+rim, y0+rim, x1-rim, y1-rim) > .5
    if top is not None: f.paint(i, top, add=-.6)
    return m
def lampost(r, x, y, col, reach=70, power=1.3, h=19, body=(96, 100, 112)):
    f = r.f; f.paint(f.disc(x, y, 3.4), body, h=h, spec=.5); f.paint(f.disc(x, y, 2.1), (40, 40, 40), glow=col); f.lamp(x, y+6, h+5, col, reach, power)
def pool(r, ch='w', depth=5, rim=None, rimw=2.6, rimh=1.6, rough=0.):
    """a sunken place for the moving liquid (see gen_rooms.liquid)"""
    f = r.f; m = (r.mask(ch, rough=rough, scale=9) > .5); d = edge_in(r, m); o = edge_in(r, ~m)
    if rim is not None: f.paint((~m) & (o < rimw), rim, h=1+rimh, spec=.3)
    f.H = np.where(m, -depth, f.H); f.G[m] = 0; f.RGB[m] = .03; f.L = np.where(m, 1., f.L); return m, d
def stripes(r, m, a=(214, 168, 44), b=(40, 40, 46), w=6): f = r.f; f.paint(m, b); f.paint(m & (((f.x+f.y) % w) < w/2), a)
def cable(r, pts, col=(26, 26, 32), rad=1.2):
    f = r.f
    for (a, b), (c, d) in zip(pts, pts[1:]): q, t = f.seg(a, b, c, d); f.paint(q < rad, col, add=1.4, spec=.4)
def blob(r, x, y, rad, h, col, spec=.5, sq=1.):
    f = r.f; d = np.hypot(f.x-x, (f.y-y)*sq)/rad; m = d < 1; hh = h*np.sqrt(np.clip(1-d*d, 0, 1)); f.H = np.where(m, np.maximum(f.H, hh), f.H); f.paint(m, col, spec=spec); return m, d
def arc_floor(r, ch='~', col=(110, 200, 255)):
    """live wires: a scorched plate with sparks over it"""
    f = r.f; n = f.noise(3, 2); ny = f.noise(7, 2)
    for x, y in r.at(ch):
        X, Y = x*C, y*C; m = f.rect(X+1, Y+1, X+15, Y+15) > .5; f.paint(m, (44, 46, 58), h=.6, spec=.3); f.paint(m & (((f.x-X) % 4) < 1.1), (120, 88, 60), add=.7)
        for k in range(3): q = np.abs(f.y-(Y+4+k*4)-(ny-.5)*9) < .75; f.G += (q & m)[..., None]*np.array(col)/255*1.5
        f.lamp(X+8, Y+8, 9, col, 40, .8)


# ---------------------------------------------------------------- 2: the docks
BOXCOL = [(196, 84, 48), (52, 116, 150), (70, 136, 84), (188, 152, 60), (150, 60, 72)]
def container(r, x0, y0, x1, y1, h, col, wide=True):
    f = r.f; m = box(r, x0, y0, x1, y1, h, col, spec=.35, rim=1.4); u = f.x if wide else f.y; i = f.rect(x0+1.6, y0+1.6, x1-1.6, y1-1.6) > .5; f.paint(i, np.array(col)*.8, add=-.8); f.paint(i & ((u % 4) < 1.7), np.array(col)*1.05, add=.9)
def docks(r):
    f = r.f; j = np.floor(f.y/7).astype(int); t = hashy(np.floor((f.x+hashy(j, 3)*50)/44), j, 2); n = f.noise(20, 4); g = f.noise(3, 2); v = f.y-j*7; f.RGB[:] = np.array((112, 88, 74))/255*(.62+.42*t+.2*n)[..., None]; f.H[:] = 1.2+g*.35
    m = (v < .8) | (np.abs((f.x+hashy(j, 3)*50) % 44) < .8); f.H -= m*1.1; f.RGB *= 1-.62*m[..., None]; f.S[:] = .15
    wet = np.clip((f.noise(30, 3)-.52)*8, 0, 1); f.RGB *= 1-.45*wet[..., None]; f.RGB += wet[..., None]*np.array((.03, .07, .09)); f.S += wet*.9; f.H -= wet*.25
    m, d = pool(r, 'w', 6, rim=(92, 92, 98)); o = edge_in(r, ~m); f.paint((~m) & (o < 2.6) & ((f.x+f.y) % 12 < 6), (196, 160, 60))
    walls(r, (70, 82, 96), 20, lipcol=(104, 118, 132)); w = crisp(r, '#')
    for x in range(0, 16, 2):                        # stacked containers along the walls
        for y in range(14):
            if all(0 <= y < 14 and x+k < 16 and r.g[y, x+k] == '#' for k in (0, 1)): c = BOXCOL[int(hashy(x, y, r.seed)*5) % 5]; container(r, x*C+.6, y*C+1, x*C+31.4, y*C+15.4, 17+6*(hashy(y, x, r.seed+3) > .5), c)
    for x, y in r.at('o'): container(r, x*C+.5, y*C+1.5, x*C+15.5, y*C+15, 15, BOXCOL[int(hashy(x//2, y, r.seed+9)*5) % 5])
    for x, y in r.at('='): blob(r, x*C+8, y*C+8, 6.5, 5, (150, 124, 84)); d = np.hypot(f.x-x*C-8, f.y-y*C-8); f.paint((d < 6.4) & (np.abs(d % 2.2-1.1) < .4), (96, 74, 48), add=-.8)
    arc_floor(r)
    for x, y in r.at('L'): lampost(r, x*C+8, y*C+8, (255, 176, 84), 92, 1.7)
    f.sun((.4, -.5, .7), (90, 150, 190), .55); f.amb = np.array((.12, .20, .27))
def crane(r, x, y, up=1):
    """yellow harbour crane: two legs and a long arm"""
    f = r.f; L = 40
    for k in (0, 26): box(r, x+k, y, x+k+8, y+10, 20, (150, 120, 40), (214, 168, 44))
    d, t = f.seg(x+17, y+4, x+17, y+4+up*L); m = (np.abs(f.x-x-17) < 5) & (np.minimum(y+4, y+4+up*L) < f.y) & (f.y < np.maximum(y+4, y+4+up*L)); f.H = np.where(m, 30, f.H); f.paint(m, (214, 168, 44), spec=.4); f.paint(m & (np.abs((f.y+f.x-x) % 8-4) < 1.2), (80, 64, 30), add=-1); f.paint(f.rect(x-2, y-6, x+36, y+6), (176, 136, 40), h=26, spec=.4)


# ---------------------------------------------------------------- 3: on the roof of the night train
def train(r):
    f = r.f; plates(r, (104, 112, 132), 32, 16, .10, .5, 1.0, .4, seam=(.4, .4, .46)); n = wear(r, (126, 86, 70), .42, 16); f.H += .6*((f.x % 8) < 1.2); f.RGB *= (.9+.16*((f.x % 8) < 1.2))[..., None]
    m, d = pool(r, 'w', 9, rim=(150, 156, 172), rimw=3.4, rimh=2.2)
    walls(r, (86, 92, 112), 18, lipcol=(130, 138, 160), ribs=8)
    for x, y in r.at('#'):
        if (x+y*3+r.seed) % 4 == 0: X, Y = x*C, y*C; f.paint(f.disc(X+8, Y+8, 5.5), (50, 54, 66), add=1); d = np.hypot(f.x-X-8, f.y-Y-8); a = np.arctan2(f.y-Y-8, f.x-X-8); f.paint((d < 4.8) & (np.sin(a*4) > 0), (140, 146, 164), add=1.2)
    for x, y in r.at('o'):                          # air plants with a fan
        X, Y = x*C, y*C; box(r, X+1, Y+2, X+15, Y+15, 12, (122, 128, 148), (92, 98, 116)); d = np.hypot(f.x-X-8, f.y-Y-8.5); a = np.arctan2(f.y-Y-8.5, f.x-X-8); f.paint(d < 5, (28, 30, 38), add=-1.6); f.paint((d < 4.6) & (np.sin(a*3+x) > .1), (150, 156, 174), add=1.6)
    for x, y in r.at('='): X, Y = x*C, y*C; pipe(r, X, Y+8, X+16, Y+8, 3.4, (150, 104, 60), 0, 8)
    arc_floor(r, col=(150, 170, 255))
    for x, y in r.at('L'): lampost(r, x*C+8, y*C+8, (120, 255, 190), 80, 1.3, 12)
    f.sun((-.7, .1, .6), (150, 150, 220), .8); f.amb = np.array((.18, .17, .30))
def coupling(r, y):
    """the gap between two carriages, crossed by plates"""
    f = r.f; m = (f.rect(-40, y-7, 300, y+7) > .5) & ~crisp(r, '#'); f.paint(m, (24, 24, 32), h=-1.5)
    for x in range(16):
        if r.g[int(y//16), x] == '.' : f.paint(f.rect(x*16+.6, y-9, x*16+15.4, y+9), (132, 120, 92), h=1.6, spec=.4); f.paint(f.rect(x*16+2, y-7, x*16+14, y+7)*(((f.x+f.y) % 5) < 1.2), (90, 80, 62), add=-.5)


# ---------------------------------------------------------------- 4: the quarantine hospital
def ward(r):
    f = r.f; i, j = np.floor(f.x/8).astype(int), np.floor(f.y/8).astype(int); ch = (i+j) % 2; n = f.noise(40, 4); t = hashy(i, j, 4); f.RGB[:] = np.where(ch[..., None] == 1, np.array((186, 210, 200))/255, np.array((132, 168, 164))/255)*(.84+.1*t+.16*n)[..., None]
    e = np.minimum(np.minimum(f.x % 8, 8-f.x % 8), np.minimum(f.y % 8, 8-f.y % 8)); f.H[:] = 1-.5*(e < .4); f.RGB *= (1-.3*(e < .4))[..., None]; f.S[:] = .5
    b = f.noise(26, 4); q = np.clip((b-.66)*14, 0, 1); f.paint(q*.85, (120, 22, 30), spec=.8); wear(r, (104, 116, 104), .32, 20)
    pool(r, 'w', 4, rim=(120, 130, 134))
    walls(r, (170, 186, 188), 22, lipcol=(226, 236, 234), spec=.3); w = crisp(r, '#'); d = edge_in(r, w); f.paint(w & (np.abs(d-3.4) < .7), (60, 150, 140))
    for x, y in r.at('o'):                          # cabinets
        X, Y = x*C, y*C; box(r, X+1, Y+2, X+15, Y+15, 14, (212, 220, 222), (176, 190, 194)); f.paint(f.rect(X+6.6, Y+4, X+9.4, Y+13), (200, 48, 52), add=.3); f.paint(f.rect(X+3.6, Y+7, X+12.4, Y+10), (200, 48, 52), add=.3)
    for x, y in r.at('='):                          # beds
        X, Y = x*C, y*C; box(r, X+1, Y+1, X+15, Y+15, 5, (120, 132, 140), (226, 232, 226)); f.paint(f.rect(X+2, Y+2, X+7, Y+14) if (x+y) % 2 else f.rect(X+2, Y+2, X+14, Y+6), (250, 250, 244), add=1.2); f.paint(f.disc(X+10, Y+10, 3.5+f.noise(5)*2)*(hashy(x, y, r.seed) > .4), (146, 26, 34))
    arc_floor(r)
    for x, y in r.at('L'): lampost(r, x*C+8, y*C+8, (190, 236, 255), 96, 1.35, 17, (190, 200, 204))
    f.sun((-.35, -.5, .8), (190, 220, 230), .42); f.amb = np.array((.26, .32, .34))
def curtain(r, x0, y, x1, col=(90, 170, 160)):
    f = r.f; m = (np.abs(f.y-y-np.sin(f.x*.9)*1.1) < 1.7) & (f.x > x0) & (f.x < x1); f.H = np.where(m, 15, f.H); f.paint(m, np.array(col)); f.paint(m & (np.sin(f.x*.9) > .3), np.array(col)*1.3)
def scanner(r, x, y):
    """the big ring of a body scanner, with its table"""
    f = r.f; d = np.hypot(f.x-x, (f.y-y)); m = (d < 21) & (d > 9); f.H = np.where(m, 14+np.sqrt(np.clip(36-(d-15)**2, 0, None))*.8, f.H); f.paint(m, (214, 222, 226), spec=.5); f.paint(m & (np.abs(d-15) < 1), (40, 40, 40), glow=(80, 230, 220)); box(r, x-5, y-4, x+5, y+34, 7, (130, 142, 150), (230, 234, 228)); f.lamp(x, y+8, 16, (90, 230, 230), 54, 1.0)


# ---------------------------------------------------------------- 5: the glasshouse
def leafy(r, m, col, s=5.5, h=5, seed=0):
    """a cover of leaves over a shape"""
    f = r.f; d1, d2, who = f.cells(s); t = np.random.default_rng(seed+3).random(who.max()+1)[who]; q = np.clip(1-d1/(s*.62), 0, 1); on = m & (q > .08); f.H = np.where(on, f.H+h*(.4+.6*t)*np.sqrt(q)+1, f.H); c = np.array(col)/255*(.55+.75*t)[..., None]; k = (on*1.)[..., None]; f.RGB += (c-f.RGB)*k; f.G *= 1-k; f.S = np.where(on, .15, f.S); f.paint(on & (np.abs(d1-.3) < .5), np.array(col)*1.5)
def flower(r, x, y, rad=9, col=(224, 60, 130), core=(255, 220, 110)):
    f = r.f; dx, dy = f.x-x, f.y-y; d = np.hypot(dx, dy); a = np.arctan2(dy, dx); p = rad*(.62+.38*np.abs(np.cos(a*2.5+x))); m = d < p; f.H = np.where(m, np.maximum(f.H, 4+6*(d/rad)**2+2), f.H); f.paint(m, col, spec=.3); f.paint(m & (np.abs(np.sin(a*5+x*2)) < .16), np.array(col)*.55); f.paint(d < rad*.27, (60, 40, 10), h=8, glow=core); f.lamp(x, y+2, 14, core, 40, .6)
def glass(r):
    f = r.f; n1, n2 = flat(r, (92, 76, 58), .5, 1.2, 30); path = np.clip((f.noise(38, 3)-.40)*6, 0, 1); d1, d2, who = f.cells(11); t = np.random.default_rng(4).random(who.max()+1)[who]; stone = (np.clip((d2-d1-.8)*2, 0, 1))*(path > .5); f.paint(stone, np.array((140, 140, 124)), add=.8); f.RGB *= (1-.25*stone*t)[..., None]
    grass = (path < .42) & (f.noise(4, 2) > .36); leafy(r, grass, (62, 116, 60), 4.4, .7, 1)
    pool(r, 'w', 4, rim=(112, 116, 96), rough=.22)
    w = crisp(r, '#'); d = edge_in(r, w); walls(r, (126, 160, 150), 20, lipcol=(210, 226, 214), spec=.7); f.paint(w & (d > 2.8), (64, 122, 104), spec=1.); f.paint(w & (d > 2.8) & (((f.x % 16) < 1.6) | ((f.y % 16) < 1.6)), (216, 228, 216), add=1.4); leafy(r, w & (f.noise(20, 3) > .60), (70, 140, 66), 6, 5, 2)
    for x, y in r.at('o'): X, Y = x*C, y*C; box(r, X+1, Y+2, X+15, Y+15, 9, (150, 116, 80), (70, 52, 40)); leafy(r, f.disc(X+8, Y+8, 7.5) > .5, (64, 150, 70), 5, 8, x+y)
    for x, y in r.at('='): X, Y = x*C, y*C; leafy(r, f.disc(X+8, Y+8, 7.8) > .5, (110, 160, 60), 4.5, 5, x*3+y)
    for x, y in r.at('~'): X, Y = x*C, y*C; blob(r, X+8, Y+8, 7.6, 2.6, (150, 30, 90), .8); d = np.hypot(f.x-X-8, f.y-Y-8); a = np.arctan2(f.y-Y-8, f.x-X-8); f.paint((d < 7.4) & (np.sin(a*8) > .4), (232, 110, 170), add=.6); f.paint(d < 2.4, (40, 60, 10), glow=(200, 255, 90)); f.lamp(X+8, Y+8, 10, (190, 255, 90), 44, .9)
    for x, y in r.at('L'): lampost(r, x*C+8, y*C+8, (255, 226, 140), 92, 1.5, 18, (176, 186, 176))
    f.sun((-.5, -.45, .75), (190, 200, 150), .8); f.amb = np.array((.17, .25, .20))
def bigflower(r, x, y): flower(r, x, y, 22); f = r.f; f.lamp(x, y+10, 24, (255, 120, 180), 80, 1.0)


# ---------------------------------------------------------------- 6: the foundry
def foundry(r):
    f = r.f; plates(r, (92, 84, 88), 16, 16, .22, .6, 1., .35); m = (hashy(np.floor(f.x/32), np.floor(f.y/32), r.seed) > .55); g = ((f.x % 4) < 1.1) | ((f.y % 4) < 1.1); f.paint(m & ~g, (36, 32, 36), add=-1.6); f.paint(m & g, (124, 112, 108)); wear(r, (128, 68, 44), .44, 16)
    q, d = pool(r, 'w', 5, rim=(74, 66, 72), rimw=3.4, rimh=2.4)
    for x, y in r.at('w'):
        if (x+y) % 2 == 0: f.lamp(x*C+8, y*C+8, 5, (255, 122, 34), 62, 1.15)
    walls(r, (84, 74, 80), 24, lipcol=(120, 104, 102), ribs=16)
    for y in range(14):                             # pipes along the walls
        for x in range(16):
            if r.g[y, x] == '#' and (x+2*y+r.seed) % 5 == 0: X, Y = x*C, y*C; blob(r, X+8, Y+8, 6, 30, (150, 98, 62), .7)
    for x, y in r.at('o'):
        X, Y = x*C, y*C; d = np.hypot(f.x-X-8, f.y-Y-8.5); f.paint(d < 7.4, (118, 108, 112), h=15, spec=.6); f.paint(d < 5.4, (62, 56, 62), add=-2); f.paint(d < 4.2, (90, 30, 10), glow=(255, 140, 40)); f.lamp(X+8, Y+12, 22, (255, 130, 40), 48, .9)
    for x, y in r.at('='): X, Y = x*C, y*C; [pipe(r, X+1, Y+5+k*6, X+15, Y+5+k*6, 2.8, (150, 150, 160), 0, 0) for k in (0, 1)]
    for x, y in r.at('~'): X, Y = x*C, y*C; q = f.rect(X+1, Y+1, X+15, Y+15) > .5; f.paint(q, (54, 48, 52), h=.4); k = q & (((f.x-X) % 3.5) < 1.6); f.paint(k, (120, 40, 14), glow=(255, 96, 24)); f.lamp(X+8, Y+8, 10, (255, 90, 24), 40, 1.)
    for x, y in r.at('L'): lampost(r, x*C+8, y*C+8, (255, 196, 110), 84, 1.3)
    f.sun((.3, -.6, .7), (120, 110, 150), .5); f.amb = np.array((.18, .13, .15))
def press(r, x, y, w=40, h=26):
    """a stamping press: four columns and a block"""
    box(r, x, y, x+w, y+h, 24, (110, 104, 116), (150, 144, 152)); f = r.f; stripes(r, f.rect(x+2, y+h-6, x+w-2, y+h-1.5) > .5)
    for a in (x+5, x+w-5):
        for b in (y+5, y+h-11): f.paint(f.disc(a, b, 3.4), (190, 190, 200), h=30, spec=.8)
    f.paint(f.disc(x+w/2, y+h/2-2, 6), (60, 56, 64), h=27, spec=.5); f.paint(f.disc(x+w/2, y+h/2-2, 2.5), (40, 10, 10), glow=(255, 70, 40)); f.lamp(x+w/2, y+h+4, 14, (255, 90, 40), 46, .8)


# ---------------------------------------------------------------- 7: Halden tower
def tower(r):
    f = r.f; i, j = np.floor(f.x/32).astype(int), np.floor(f.y/32).astype(int); vein = np.abs(f.noise(34, 5)-.5); t = hashy(i, j, 6); f.RGB[:] = np.array((58, 70, 116))/255*(.85+.3*t)[..., None]; f.paint(np.clip((.018-vein)*70, 0, 1)*.7, (136, 154, 206)); u, v = f.x % 32, f.y % 32; e = np.minimum(np.minimum(u, 32-u), np.minimum(v, 32-v)); f.H[:] = 1; f.paint(e < .9, (206, 168, 84), add=.1, spec=.6); f.S[:] = np.maximum(f.S, .7)
    dia = np.abs(u-16)+np.abs(v-16); f.paint((dia < 7) & (t > .5), (170, 140, 80), spec=.6); f.paint((dia < 5) & (t > .5), (30, 36, 66))
    pool(r, 'w', 5, rim=(206, 168, 84))
    m, d = walls(r, (72, 80, 108), 23, lipcol=(214, 180, 98), spec=.5); f.paint(m & (d > 4) & ((f.x % 16) > 3) & ((f.x % 16) < 13) & ((f.y % 16) > 4) & ((f.y % 16) < 12), (30, 44, 80), glow=(38, 70, 130))
    for x, y in r.at('o'):                          # desks with a screen
        X, Y = x*C, y*C; box(r, X+1, Y+2, X+15, Y+15, 9, (120, 76, 52), (156, 104, 68), .5); box(r, X+3.5, Y+4, X+12.5, Y+7, 14, (40, 44, 56)); f.paint(f.rect(X+4.5, Y+7, X+11.5, Y+10.5), (30, 60, 60), glow=(70, 220, 230), add=.4); f.lamp(X+8, Y+13, 14, (90, 210, 230), 34, .7)
    for x, y in r.at('='): X, Y = x*C, y*C; box(r, X+2, Y+3, X+14, Y+14, 5, (120, 34, 44), (178, 52, 62), .2); f.paint(f.rect(X+2, Y+3, X+14, Y+6), (140, 40, 50), add=3)
    for x, y in r.at('~'): X, Y = x*C, y*C; q = f.rect(X+.5, Y+.5, X+15.5, Y+15.5) > .5; f.paint(q, (40, 40, 54), spec=.4); k = q & ((np.abs((f.x-X+f.y-Y) % 8-4) < .7) | (np.abs((f.x-X-f.y+Y) % 8-4) < .7)); f.paint(k, (120, 14, 20), glow=(255, 50, 60)); f.lamp(X+8, Y+8, 9, (255, 50, 60), 36, .9)
    for x, y in r.at('L'): lampost(r, x*C+8, y*C+8, (210, 226, 255), 90, 1.35, 20, (206, 172, 92))
    f.sun((-.4, -.4, .8), (160, 180, 255), .62); f.amb = np.array((.16, .18, .30))
def carpet(r, x0, y0, x1, y1):
    f = r.f; m = f.rect(x0, y0, x1, y1) > .5; m &= ~crisp(r, '#'); f.paint(m, (150, 34, 48), h=1.3, spec=.05); f.paint(m & (f.rect(x0+2, y0+2, x1-2, y1-2) < .5), (222, 178, 88)); f.paint(m & (f.rect(x0+4, y0+4, x1-4, y1-4) > .5) & (((np.abs((f.x % 12)-6)+np.abs((f.y % 12)-6)) < 2.4)), (190, 70, 72))
def emblem(r, x, y, rad=30):
    """the company's sign in the floor: a drill in a ring"""
    f = r.f; d = np.hypot(f.x-x, f.y-y); f.paint(np.abs(d-rad) < 2.6, (222, 184, 96), h=1.4, spec=.8); f.paint(d < rad-3.4, (34, 40, 76), spec=.6); a = np.abs(f.x-x); q = (a < (y+rad*.62-f.y)*.42) & (f.y > y-rad*.5) & (f.y < y+rad*.62); f.paint(q, (222, 184, 96), add=.4, spec=.8); f.paint(q & (((f.y+f.x*.5) % 8) < 2), (90, 72, 50))


# ---------------------------------------------------------------- 8: the lift to orbit
def cablecar(r):
    f = r.f; plates(r, (150, 160, 176), 32, 32, .10, .6, .9, .5, seam=(.5, .52, .58)); u, v = f.x % 32, f.y % 32; q = (u > 6) & (u < 26) & (v > 6) & (v < 26) & (hashy(np.floor(f.x/32), np.floor(f.y/32), r.seed) > .6); f.paint(q & (((u+v) % 5) < 1.5), (112, 120, 138), add=-.6); wear(r, (120, 112, 112), .36, 20)
    m, d = pool(r, 'w', 12, rim=(226, 196, 90), rimw=4, rimh=2.6); o = edge_in(r, ~m); f.paint((~m) & (o < 4) & (((f.x+f.y) % 10) < 5), (54, 56, 66))
    walls(r, (120, 130, 150), 18, lipcol=(200, 208, 220), ribs=16)
    for x, y in r.at('o'): X, Y = x*C, y*C; blob(r, X+8, Y+8.5, 7.4, 15, (196, 204, 216), .8); d = np.hypot(f.x-X-8, f.y-Y-8.5); f.paint((np.abs(d-4.4) < .9), (220, 92, 50)); f.paint(d < 2, (40, 40, 40), glow=(255, 160, 80))
    for x, y in r.at('='): X, Y = x*C, y*C; box(r, X+.5, Y+4, X+15.5, Y+12, 6, (176, 184, 196), (120, 128, 146)); f.paint(f.rect(X+2, Y+7, X+14, Y+9), (220, 92, 50), add=.6)
    arc_floor(r, col=(255, 150, 210))
    for x, y in r.at('L'): lampost(r, x*C+8, y*C+8, (255, 214, 160), 80, 1.2, 14, (200, 208, 220))
    f.sun((-.72, -.12, .5), (255, 196, 150), 1.25); f.amb = np.array((.24, .24, .40))
def shaft(r, x, y, rad=17):
    """the cable itself, going up through the deck in a collar"""
    f = r.f; d = np.hypot(f.x-x, f.y-y); f.paint(d < rad+8, (90, 96, 112), h=5, spec=.5); stripes(r, (d < rad+7) & (d > rad+2), w=8); f.paint(d < rad, (60, 64, 80), h=9); f.paint(d < rad-3, (190, 196, 210), h=36, spec=.9)
    for k in range(6): a = k*math.pi/3; f.paint(np.hypot(f.x-x-math.cos(a)*(rad-6), f.y-y-math.sin(a)*(rad-6)) < 4, (150, 158, 176), h=42, spec=.9)
    f.lamp(x, y+rad+8, 20, (120, 220, 255), 70, 1.)


# ---------------------------------------------------------------- 9: the Cradle
def cradle(r):
    f = r.f; n = f.noise(34, 4); d1, d2, who = f.cells(12); t = np.random.default_rng(9).random(who.max()+1)[who]; f.RGB[:] = np.array((128, 62, 96))/255*(.72+.16*t+.24*n)[..., None]; f.H[:] = np.sqrt(np.clip(d2-d1, 0, 6))*.7; f.paint(np.clip(.9-(d2-d1), 0, 1)*.7, (74, 30, 62)); f.S[:] = .5
    v = np.abs(f.noise(26, 4)-.5); f.paint(np.clip((.009-v)*110, 0, 1)*(n > .52), (24, 70, 96), glow=(20, 96, 120), add=.4)
    pool(r, 'w', 5, rim=(170, 96, 110), rough=.3)
    wall = r.mask('#', rough=.28, scale=17); w = np.clip((wall-.47)*8, 0, 1); rib = np.abs(((f.x*.8+f.y*.6+n*20) % 15)-7.5); f.H = f.H*(1-w)+w*(13+np.sqrt(np.clip(7.5-rib, 0, 8))*4+7*np.clip((wall-.5)*3, 0, 1)); f.RGB += (np.array((112, 60, 104))/255*(.7+.5*n)[..., None]-f.RGB)*w[..., None]; f.paint(w*(rib < 2.4), (206, 170, 160), spec=.6); f.G *= (1-w)[..., None]
    for x, y in r.at('o'): X, Y = x*C, y*C; blob(r, X+8, Y+9, 7.8, 17, (176, 90, 120), .9); d = np.hypot(f.x-X-8, f.y-Y-9); f.paint((d < 5.4) & (f.noise(4) > .5), (40, 90, 90), glow=(60, 220, 190)); f.lamp(X+8, Y+14, 16, (80, 240, 210), 46, .9)
    for x, y in r.at('='): X, Y = x*C, y*C; blob(r, X+8, Y+8, 6.8, 5, (212, 176, 160), .5); blob(r, X+5, Y+11, 3.6, 7, (226, 196, 176), .5)
    for x, y in r.at('~'): X, Y = x*C, y*C; m, d = blob(r, X+8, Y+8, 7.7, 2, (70, 20, 60), .9); f.paint((d < .8) & (f.noise(3) > .46), (90, 120, 10), glow=(190, 255, 70)); f.lamp(X+8, Y+8, 9, (190, 255, 70), 44, 1.)
    for x, y in r.at('L'): X, Y = x*C, y*C; blob(r, X+8, Y+8, 5, 14, (120, 220, 220), .9); f.paint(f.disc(X+8, Y+8, 3.4), (30, 80, 80), glow=(140, 255, 246)); f.lamp(X+8, Y+13, 20, (110, 240, 240), 96, 1.5)
    f.sun((-.3, -.55, .75), (200, 130, 220), .55); f.amb = np.array((.24, .14, .28))
def heart(r, x, y, rad=24):
    m, d = blob(r, x, y, rad, 26, (206, 60, 90), .9); f = r.f; a = np.arctan2(f.y-y, f.x-x); f.paint((d < .96) & (np.abs(np.sin(a*3+d*4)) < .14), (90, 16, 50), add=-1.2); f.paint(d < .3, (80, 40, 20), glow=(255, 190, 120)); f.lamp(x, y+rad, 26, (255, 110, 130), 90, 1.3)


# ---------------------------------------------------------------- moving liquids: 4 pictures of 32x32 that repeat, colours as seen
def liquid(kind):
    y, x = np.mgrid[0:32, 0:32]+.5; w = 2*np.pi/32; out = []
    for k in range(4):
        p = k*np.pi/2
        if kind == 'track':                         # the ground rushing by: sleepers and gravel, 8 pixels further each time
            yy = (y+k*8) % 32; g = hashy(np.floor(x), np.floor(yy/7), 3); v = .18+.22*g; s = (np.abs(yy % 16-8) < 2.6) & (x > 5) & (x < 27); v = np.where(s, .62, v); rail = (np.abs(x-9) < 1.1) | (np.abs(x-23) < 1.1); v = np.where(rail, .98, v); c = [(26, 22, 44), (58, 46, 78), (106, 84, 104), (196, 196, 226)]
        elif kind == 'sky':                         # clouds going down past the lift
            yy = y-k*8; v = .5+.30*np.sin(x*w+1.7*np.sin(yy*w))+.24*np.sin(yy*w*2+1.3*np.sin(x*w+2)); c = [(96, 120, 206), (140, 162, 226), (214, 170, 200), (255, 220, 196)]
        else:
            u = np.sin(x*w*2+1.5*np.sin(y*w+p)+p)+np.sin(y*w*3+1.7*np.sin(x*w-p)-p)+.8*np.sin((x-y)*w+p)+.6*np.sin((x+2*y)*w*2-p); v = np.clip(1-np.abs(u)*(.9 if kind != 'molten' else .5), 0, 1)
            c = dict(water=[(6, 30, 58), (14, 62, 96), (32, 116, 142), (164, 226, 226)], pond=[(20, 52, 40), (40, 92, 58), (92, 150, 74), (212, 236, 150)], molten=[(150, 26, 10), (226, 74, 16), (255, 148, 36), (255, 238, 150)], bile=[(40, 52, 14), (86, 112, 20), (156, 190, 40), (236, 255, 140)], blood=[(56, 6, 20), (104, 14, 30), (164, 36, 46), (240, 140, 130)])[kind]
            if kind == 'molten': v = .25+.75*v
        t = dict(track=[.27, .45, .8], sky=[.25, .5, .8], molten=[.34, .62, .90]).get(kind, [.16, .60, .90]); q = (v > t[0]).astype(int)+(v > t[1])+(v > t[2]); out.append(q)
    return np.stack(out), np.array(c, float)/255
LIQ = {2: ('water', 9), 3: ('track', 3), 4: ('blood', 14), 5: ('pond', 12), 6: ('molten', 10), 7: ('water', 9), 8: ('sky', 8), 9: ('bile', 11)}
