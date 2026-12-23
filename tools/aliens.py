"""Everything that wants to kill the marines (not the bosses). A model is fn(ph, act): ph 0..1 of a step, act: 'walk', 'wind'
(about to strike), 'hit' (striking), 'hurt'. All face south."""
import math, sys
import numpy as np
from rt import Model, Mat, shoot, pixels
SHELL, FLESH, DARK, BONE, GLOW, MID, METAL, SKIN, LIMB, PLATE, TROU = range(11)
MATS = {SHELL: Mat((1, 2, 3), .50, .885, 1.), FLESH: Mat((1, 2, 2), .56, .95, .9), DARK: Mat((1, 1, 2), .45, .80, 1.), BONE: Mat((2, 3, 3), .52, .70, 1.5), GLOW: Mat((3, 3, 3), .1, .2, 3.5), MID: Mat((2, 2, 2), .1, .2, 1.4), METAL: Mat((1, 2, 3), .55, .86, 1.),
        SKIN: Mat((1, 2, 3), .34, .80, 1.), LIMB: Mat((1, 2, 2), .26, .9, 1.15), PLATE: Mat((2, 2, 3), .30, .62, 1.1), TROU: Mat((1, 2, 2), .36, .9, 1.0)}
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


def snapper(ph, act):
    """docks: a wide flat shell behind two claws held up as a shield"""
    m = Model(); o = {'walk': 0, 'wind': -2, 'hit': 3, 'hurt': -1}[act]; w = 1.6*S(ph*2*PI)
    m.ell(SKIN, (0, -1.6, 4.6), (5.0, 3.6, 2.6)); m.ell(DARK, (0, 1.6, 4.0), (3.4, 1.2, 1.4))
    for s in (1, -1):
        m.cap(LIMB, (s*3.6, .5, 4), (s*5.4, 3+o*.5, 5), 1.0, .9); m.ell(BONE, (s*(4.2+(1.5 if act == 'wind' else 0)), 5.0+o, 5.2), (2.5, 2.4, 2.4)); m.cap(BONE, (s*4.6, 6.5+o, 5.2), (s*(1.6 if act != 'wind' else 4.4), 8.6+o, 4.6), 1.2, .5)
        m.ell(GLOW, (s*1.4, 1.8, 7.2), .9)
        for i, y in enumerate((-.5, -4)): m.cap(LIMB, (s*4, y, 4), (s*(7.2+w*s*(1 if i else -1)*.4), y-1, .8), .8, .5)
    return m


def eel(ph, act):
    """out of deep water: a hooded neck, jaws like a trap"""
    m = Model(); r = {'walk': .8*S(ph*2*PI), 'wind': -1.5, 'hit': 2.5, 'hurt': -1}[act]
    m.limb(SKIN, [(0, -4, -2), (S(ph*2*PI)*1.2, -4, 4), (0, -1.5+r*.5, 8)], 3.0, 2.6); m.ell(SKIN, (0, -1+r*.6, 8.4), (5.2, 1.8, 4.2), tilt=-20); m.ell(BONE, (0, 2.6+r, 9.4), (2.4, 3.8, 1.5)); m.ell(BONE, (0, 2.2+r, 6.6-(1.2 if act == 'hit' else 0)), (2.0, 3.2, 1.1))
    if act != 'walk': m.ell(GLOW, (0, 2.2+r, 7.8), (1.5, 2.4, .9))
    for s in (1, -1): m.ell(GLOW, (s*1.8, 2.2+r, 10.7), .9)
    return m


