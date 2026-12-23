"""Everything that wants to kill the marines (not the bosses). A model is fn(ph, act): ph 0..1 of a step, act: 'walk', 'wind'
(about to strike), 'hit' (striking), 'hurt'. All face south."""
import math, sys
import numpy as np
from rt import Model, Mat, shoot, pixels
SHELL, FLESH, DARK, BONE, GLOW, MID, METAL, SKIN, LIMB = range(9)
MATS = {SHELL: Mat((1, 2, 3), .50, .885, 1.), FLESH: Mat((1, 2, 2), .56, .95, .9), DARK: Mat((1, 1, 2), .45, .80, 1.), BONE: Mat((2, 3, 3), .52, .70, 1.5), GLOW: Mat((3, 3, 3), .1, .2, 3.5), MID: Mat((2, 2, 2), .1, .2, 1.4), METAL: Mat((1, 2, 3), .55, .86, 1.),
        SKIN: Mat((1, 2, 3), .34, .80, 1.), LIMB: Mat((1, 2, 2), .26, .9, 1.15)}
S, C, PI = math.sin, math.cos, math.pi


def leg(m, s, x0, y0, z0, x1, y1, x2, y2, up=0, r=.95, mat=SHELL, mat2=DARK, kz=2.6):
    """hip, knee held high, sharp foot"""
    m.cap(mat, (s*x0, y0, z0), (s*x1, y1, z0+kz+up*.5), r, r*.8); m.cap(mat2, (s*x1, y1, z0+kz+up*.5), (s*x2, y2, .5+up), r*.8, r*.45)


def gait(ph, n, s, stride): a = ph*2*PI+n*PI+(PI if s < 0 else 0); return S(a)*stride, max(0, C(a))*stride*.55


def mite(ph, act):
    m = Model()
    m.ell(SKIN, (0, -1.6, 2.9), (2.5, 2.7, 2.2)); m.ell(GLOW, (1.0, 2.2, 2.9), .95); m.ell(GLOW, (-1.0, 2.2, 2.9), .95); m.ell(DARK, (0, 1.4, 2.4), (1.5, 1.6, 1.4))
    for s in (1, -1):
        for i, y in enumerate((2.0, -2.2)): k, up = gait(ph, i, s, 1.6); m.cap(LIMB, (s*1, y*.6, 2.2), (s*3.6, y+k, .6+up), .6, .5)
    if act == 'hit': m.cap(BONE, (0, 3, 1.6), (0, 5.2, 1.4), .9, .5)
    return m


def hound(ph, act):
    """a long pale skull on a dark body, four blade legs"""
    m = Model(); a = ph*2*PI; y0, z0, ln = {'walk': (0, 0, 0), 'wind': (-2.6, -1.4, -1.4), 'hit': (2.0, 1.4, 1.8), 'hurt': (-1, -1.8, -1)}[act]; m.k = .6
    m.ell(SKIN, (0, -2.8+y0, 5.4+z0), (2.9, 3.5, 2.3)); m.k = 0
    m.ell(BONE, (0, 3.4+y0+ln, 6.6+z0), (2.3, 3.9, 1.9), tilt=-14)
    for s in (1, -1):
        m.box(DARK, (s*1.25, 5.9+y0+ln, 7.0+z0), (.75, 1.0, 1.1), .3)
        if act == 'hit': m.cap(BONE, (s*1.6, 6.6+y0+ln, 4.4+z0), (s*1.9, 9.4+y0+ln, 3.4+z0), .7, .4)
        for i, (y, w) in enumerate(((1.4, 6.6), (-4.6, 6.4))):
            k, up = gait(ph, i, s, 3.4) if act == 'walk' else ((4.4 if i == 0 else -2.5, 1.5) if act == 'hit' else (.6, 0)); leg(m, s, 1.8, y*.7+y0, 5.0+z0, w*.8, y+k*.6+y0*.5, w, y+k+1, up, 1.05, LIMB, LIMB, 1.6)
    m.cap(LIMB, (0, -5.6+y0, 5.6+z0), (S(a)*2.4, -9.4, 6), .9, .5); return m


def spitter(ph, act):
    """a swollen bag of acid on thin legs"""
    m = Model(); sw = {'walk': .25*S(ph*2*PI), 'wind': 1.4, 'hit': -.9, 'hurt': -.3}[act]; r = 3.7+sw*.6
    m.ell(GLOW if act == 'wind' else SKIN, (0, -2.0, 7.0+sw*.4), (r, r, r-.2)); m.ell(SKIN, (0, 2.8, 5.0), (2.2, 2.4, 2.0)); m.cap(LIMB, (0, 4.4, 5.2), (0, 7.0, 4.6+(1.4 if act == 'hit' else 0)), 1.4, 1.6 if act != 'hit' else 2.2)
    if act != 'wind': m.ell(GLOW, (-1.4, -3.4, 9.6+sw*.8), (1.3, 1.2, 1.0)); m.ell(GLOW, (1.3, -1.4, 9.8+sw*.8), (1.1, 1.1, .9))
    m.ell(DARK, (0, 7.9, 4.8+(1.4 if act == 'hit' else 0)), (1.0, .8, 1.0))
    for s in (1, -1):
        m.ell(GLOW, (s*1.6, 4.4, 6.6), .85)
        for i, y in enumerate((3.0, -4.0)): k, up = gait(ph, i, s, 2.2); leg(m, s, 1.5, y*.6, 5, 5.2, y+k*.5, 6.8, y+k, up, .85, LIMB, LIMB, 2.0)
    return m


def ram(ph, act):
    """a living bulldozer: plate in front, bare glowing sacs behind"""
    m = Model(); d, h = {'walk': (0, 0), 'wind': (-3, -1.5), 'hit': (2.5, -1), 'hurt': (-2, 1)}[act]
    for i, (x, y, r) in enumerate(((0, -9.4, 3.3), (3.9, -7.6, 2.5), (-3.9, -7.6, 2.5))): m.ell(GLOW, (x, y+d*.4, 7.4), (r, r*.9, r)); m.tor(DARK, (x, y+d*.4, 7.4), r, .5)
    for i in range(4): m.ell(SHELL, (0, -5.5+i*3.3+d*(.4+.15*i), 9.5+i*.5), (6.4+(i > 0)*.8-(i == 3)*.8, 2.7, 5.4)); m.cap(BONE, (0, -5.8+i*3.3+d*.5, 14.6+i*.5), (0, -7.2+i*3.3+d*.5, 17+i*.4), .9, .3)
    m.box(METAL, (0, 8.8+d, 7.8+h), (8.4, 1.5, 6.0), 1.2, tilt=-16); m.box(DARK, (0, 10.2+d, 8.4+h), (5.6, .8, .9), .3, tilt=-16)
    for s in (1, -1):
        m.ell(GLOW, (s*3.4, 10.9+d, 8.6+h), (1.5, .8, .7)); m.cap(BONE, (s*7.2, 8.4+d, 11+h), (s*9.6, 13+d, 14+h), 1.5, .4)
        for i, y in enumerate((4.5, -.5, -5)): k, up = gait(ph, i, s, 2.6) if act == 'walk' else (1, 0); leg(m, s, 5, y+d*.5, 8, 9.4, y+k*.5+d*.3, 10.8, y+k+1, up, 1.7, SHELL, DARK, 2.0)
    return m


#        model, size class, w, h, anchor x, y, steps, scale
KINDS = {'mite': (mite, 'S', 8, 16, 4, 11, 4, 1.0), 'hound': (hound, 'M', 16, 16, 8, 12, 6, .92), 'spitter': (spitter, 'M', 16, 16, 8, 12, 6, .86), 'ram': (ram, 'L', 24, 32, 12, 22, 6, .92)}
COL = {  # colours 1..3
    'violet': [(22, 10, 34), (124, 62, 150), (238, 170, 250)], 'rust': [(30, 12, 14), (168, 64, 40), (255, 190, 110)], 'moss': [(12, 24, 20), (70, 132, 72), (214, 250, 130)],
    'bone': [(26, 18, 26), (150, 118, 106), (250, 232, 196)], 'steel': [(14, 18, 30), (92, 112, 142), (226, 240, 255)], 'ember': [(40, 10, 8), (220, 84, 24), (255, 236, 130)], 'ice': [(10, 20, 44), (60, 130, 196), (206, 250, 255)], 'pink': [(40, 8, 30), (200, 60, 110), (255, 196, 190)]}


def shot(kind, d, ph, act):
    fn, sz, w, h, ax, ay, st, sc = KINDS[kind]; m0 = fn(ph, act); P = m0.arr(); P[:, [1, 3, 4, 5, 6, 7, 8, 9, 10]] *= sc; pr, o = shoot(P, w, h, ax, ay, yaw=d*45, ss=5); return pixels(pr, o, MATS, P, w, h, 5, cover=.40, edge=2.2 if sz == 'L' else 3.4)


def poses(kind): st = KINDS[kind][6]; return [(i/st, 'walk') for i in range(st)]+[(0, 'wind'), (0, 'hit'), (0, 'hurt')]


def rgb(img, col): l = np.array([(74, 74, 100)]+[tuple(c) for c in COL[col]], np.uint8); return l[img]


if __name__ == '__main__':
    from PIL import Image
    show = {'mite': 'rust', 'hound': 'violet', 'spitter': 'moss', 'ram': 'bone'}; rows = []
    for k in sys.argv[2:] or KINDS:
        for sel in ([(d, 0, 'walk') for d in range(8)]+[(0, 0, 'wind'), (0, 0, 'hit')], [(7, *p) for p in poses(k)]): r = np.hstack([np.pad(rgb(shot(k, *a), show.get(k, 'violet')), ((1, 1), (2, 2), (0, 0)), constant_values=74) for a in sel]); rows.append(np.pad(r, ((0, 0), (0, 300-r.shape[1]), (0, 0)), constant_values=74))
    im = Image.fromarray(np.vstack(rows)); im.resize((im.width*4, im.height*4), 0).save(sys.argv[1])