def wasp(ph, act):
    """thin, striped, wings a blur; the sting comes first when it dives"""
    m = Model(); z = 10; f = S(ph*4*PI); t = {'walk': 0, 'wind': -.5, 'hit': 1, 'hurt': 0}[act]
    m.ell(SKIN, (0, 1.4, z), (2.0, 2.2, 1.9)); m.ell(GLOW, (0, 4.0, z+.4), (1.7, 1.5, 1.3)); m.ell(DARK, (0, -1.6, z), (1.9, 2.0, 1.7)); m.ell(MID, (0, -4.0, z-.5-t*2), (1.8, 2.2, 1.6)); m.cap(BONE, (0, -5.5+t*2, z-1.5-t*2), (0, -7+t*6, z-3-t*3), .9, .3)
    for s in (1, -1):
        m.ell(BONE, (s*4.6, -.6, z+2.2+f*2.4), (3.6, 1.9, .5), roll=-s*(18+f*36)); m.cap(LIMB, (s*1.2, 1.2, z-1), (s*2.6, 2.8, z-4), .5, .4)
    return m


def leaper(ph, act):
    """folded back legs higher than its body"""
    m = Model(); q = {'walk': 0, 'wind': -2.0, 'hit': 3.5, 'hurt': -1}[act]; j = 1.4*max(0, S(ph*2*PI)); z = 5.4+q*.7+j
    m.k = .5; m.ell(SKIN, (0, 0, z), (2.4, 4.4, 2.2), tilt=12); m.k = 0; m.ell(SHELL, (0, 4.2, z+1.0), (2.2, 2.4, 1.8)); m.ell(DARK, (0, 5.8, z+.2), (1.5, 1.2, .9))
    for s in (1, -1):
        m.ell(GLOW, (s*1.3, 5.2, z+2.2), .85); e = 0 if act != 'hit' else 1
        m.cap(LIMB, (s*1.8, -2.2, z), (s*4.6, -2.4-e*3, z+3.6-e*3), 1.3, 1.0); m.cap(LIMB, (s*4.6, -2.4-e*3, z+3.6-e*3), (s*5.4, -5.4-e*3+(0 if e else S(ph*2*PI)*1.2), .8+q*.4*(1 if e else 0)), .9, .5); m.cap(LIMB, (s*1.6, 3, z), (s*3.6, 5.6+e, .8+j+e*3), .8, .5)
    return m


def husk(ph, act):
    """used to be a citizen. One arm has become something else"""
    m = Model(); a = ph*2*PI; q = {'walk': 0, 'wind': -1.2, 'hit': 2.4, 'hurt': -1.6}[act]; sw = S(a)*.9
    for s in (1, -1): t = a+(0 if s > 0 else PI); k = S(t); m.limb(TROU, [(s*1.5, 0, 9), (s*1.9, k*2+.8, 5), (s*2.0, k*3.8, 1.0+max(0, C(t))*2)], 1.6, 1.2)
    m.ell(TROU, (sw*.3, q*.4, 12.4), (2.7, 2.0, 3.6), roll=6); m.box(DARK, (sw*.3, 1.8+q*.4, 12.4), (.5, .6, 2.8), .2)
    m.ell(BONE, (sw, 1.0+q, 18.8), (2.5, 2.5, 2.6), roll=14); m.ell(DARK, (sw+.1, 3.0+q, 17.6), (1.3, 1.0, 1.1))
    m.limb(BONE, [(2.8, 0, 14.6), (4.6, 2+q, 11.5), (4.2, 5.5+q*1.3, 12+q)], 1.0, .8); m.limb(SHELL, [(-3.0, 0, 15.6), (-5.8, 2+q, 12), (-5.4, 6.5+q*1.6, 9.5+q*1.4)], 2.2, 1.6); m.cap(BONE, (-5.4, 6+q*1.6, 9.5+q*1.4), (-4.4, 10+q*1.8, 7+q*1.4), 1.2, .3); m.ell(GLOW, (-2.6, -.8, 17), (1.7, 1.6, 1.7)); return m


def stalker(ph, act):
    """long, low, all blades"""
    m = Model(); q = {'walk': 0, 'wind': -2.4, 'hit': 2.6, 'hurt': -1}[act]
    m.limb(SKIN, [(0, -6, 3.8), (0, -1.5, 5.8), (0, 3+q, 5.2)], 1.5, 1.9); m.ell(DARK, (0, 5.4+q, 5.6), (1.7, 2.6, 1.3)); m.ell(GLOW, (0, 7.2+q, 6.2), (1.5, .7, .6))
    for s in (1, -1):
        m.limb(BONE, [(s*1.4, 2.4+q, 5.6), (s*5.6, 1.6+q*1.2-(2 if act == 'wind' else 0), 8.4), (s*(4.6 if act != 'hit' else 2.4), 7.5+q*1.4-(6 if act == 'wind' else 0), 4)], 1.0, .4)
        for i, y in enumerate((0, -4.6)): k, up = gait(ph, i, s, 2.6); m.cap(LIMB, (s*1.2, y, 4.8), (s*4.6, y+k*.6-1, 5.2+up), .8, .6); m.cap(LIMB, (s*4.6, y+k*.6-1, 5.2+up), (s*6.4, y+k, .5+up), .6, .4)
    return m


def bloomer(ph, act):
    """a rooted flower: shut it is a stone, open it spits"""
    m = Model(); o = {'walk': .12+.06*S(ph*2*PI), 'wind': .55, 'hit': 1., 'hurt': .3}[act]
    for i in range(6): a = i*PI/3+.4; m.limb(LIMB, [(0, 0, 3), (5*C(a), 5*S(a), 2.6), (10*C(a), 7.5*S(a), .6)], 1.9, .7)
    m.cap(SKIN, (0, 0, 1), (0, 0, 9), 4.2, 3.2); m.ell(GLOW, (0, .6, 13), (3.6, 3.6, 3.4))
    for i in range(7):
        a = i*2*PI/7+PI/2; r0 = 3.4+o*2.2; r1 = 2.0+o*9.6; m.limb(SHELL, [(r0*C(a), r0*S(a), 9.5), ((r0+r1)/2*C(a)*1.25, (r0+r1)/2*S(a)*1.25, 14.5-o*3.4), (r1*C(a), r1*S(a), 20-o*9)], 2.7, .8)
    return m


def nest(ph, act):
    """a mound of eggs that keeps making more: three mouths, a glow inside that beats"""
    m = Model(); b = {'walk': .5*S(ph*2*PI), 'wind': 1.3, 'hit': 1.9, 'hurt': -.6}[act]
    m.ell(LIMB, (0, 0, 4), (11+b*.3, 8.4+b*.3, 5)); m.ell(SKIN, (0, -.6, 10), (7.6+b*.5, 6.4+b*.5, 7.5+b)); m.ell(SHELL, (0, -2.4, 14), (5.6+b*.4, 4.4, 5+b))
    for i, (t, z, r) in enumerate(((1.57, 9, 2.9), (.5, 6.5, 2.1), (2.7, 6, 2.2), (4.4, 10, 2.2))): x, y = 7.2*C(t), 6.2*S(t); m.ell(SHELL, (x*.86, y*.86, z), (r+1.2, r+1.2, r+1.3)); m.ell(GLOW, (x, y, z), (r*.8+b*.25,)*3)
    for i in range(6): a = i*PI/3+.2; m.limb(LIMB, [(8*C(a), 6*S(a), 3), (12*C(a), 8.4*S(a), .8)], 1.7, .6)
    return m


def puffer(ph, act):
    """a drifting bladder full of poison, a mouth underneath, warts that glow"""
    m = Model(); b = {'walk': .35*S(ph*2*PI), 'wind': .9, 'hit': 1.4, 'hurt': -.4}[act]; z = 10.5
    m.ell(LIMB, (0, 0, z), (4.6+b, 4.6+b, 4.0+b))
    for i, (t, e) in enumerate(((.3, .2), (1.5, .75), (2.7, .1), (3.9, .7), (5.2, .3), (0, 1.35))): r = 4.2+b; m.ell(GLOW, (r*C(t)*C(e), r*S(t)*C(e), z+r*S(e)*.95), 1.35 if i % 2 else 1.05)
    m.ell(DARK, (0, 4.0+b, z-1.6), (2.3, 1.2, 1.5)); m.cap(BONE, (-1.3, 5+b, z-.6), (-1.1, 5.2+b, z-2.2), .5, .2); m.cap(BONE, (1.3, 5+b, z-.6), (1.1, 5.2+b, z-2.2), .5, .2)
    for i in range(4): a = i*PI/2+.5; m.cap(LIMB, (2.4*C(a), 2.4*S(a), z-3.5), (2.8*C(a)+S(ph*2*PI+i)*1.4, 2.8*S(a), z-9.5), .8, .4)
    return m


def slag(ph, act):
    """a crust of rock swimming on its own fire"""
    m = Model(); w = S(ph*2*PI); q = {'walk': 0, 'wind': -1.4, 'hit': 2.2, 'hurt': -1}[act]; m.k = 1.2
    m.ell(GLOW, (0, 0, 2.4), (6.2+w*.6, 5.6-w*.5, 2.6)); m.ell(GLOW, (0, 2.6+q, 5), (3.2, 3.0, 3.0)); m.k = 0
    for x, y, z, r in ((0, -2.4, 6, 3.6), (-4, 1, 4.6, 2.2), (4.2, .4, 4.4, 2.3), (0, 3.2+q, 7.2, 2.4)): m.ell(SHELL, (x, y, z+w*.3), (r, r*.9, r*.62))
    for s in (1, -1): m.ell(DARK, (s*1.3, 5.2+q, 5.6), (.8, .7, 1.0)); m.limb(SHELL, [(s*4.6, 1.5, 4), (s*6.4, 4.5+q*1.4, 3.6+max(q, 0))], 1.7, 1.2)
    return m


def borer(ph, act):
    """a drill of teeth on a ringed body, half out of the ground"""
    m = Model(); q = {'walk': 0, 'wind': -4, 'hit': 1.5, 'hurt': -1}[act]; a = ph*2*PI
    for i in range(5): m.ell(SHELL if i % 2 else SKIN, (S(a+i*.7)*.9, -3.4+i*.75, 1.0+i*2.5+q*.6), (3.7-i*.12, 3.4, 1.7))
    z = 13+q; m.cyl(DARK, (S(a+3)*.9, .6, z), 2.7, 1.5, tilt=-52)
    for i in range(6): t = i*PI/3+a; m.cap(BONE, (S(a+3)*.9+3.0*C(t), 1.4+1.9*S(t), z+1.4*S(t)+.6), (S(a+3)*.9+1.0*C(t), 5.0+.6*S(t), z-1.4+.8*S(t)), 1.0, .3)
    m.ell(GLOW, (S(a+3)*.9, 2.6, z), 1.3); return m


def trooper(ph, act, shield=False):
    """Halden security: grey armour, one red eye"""
    m = Model(); a = ph*2*PI; q = {'walk': 0, 'wind': -.6, 'hit': -1.0, 'hurt': -1.6}[act]
    for s in (1, -1): t = a+(0 if s > 0 else PI); m.limb(TROU, [(s*1.7, 0, 9), (s*2.0, S(t)*2+.8, 5), (s*2.0, S(t)*3.6, 1.2+max(0, C(t))*2)], 1.9, 1.5); m.ell(PLATE, (s*2.0, S(t)*2+1.6, 5.2), (1.5, 1.2, 1.6))
    m.ell(PLATE, (0, q*.4, 13.2), (3.9, 3.0, 4.0)); m.box(PLATE, (0, 2.4+q*.4, 14.2), (2.8, .9, 2.4), .6); m.ell(DARK, (0, .4+q, 19.0), (2.3, 2.4, 2.4)); m.ell(PLATE, (0, -.2+q, 20.0), (2.9, 3.0, 2.1)); m.box(GLOW, (0, 3.0+q, 19.0), (1.9, .6, .7), .3)
    for s in (1, -1): m.ell(PLATE, (s*4.4, q*.5, 15.8), (1.9, 2.0, 1.9)); m.limb(TROU, [(s*4.2, .4, 15), (s*4.4, 3+q, 12), (s*1.6, 6+q, 12.6)], 1.4, 1.1)
    if shield: m.box(PLATE, (0, 7.6+q*1.6+(3 if act == 'hit' else 0), 10.6), (6.0, .9, 8.2), 1.2, tilt=-6); m.box(GLOW, (0, 8.8+q*1.6+(3 if act == 'hit' else 0), 15.6), (3.4, .4, .8), .2)
    else: m.box(DARK, (1.4, 7.4+q, 12.8), (1.0, 4.6, 1.3), .3); m.cap(METAL, (1.4, 11+q, 13), (1.4, 13.6+q, 13), .8, .7); (m.ell(GLOW, (1.4, 14.6+q, 13), (1.6, 1.8, 1.6)) if act == 'hit' else None)
    return m
def guard(ph, act): return trooper(ph, act)
def shielder(ph, act): return trooper(ph, act, True)


def drone(ph, act):
    """a flying eye with two fans"""
    m = Model(); z = 11+.5*S(ph*2*PI); m.ell(METAL, (0, 0, z), (3.4, 3.2, 2.7)); m.ell(DARK, (0, 2.0, z-.2), (2.2, 1.8, 1.9)); m.ell(GLOW, (0, 3.4, z-.2), (1.5, .9, 1.3) if act != 'wind' else (2.1, 1.2, 1.9))
    for s in (1, -1): m.tor(METAL, (s*5.6, -.6, z+.6), 2.2, .75); a = ph*4*PI; m.box(BONE, (s*5.6, -.6, z+.6), (1.9, .5, .25), .1, yaw=math.degrees(a)); m.cap(DARK, (s*2.6, 0, z), (s*4, -.4, z+.4), .8, .8)
    m.cap(DARK, (0, -2, z+2), (0, -3, z+5), .5, .4); (m.cap(GLOW, (0, 4, z-1), (0, 7, z-2.4), 1.1, .6) if act == 'hit' else None); return m


def priest(ph, act):
    """tall and robed in its own skin; its crown keeps the others alive"""
    m = Model(); a = ph*2*PI; r = {'walk': 0, 'wind': 1, 'hit': 1.6, 'hurt': -.5}[act]
    m.cap(SKIN, (0, 0, .5), (0, 0, 13), 5.0+.3*S(a), 2.6); 
    for i in range(5): t = i*PI/4.0-PI*.0; m.cap(LIMB, (4.6*C(t), 4.4*S(t), 1), (2.4*C(t), 2.2*S(t), 12), .9, .7)
    m.ell(BONE, (0, 1.2, 17.6), (2.3, 2.6, 3.4), tilt=-14); m.ell(GLOW, (.95, 3.4, 17.6), .8); m.ell(GLOW, (-.95, 3.4, 17.6), .8)
    for s in (1, -1):
        for k in range(3): t = .35+k*.55; m.cap(BONE, (s*1.6*S(t), -.6, 19.6), (s*(3.4+r*.8+k)*S(t)*1.5, -2, 20.5+(6-k*1.5)*C(t)+r), .9, .4)
        m.limb(BONE, [(s*2.6, .6, 13.5), (s*(5.6+r*.4), 2.6, 12+r*2.4), (s*(5.2+r*.8), 5.0, 13+r*4)], 1.1, .7)
    m.ell(GLOW, (0, -.4, 22+r*.4), 1.1+r*.5); return m


def brute(ph, act):
    """walks on its fists"""
    m = Model(); a = ph*2*PI; q, h = {'walk': (0, 0), 'wind': (-3.5, 8), 'hit': (3.5, -2), 'hurt': (-2, -1)}[act]; m.k = 1.
    m.ell(SKIN, (0, -3+q*.3, 12.5), (8.0, 6.4, 6.6)); m.ell(SKIN, (0, -9, 8), (4.8, 4.2, 4.8)); m.k = 0
    for i in range(4): m.ell(SHELL, (0, -8+i*3.4+q*.3, 17.4-abs(i-1.6)*1.0), (5.8-i*.3, 2.4, 2.4)); m.cap(BONE, (0, -8.6+i*3.4+q*.3, 19), (0, -10+i*3.4+q*.3, 21.6), 1.0, .3)
    m.ell(DARK, (0, 4.6+q*.7, 12.6), (3.8, 3.2, 3.2)); m.ell(BONE, (0, 6.6+q*.7, 10.6), (3.0, 1.6, 1.5))
    for s in (1, -1):
        m.ell(GLOW, (s*1.9, 7.0+q*.7, 13.6), 1.0); k = S(a+(0 if s > 0 else PI))*3 if act == 'walk' else 0; up = max(0, C(a+(0 if s > 0 else PI)))*2.6 if act == 'walk' else 0
        m.ell(SHELL, (s*8.4, q*.4, 15.6+h*.3), (3.6, 3.6, 3.4)); m.cap(SKIN, (s*8.8, .4+q*.4, 14+h*.4), (s*11, 4.5+k+q, 8+h*.9+up), 2.9, 2.7); m.ell(SHELL, (s*10.6, 7.4+k*1.2+q*1.4, 3.6+h*1.6+up), (3.8, 3.8, 3.5))
        for j in range(3): m.cap(BONE, (s*(8.8+j*1.7), 10+k*1.2+q*1.4, 3.4+h*1.6+up), (s*(8.8+j*1.7), 12.4+k*1.2+q*1.4, 2+h*1.6+up), 1.0, .4)
        m.cap(LIMB, (s*3.4, -9, 7), (s*5.2, -9-k*.7, 1.4), 2.4, 1.8)
    return m


def sapper(ph, act):
    """runs at you with its death on its back"""
    m = Model(); q = {'walk': 0, 'wind': .8, 'hit': 1.6, 'hurt': -.4}[act]; z = 3.6
    m.ell(GLOW, (0, -2.6, z+2.6+q*.4), (3.6+q, 3.6+q, 3.2+q)); m.tor(DARK, (0, -2.6, z+2.4), 3.5+q*.8, .6); m.ell(DARK, (0, 2.0, z), (2.2, 2.8, 1.8)); m.ell(SKIN, (0, 4.6, z+.4), (1.8, 1.7, 1.5))
    for s in (1, -1):
        m.ell(GLOW, (s*.9, 5.9, z+1.0), .7)
        for i, y in enumerate((3.0, 0, -3)): k, up = gait(ph, i, s, 2.4); m.cap(LIMB, (s*1.6, y, z), (s*5.6, y+k, .6+up), .8, .5)
    return m


#        model, size class, w, h, anchor x, y, steps, scale
KINDS = {'mite': (mite, 'S', 8, 16, 4, 11, 4, 1.0), 'hound': (hound, 'M', 16, 16, 8, 12, 6, .92), 'spitter': (spitter, 'M', 16, 16, 8, 12, 6, .86), 'ram': (ram, 'L', 24, 32, 12, 22, 6, .92),
    'snapper': (snapper, 'M', 16, 16, 8, 12, 6, .95), 'eel': (eel, 'M', 16, 16, 8, 14, 6, .95), 'wasp': (wasp, 'M', 16, 16, 8, 15, 6, .95), 'leaper': (leaper, 'M', 16, 16, 8, 12, 6, .95), 'husk': (husk, 'T', 16, 32, 8, 25, 6, 1.0), 'stalker': (stalker, 'M', 16, 16, 8, 12, 6, .92),
    'bloomer': (bloomer, 'L', 24, 32, 12, 22, 6, 1.0), 'puffer': (puffer, 'M', 16, 16, 8, 15, 6, .95), 'slag': (slag, 'M', 16, 16, 8, 11, 6, .95), 'borer': (borer, 'M', 16, 16, 8, 13, 6, .9), 'guard': (guard, 'T', 16, 32, 8, 25, 6, 1.0), 'shielder': (shielder, 'T', 16, 32, 8, 25, 6, 1.0),
    'drone': (drone, 'M', 16, 16, 8, 15, 6, .95), 'priest': (priest, 'T', 16, 32, 8, 26, 6, 1.0), 'brute': (brute, 'X', 32, 32, 16, 23, 6, 1.0), 'sapper': (sapper, 'M', 16, 16, 8, 11, 6, .92), 'nest': (nest, 'L', 24, 32, 12, 22, 6, 1.0)}
COL = {  # colours 1..3
    'hot': [(112, 0, 70), (255, 60, 140), (255, 244, 250)], 'violet': [(22, 10, 34), (124, 62, 150), (238, 170, 250)], 'rust': [(30, 12, 14), (168, 64, 40), (255, 190, 110)], 'moss': [(12, 24, 20), (70, 132, 72), (214, 250, 130)],
    'bone': [(26, 18, 26), (150, 118, 106), (250, 232, 196)], 'steel': [(14, 18, 30), (92, 112, 142), (226, 240, 255)], 'ember': [(40, 10, 8), (220, 84, 24), (255, 236, 130)], 'ice': [(10, 20, 44), (60, 130, 196), (206, 250, 255)], 'pink': [(40, 8, 30), (200, 60, 110), (255, 196, 190)]}


def shot(kind, d, ph, act):
    fn, sz, w, h, ax, ay, st, sc = KINDS[kind]; m0 = fn(ph, act); P = m0.arr(); P[:, [1, 3, 4, 5, 6, 7, 8, 9, 10]] *= sc; pr, o = shoot(P, w, h, ax, ay, yaw=d*45, ss=5); return pixels(pr, o, MATS, P, w, h, 5, cover=.40, edge=2.2 if sz == 'L' else 3.4)


def poses(kind): st = KINDS[kind][6]; return [(i/st, 'walk') for i in range(st)]+[(0, 'wind'), (0, 'hit'), (0, 'hurt')]


def rgb(img, col): l = np.array([(74, 74, 100)]+[tuple(c) for c in COL[col]], np.uint8); return l[img]


if __name__ == '__main__':
    from PIL import Image
    show = {'mite': 'rust', 'hound': 'violet', 'spitter': 'moss', 'ram': 'bone', 'snapper': 'pink', 'eel': 'ice', 'wasp': 'ember', 'leaper': 'pink', 'husk': 'bone', 'stalker': 'ice', 'bloomer': 'pink', 'puffer': 'moss', 'slag': 'ember', 'borer': 'rust', 'guard': 'steel', 'shielder': 'steel', 'drone': 'steel', 'priest': 'violet', 'brute': 'rust', 'sapper': 'ember'}; rows = []
    for k in sys.argv[2:] or KINDS:
        for sel in ([(d, 0, 'walk') for d in range(8)]+[(0, 0, 'wind'), (0, 0, 'hit'), (7, .33, 'walk'), (7, 0, 'wind'), (7, 0, 'hit')],): r = np.hstack([np.pad(rgb(shot(k, *a), show.get(k, 'violet')), ((1, 1), (2, 2), (0, 0)), constant_values=74) for a in sel]); rows.append(np.pad(r, ((0, 0), (0, max(0, 480-r.shape[1])), (0, 0)), constant_values=74))
    im = Image.fromarray(np.vstack(rows)); im.resize((im.width*4, im.height*4), 0).save(sys.argv[1])
