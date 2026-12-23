"""The giants of areas 2 to 9. Each has grown round something of ours: a harbour boat, a locomotive's face, an operating lamp, a glasshouse, a
furnace, a machine, a cable car, a dish. They stand so that a mirrored picture is the same giant looking the other way."""
import math
import numpy as np
from rt import Model, rot
from bosses import M, spike, pt, mix
S, C, PI = math.sin, math.cos, math.pi
V = lambda *a: np.array(a, float)


def fan(m, mat, rib, at, r, a0, a1, n, tilt=0., th=1.1, yaw=0.):
    """a web between ribs, spread in the plane that faces the viewer"""
    m.push(at, yaw=yaw, tilt=tilt); P = [V(r*S(a0+(a1-a0)*i/(n-1)), 0, r*C(a0+(a1-a0)*i/(n-1))) for i in range(n)]
    for i in range(n-1):
        q = (P[i]+P[i+1])/2*.9; k = np.linalg.norm(P[i]-P[i+1])
        m.ell(mat, q*.55, (k*.62, th, r*.44), roll=math.degrees(math.atan2(q[0], q[2])))
    for p in P: m.cap(rib, (0, 0, 0), p, 1.5, .5)
    m.pop()


# ------------------------------------------------------------ 2 THE UNDERTOW, a deep sea thing with a harbour boat for a skull cap
SKIN, SKN2, FIN, RIB, TOOTH, MAW, EYE, LURE, BOAT, BOA2, RUST, FOAM, SUCK = range(1, 14)
def undertow(sink=0., maw=0., L=(0, 0, 0), R=(0, 0, 0), sway=0., lean=0., fr=1., hot=0., foam=1., arms=1):
    """sink: how deep it is; maw: 0 shut, 1 wide; L, R: where the tips of its arms go, from their rest; fr: how wide the frill stands"""
    m = Model(); m.sc = 1.28; z = -sink; hx = sway*7; hy = 14+lean; hz = 35+z
    m.parts = [(hx, hy+12, hz-3-maw*3, 11+maw*3), (hx, hy-6, hz+6, 15), (hx*.4, -4, z+16, 13)]
    m.k = 3; m.limb(SKIN, [(0, -14, z-12), (sway*2, -13, z+8), (sway*5, -8, z+24), (hx, hy-10, hz)], 17, 13); m.k = 0
    for i in range(5): k = i/4; p = V(sway*(1+k*4), -4+k*5, z+2+k*20); m.ell(SKN2, p+V(0, 7+k*2, -1), (12-k*2.4, 6, 3.4), tilt=-38)          # belly plates
    for s in (1, -1): fan(m, FIN, RIB, (hx+s*9, hy-9, hz+1), 32, s*(.35+.12*(1-fr)), s*(.35+1.95*fr), 11, tilt=8, yaw=-s*12)
    m.k = 2.2; m.ell(SKIN, (hx, hy, hz+2), (17, 19, 9.5)); m.ell(SKIN, (hx, hy+12, hz+1.5+maw*1.5), (12.5, 11, 6.5)); m.k = 0            # skull
    jz = hz-6-maw*10; m.k = 1.5; m.ell(SKN2, (hx, hy+9-maw*2, jz), (12.5, 13, 4)); m.k = 0                                          # jaw
    m.ell(MAW, (hx, hy+9, (hz+jz)/2-1), (9.5, 11, 2+maw*6))
    for i in range(-4, 5):
        a = i*.33; ln = 5+(i*i*5 % 4)+maw*2; q = V(hx+12.2*S(a), hy+12+10*C(a), hz-1.5+maw*1.5); spike(m, TOOTH, q, q+V(0, 1.2, -ln), 1.7); q = V(hx+11*S(a), hy+8-maw*2+12*C(a), jz+2); spike(m, TOOTH, q, q+V(0, 1.5, ln*.72), 1.5)
    for s in (1, -1):
        for x, y, zz, r in ((8.5, 9, 7.5, 2.7), (12.5, 2, 6.5, 2.1), (14.6, -5, 5, 1.6)): m.ell(EYE, (hx+s*x, hy+y, hz+zz), r)
        m.cap(SKN2, (hx+s*4, hy+13, hz+9), (hx+s*14, hy+3, hz+10), 1.6, 2.4)
    # the boat: keel up, bow to the front, a torn rail and its lamp on a long stalk
    m.push((hx, hy-4, hz+9), tilt=4, roll=sway*4); m.k = 1; m.ell(BOAT, (0, 1, 1), (12, 21, 8)); m.k = 0; m.box(RUST, (0, 1, 8.4), (1.3, 18, 2.2), .5); m.ell(BOA2, (0, 0, -2.6), (13.4, 22, 3)); m.box(RUST, (8.4, -5, 5.4), (3.4, 4.4, .8), .3, roll=38)
    for k in (-1, 0, 1): m.box(BOA2, (-7.8, k*8, 5.4), (.7, 1.1, 3.4), .2, roll=-34)
    m.pop(); sl = [(hx, hy-8, hz+16), (hx+1, hy+2, hz+29), (hx+2, hy+15, hz+29), (hx+2, hy+22, hz+20)]; m.limb(RIB, sl, 1.9, 1.1); m.ell(LURE, sl[-1], 4.3+hot*2.2); m.tor(BOA2, sl[-1], 4.6+hot*2, .8); m.cap(BOA2, V(*sl[-1])+V(0, 0, 4), V(*sl[-1])+V(0, 0, 6), 2.2, 1.2)
    if arms:
        for s, D in ((-1, L), (1, R)):
            b = V(s*27, 2, z-8); tip = V(s*39, 20, 14+z)+V(*D); mid = V(s*43, 0, 36+z)+V(*D)*.45; P = [b, V(s*33, 0, 16+z)+V(*D)*.12, mid, (mid+tip)/2+V(s*3, 3, 5), tip]; m.parts.append((*tip, 9))
            m.limb(SKIN, P, 8.4, 3.2); [m.ell(SUCK, pt(P[i], P[i+1], k)+V(-s*2.6, 3.4, -1.4), 2.5-i*.35) for i in range(1, 4) for k in (.25, .75)]
            for k in range(3): q = pt(P[2], P[3], k/2.); spike(m, TOOTH, q, q+V(s*7, 0, 6-k), 2)
            spike(m, TOOTH, tip, tip+V(-s*4, 7, -5), 3.2); spike(m, TOOTH, tip, tip+V(s*3, 7, -4), 2.6)
    if foam:                                                # where it breaks the water
        for x, y, r in ((0, -8, 21),)+(((-28, 2, 10), (28, 2, 10)) if arms else ()):
            for k in range(9): a = k*2*PI/9+x; m.ell(FOAM, (x+(r+1.5*S(k*5+sink))*C(a), y+(r*.8)*S(a), .4), (r*.30, r*.2, 1.5), yaw=math.degrees(a)+90)
    return m
UMAT = {SKIN: M((22, 112, 106), .7, dirt=1.1, bump=.7, rim=.2, gloss=26, vein=(120, 255, 200), crack=.02), SKN2: M((150, 196, 158), .5, dirt=.9, bump=.6, scale=4), FIN: M((206, 66, 92), .5, .12, dirt=.5, bump=.9, scale=2, vein=(250, 150, 130), crack=.03), RIB: M((246, 190, 130), .3, dirt=.6, bump=.2), TOOTH: M((250, 236, 200), .4, dirt=.4, bump=.1),
    MAW: M((255, 96, 60), 0, 1.), EYE: M((255, 236, 90), 0, 1.), LURE: M((255, 214, 90), 0, 1.), BOAT: M((168, 58, 44), .4, dirt=1., bump=.4, scale=6), BOA2: M((206, 208, 204), .4, dirt=.9, bump=.3), RUST: M((122, 62, 36), .2, dirt=1.2, bump=.6), FOAM: M((170, 226, 232), 0, .25, dirt=.5, bump=.6), SUCK: M((236, 170, 150), .4, dirt=.3)}
def film_undertow():
    F = []; add = lambda name, x=0, y=0, **k: F.append((name, x, y, k)); F.append(('gone', 0, 0, None))
    for s in (62, 44, 24): add('rise', sink=s, maw=.1, fr=.2+.5*(62-s)/40, arms=int(s < 50), L=(4, 0, -4), R=(-4, 0, -4))
    for i in range(4): add('idle', sway=S(i*PI/2)*.6, sink=1.5+1.5*C(i*PI/2), maw=.1, fr=.86+.12*S(i*PI/2), L=(0, 2*S(i*PI/2), 3*C(i*PI/2)), R=(0, -2*S(i*PI/2), -3*C(i*PI/2)))
    for i in range(4): add('swim', x=4*(i & 1), sway=.5+.3*S(i*PI/2), sink=8+2*C(i*PI/2), maw=.1, fr=.7, L=(4+3*S(i*PI/2), 0, -6), R=(-6+3*S(i*PI/2), 0, -4))
    for mw, h, ln in ((.5, .3, -4), (1., .8, 2), (.85, .5, 4)): add('spit', maw=mw, hot=h, lean=ln, L=(6, -6, 6), R=(-6, -6, 6))
    for d, ln, sw in (((4, -8, 22), -3, -.4), ((8, 2, 34), -5, -.7), ((-2, 20, -10), 5, .6), ((-2, 21, -16), 6, .7)): add('slap', L=d, R=(-4, -4, 2), lean=ln, sway=sw, maw=.4)
    for i in range(3): add('stun', sink=14+S(i*2.1)*2, maw=.95, lean=6, sway=.5*S(i*2.1), fr=.35, L=(6, 10, -24), R=(-6, 10, -24), hot=.1)
    for i, s in enumerate((18, 30, 44, 58)): add('die', sink=s, maw=1-.2*i, lean=8+i*2, sway=.9, fr=.3, arms=int(i < 3), L=(8, 14, -18-i*4), R=(-4, 0, 12-i*12))
    return F


# ------------------------------------------------------------ 3 THE CHASER, a hound as long as a carriage, with a locomotive's face
FUR, FUR2, BONE, IRON, IRN2, LAMP, CLAW, SPIN, REDM, PIPE = range(1, 11)
def chaser(ph=None, crouch=0., air=0., head=0., jaw=.2, tail=0., stun=0., roll=0., flat=0., glow=1.):
    """seen from the side, looking right. ph: where in its gallop; air: height off the roof"""
    m = Model(); m.sc = 1.08; run = ph is not None; p = (ph or 0)*2*PI; hop = (5*max(0, S(p)) if run else 0)+air; z = 33-crouch*13-flat*19+hop; arch = (S(p) if run else 0)*5+crouch*4
    m.push((-3, 0, 0), roll=roll); hx = 44+(4*S(p) if run else 0)-crouch*4; hz = z+3+head*9-crouch*4
    m.parts = [(hx+8, 7, hz, 15), (20, 3, z, 15), (-24, 3, z, 14), (-2, 2, z+9+arch, 8)]
    m.k = 6; m.ell(FUR, (22, 0, z), (19, 13.5, 16), roll=14); m.ell(FUR, (-2, 0, z+4+arch), (20, 8.5, 8)); m.ell(FUR, (-26, 0, z+arch*.3), (15, 12, 13)); m.limb(FUR, [(28, 0, z+7), (hx-4, 2, hz+3)], 12, 10); m.k = 0
    for i in range(10):                                     # a mane of spines along the back
        x = 40-i*8.2; k = max(0, 1-abs(x-24)/34); zz = z+11+k*6+(arch if 2 < i < 7 else 0); spike(m, SPIN, (x, 0, zz-3), (x-11-k*4, -1, zz+9+k*9), 3.0+k*1.2)
        if i < 5: spike(m, SPIN, (x+2, 6, zz-7), (x-9, 11, zz-1+k*5), 2.6)
    for x in (-14, -25): m.cap(PIPE, (x, 8, z+7), (x-7, 12, z+16), 3.0, 2.8); m.ell(LAMP, (x-7.6, 12.2, z+17), (2.4, 2.4, 1.3))
    for i in range(5): m.cap(BONE, (15-i*6, 9-i*.8, z+8+arch*.6), (13-i*6, 10-i, z-8+i*1.6+arch*.6), 1.5, 1.0)                # ribs through the skin
    # the face: a plough, a boiler plate and one great lamp
    m.push((hx, 3, hz), roll=-head*24-crouch*6, sc=1.36); m.k = 1; m.ell(IRON, (3, 0, 1), (12, 10.5, 10)); m.k = 0; m.cyl(IRN2, (11.5, 2, 2), 9.4, 3.2, roll=90); m.tor(REDM, (14.5, 2.4, 2), 9, 1.4, roll=90)
    m.ell(LAMP, (15, 3, 3.4), (3.6*glow+.6, 5.8, 5.8)); m.tor(BONE, (15.6, 3, 3.4), 6.2, 1.0, roll=90)
    for k in range(5): y = -6+k*3.4; m.cap(IRN2, (12.5, y, -5), (21.5+jaw*3-abs(k-2)*1.6, y*1.15+1, -12-jaw*5), 1.6, 1.0)     # the plough bars are its lower teeth
    for k in range(5): y = -5.6+k*3.3; spike(m, BONE, (14.5, y+1, -4.5), (18, y+1.6, -11+jaw*2), 1.7)
    for y in (-5, 7): spike(m, IRN2, (0, y, 8), (-9, y*1.5, 16), 2.6)
    m.box(REDM, (3, 0, 10.6), (6.5, 3.2, 1.6), .5); m.pop()
    for s, near in ((-1, 0), (1, 1)):                       # legs: far side first
        for f, x0 in ((1, 27), (0, -28)):
            a = p+(0 if f else PI*.85)+(.5 if near else 0); sw = S(a)*21 if run else (6 if f else -5)+crouch*(7 if f else -8)+stun*(18 if f else -14); up = max(0, C(a))*11 if run else 0; y = s*11
            hip = V(x0, y*.7, z-2); foot = V(x0+sw+(6 if f else -2), y+s*3, 1.8+up+air*.9+(hop*.4 if run else 0)); knee = pt(hip, foot, .42)+V(9 if f else 10, s*3, 3+crouch*4); hock = pt(knee, foot, .55)+V(-9 if f else -13, 0, 2)
            q = FUR if near else FUR2; m.k = 2; m.cap(q, hip, knee, 8.8, 5.4); m.k = 0; m.limb(FUR2, [knee, hock, foot], 4.8, 2.8); spike(m, SPIN, knee, knee+V(-7, s*2, 6), 2.4)
            for k in (-1, 0, 1): spike(m, CLAW, foot+V(1, k*2.2, 0), foot+V(10, k*4.4, -1.2), 2.4)
    T = [V(-38, 0, z+3), V(-51, 0, z+10+tail*8), V(-62, 1, z+20+tail*14), V(-61+tail*12, 2, z+32+tail*16)]; m.limb(FUR2, T, 5.4, 2.6); m.parts.append((*T[-1], 7))
    for k in range(4): q = pt(T[1], T[3], k/3.); spike(m, SPIN, q, q+V(-7, 0, 6), 2.2)
    spike(m, BONE, T[-1], T[-1]+V(15, 2, 5), 5.); spike(m, BONE, T[-1], T[-1]+V(6, 2, 14), 4.); m.pop(); return m
CMAT = {FUR: M((92, 40, 104), .35, dirt=1.2, bump=1., scale=3.5, rim=.2), FUR2: M((54, 28, 78), .3, dirt=1.2, bump=1., scale=3.5, rim=.2), BONE: M((236, 214, 176), .4, dirt=.6, bump=.3), IRON: M((108, 118, 138), .8, dirt=.9, bump=.3, gloss=34), IRN2: M((172, 180, 196), .9, dirt=.8, bump=.2, gloss=34), LAMP: M((255, 226, 120), 0, 1.), CLAW: M((250, 240, 214), .5, dirt=.2),
    SPIN: M((232, 108, 60), .3, .1, dirt=.8, bump=.3), REDM: M((214, 48, 44), .6, dirt=.7, bump=.2), PIPE: M((150, 112, 74), .8, dirt=.9, bump=.3)}
def film_chaser():
    F = []; add = lambda name, x=0, y=0, **k: F.append((name, x, y, k)); F.append(('gone', 0, 0, None))
    for i in range(4): add('idle', crouch=.12+.12*S(i*PI/2), head=.1*S(i*PI/2), tail=.4*C(i*PI/2), jaw=.2+.1*C(i*PI/2))
    for c, j in ((.6, .7), (1., 1.)): add('crouch', crouch=c, jaw=j, tail=.9, glow=1.2)
    for i in range(6): add('run', ph=i/6, jaw=.8, tail=.2, head=.05)
    add('leap', ph=.2, air=26, jaw=1., head=.4, tail=-.3); add('leap', ph=.1, air=52, jaw=.9, head=.2, tail=-.5)
    for c, h in ((1., -.5), (.5, 0.)): add('land', crouch=c, head=h, jaw=.7, tail=1.)
    for tl, h in ((1.4, .5), (-.5, -.2), (.2, .1)): add('whip', tail=tl, head=h, crouch=.35, jaw=.5)
    for i in range(3): add('stun', flat=.8, stun=1., head=-.7+.12*S(i*2.1), jaw=.6+.4*S(i*2.1), tail=-.6+.2*S(i*2), glow=.5, crouch=.2)
    for i in range(5): add('die', flat=.5+.12*i, stun=1., head=-.6-.05*i, jaw=.9-.2*i, tail=-.4-.15*i, glow=max(.01, .6-.2*i), roll=2*i)
    return F


# ------------------------------------------------------------ 4 THE MATRON, a mother in a gown of skin under an operating lamp
GOWN, GWN2, FLES, MASK, STEL, HALO, SAC, YOLK, NEED, BLUD, HAIR = range(1, 12)
def matron(sway=0., arms=(0, 0, 0, 0), reach=0., birth=0., bow=0., fall=0., lamp=1., rise=0., glide=0.):
    """arms: how high each of the four is raised; reach: how far they come forward; birth: how full the sac is; bow: head down"""
    m = Model(); m.sc = 1.3; z = rise*4-fall*14; tl = bow*10+fall*20; w = V(sway*3, 0, 0)
    sr = 13+birth*5; m.parts = [(sway*2, 19+birth*3, z+14, sr*.9), (sway*4, 4+bow*8, z+50-bow*8-fall*12, 10), (sway*3, 2, z+30, 13)]
    for i in range(11):                                     # the gown: long folds that end in fingers
        a = i*2*PI/11+.2; q = V(17*S(a)+glide*4*S(i), 13*C(a)-4, 1.5); m.k = 3; m.limb(GOWN if i % 2 else GWN2, [w*.5+V(9*S(a), 7*C(a)-3, z+27), V(15*S(a), 11*C(a)-4, max(z+13, 5)), q], 6.6, 5.2); m.k = 0; spike(m, FLES, q, q+V(8*S(a), 6*C(a), -.6), 2.6)
    m.k = 3; m.ell(GOWN, w+V(0, -3, z+31), (13.5, 10, 13)); m.k = 0
    m.ell(SAC, (sway*2, 13+birth*3, z+15), (sr, sr*.8, sr*.92)); [m.ell(YOLK, (sway*2+x*sr/13, 21+birth*4.6+y*.4, z+15+zz*sr/13), r*(1+birth*.5)) for x, y, zz, r in ((-7, -2, 6, 1.7), (-2.5, 0, 8, 1.4), (6.5, -2, 5, 2.0), (1.5, 2, 2.5, 2.4), (-5.5, 1, -1.5, 2.1), (8, -3, -3, 1.6), (3, 1, -5.5, 1.8), (-1.5, 1, -9, 1.5), (-9, -3, -6, 1.4))]
    for i in range(4): m.cap(MASK, w+V(-9, 6.6-i*.4, z+27+i*4), w+V(9, 6.6-i*.4, z+27+i*4), 1.1)                             # ribs like a laced bodice
    n = w+V(0, 0, z+43); h = w+V(sway*2, 4+bow*9, z+52-bow*8-fall*12); m.k = 2; m.cap(FLES, n, h, 4.4, 4.0); m.k = 0
    m.push(h, tilt=-tl*1.6, roll=sway*9, sc=1.3); m.k = 1; m.ell(HAIR, (0, -3.4, 2), (8.6, 7.4, 9.4)); m.ell(MASK, (0, 2.6, 0), (6.4, 5, 8.6)); m.k = 0        # a smooth porcelain face with a split where a mouth would be
    for s in (1, -1): m.ell(BLUD, (s*2.8, 6.4, 1.8), (1.9, 1.5, 1.2), roll=s*24); m.cap(BLUD, (s*3, 6.8, .4), (s*3.2, 6.2, -5), .6, .3)
    m.box(BLUD, (0, 7.2, -4.2), (.7, .7, 3), .2); m.pop()
    lp = h+V(0, -8, 18); m.cap(STEL, n+V(0, -8, -4), lp+V(0, -2, 0), 1.6, 1.6); m.tor(STEL, lp, 15, 2.1, tilt=28); m.cyl(STEL, lp, 5.4, 1.6, tilt=28)       # her halo: the lamp of the theatre
    for k in range(6): a = k*PI/3+.3; q = lp+rot('x', 28)@V(15*S(a), 15*C(a), 0); m.ell(HALO, q+V(0, 1.2, -.6), (3.8*lamp+.3, 3.8*lamp+.3, 2.8)); m.cap(STEL, lp, q, .9)
    for i, up in enumerate(arms):
        s = -1 if i < 2 else 1; lo = i % 2; sh = w+V(s*(11-lo), 1+lo*2, z+37-lo*8); el = sh+V(s*(13+lo*3), 5+reach*5, -4+up*14-lo*3); wr = el+V(s*(3-reach*9), 11+reach*15, 6+up*17-reach*9-lo*4); m.parts.append((*wr, 6)) if lo == 0 else None
        m.k = 1; m.cap(FLES, sh, el, 3.6, 2.8); m.cap(FLES, el, wr, 2.8, 2.2); m.k = 0; spike(m, MASK, el, el+V(s*6, -3, 4), 2.4)
        for k in range(4): d = V(s*(k-1.2)*3.2, 7-abs(k-1.5), -13+up*13-k*.6); spike(m, NEED if k % 2 else STEL, wr, wr+d*(1.35 if k in (1, 2) else 1.), 1.7)
    return m
MMAT = {GOWN: M((190, 72, 92), .45, dirt=1.1, bump=.7, scale=5, rim=.12), GWN2: M((128, 40, 66), .4, dirt=1.1, bump=.7, scale=5, rim=.1), FLES: M((214, 164, 150), .4, dirt=.9, bump=.5), MASK: M((244, 240, 226), .7, dirt=.35, bump=.1, gloss=30), STEL: M((150, 170, 182), .9, dirt=.5, bump=.1, gloss=30), HALO: M((190, 255, 236), 0, 1.), SAC: M((226, 132, 88), .9, .16, dirt=.8, bump=.3, gloss=22),
    YOLK: M((255, 226, 110), 0, 1.), NEED: M((236, 244, 246), .9, dirt=.1, bump=0), BLUD: M((98, 12, 26), .8, dirt=.5), HAIR: M((44, 26, 48), .5, dirt=.9, bump=.8, scale=3)}
def film_matron():
    F = []; add = lambda name, x=0, y=0, **k: F.append((name, x, y, k)); F.append(('gone', 0, 0, None)); s4 = lambda i: S(i*PI/2)
    for i in range(4): add('idle', sway=.35*s4(i), arms=(.2+.15*s4(i), .1, .2-.15*s4(i), .1), birth=.1+.1*s4(i+1), rise=.3*s4(i))
    for i in range(4): add('glide', x=4*(i & 1), sway=.7+.2*s4(i), arms=(.3, .2, .5, .2+.1*s4(i)), glide=1+s4(i)*.5, rise=.6)
    for up, rc in ((.9, 0), (1.3, -.2), (.3, 1.), (.1, .8)): add('throw', arms=(up, up*.8, up, up*.8), reach=rc, bow=.1+rc*.2, lamp=1.2)
    for b, bw in ((.5, .2), (1., .5), (1.3, .7), (.6, .9)): add('birth', birth=b, bow=bw, arms=(-.2, -.3, -.2, -.3), reach=.2)
    for d in (((1.3, .2, .1, 0), -.6, 0.), ((-.3, 0, .2, .1), .8, 1.), ((-.4, 0, .3, .1), .9, .9)): add('slash', arms=d[0], sway=d[1], reach=d[2], bow=.4)
    for i in range(3): add('stun', bow=1.+.1*S(i*2.1), birth=.7+.2*S(i*2.1), arms=(-.5, -.5, -.5, -.5), fall=.3, lamp=.5+.3*(i & 1), sway=.3*S(i*2.1))
    for i in range(5): add('die', bow=1., fall=.35+.35*i, arms=(1-i*.4, .8-i*.4, 1.-i*.4, .6-i*.35), birth=.9-.22*i, lamp=max(.01, .8-.25*i), sway=.3*S(i*2))
    return F


# ------------------------------------------------------------ 5 THE BLOOM, a flower that has eaten its glasshouse
PET, PET2, PTIN, CORE, FANG, LEAF, ROOT, FRAM, GLAS, STAM, THRN = range(1, 12)
def bloom(op=0., sway=0., gape=0., whip=None, wilt=0., puff=0., droop=0.):
    """op: 0 a shut bud, 1 wide open; gape: the mouth in its heart; whip: where the tip of the long vine is; wilt: 0..1"""
    m = Model(); m.sc = 1.18; o = (0, 0, 25-wilt*13); tl = 16+droop*22+S(sway*2)*3; m.parts = [(0, 6+droop*6, 30-wilt*14, 13), (-20, 4, 22-wilt*8, 13), (20, 4, 22-wilt*8, 13)]
    for i in range(9):                                      # roots that broke through the floor
        a = i*2*PI/9+.25; b = a+.5*S(i*3.1+sway*.4); P = [V(8*S(a), 7*C(a), 10), V(25*S(a), 19*C(a), 9+3*S(i*5)), V(38*S(b), 28*C(b), 3), V(47*S(b+.18), 34*C(b+.18), .5)]
        m.k = 1.5; m.limb(ROOT, P, 5.6, 1.6); m.k = 0; [spike(m, THRN, pt(P[1], P[2], k), pt(P[1], P[2], k)+V(3*S(a), 2*C(a), 7), 1.7) for k in (.2, .8)]
    for i in range(6):                                      # the iron ring of the dome, broken panes still in it
        a = i*PI/3+.4; b = a+PI/3*.86; r = 31; p, q = V(r*S(a), r*.86*C(a), 7+3*S(i*2)), V(r*S(b), r*.86*C(b), 6+3*S(i*3)); m.cap(FRAM, p, q, 1.7, 1.7); t = p+V(3*S(a), 3*C(a), 15-(i*7 % 9)); m.cap(FRAM, p, t, 1.5, 1.1)
        if i % 2 == 0: m.box(GLAS, (p+q)/2+V(0, 0, 5), (8, .7, 5), .2, yaw=-math.degrees((a+b)/2), tilt=-14)
    for i in range(7): a = i*2*PI/7+.1; m.ell(LEAF, (24*S(a), 19*C(a), 13), (7.4, 15, 1.7), yaw=-math.degrees(a), tilt=14-10*op)
    m.k = 3; m.limb(LEAF, [(0, 0, 4), (0, -2, 12), (0, -4+droop*4, o[2]-9)], 9, 8); m.k = 0
    m.push(o, tilt=-tl, roll=sway*5)
    for ring, (n, ln, wd, mt) in enumerate(((7, 29, 11.5, PET), (6, 20, 9.4, PET2))):       # petals: outside and inside
        for i in range(n):
            a = 360*i/n+(26 if ring else 0); e = mix(82, 4+ring*15, op)-wilt*34; m.push((0, 0, ring*1.6), yaw=a, tilt=e)
            c = ln*(.52+.1*op)*(1-.12*wilt); m.ell(mt, (0, c, 0), (wd*(.66+.34*op), ln*.55, 2.1), tilt=-9*op); m.cap(PTIN, (0, 4, 1.5), (0, c*1.8, 1.2), 1.7, .8); [m.ell(PTIN, (s*wd*.42, c*1.05+k*5, 1.6), (1.7, 2.4, .9)) for s in (1, -1) for k in (-1, .6)]
            if not ring: spike(m, FANG, (0, c*1.86, .6), (0, c*1.86+7, 4.5), 2.4)
            m.pop()
    if op > .25:
        r = 9.5+gape*2; m.ell(ROOT, (0, 0, 2), (r, r, 3)); m.ell(CORE, (0, 0, 5), (r*.5+gape*2.4, r*.5+gape*2.4, 3.6+gape*2)); m.tor(STAM, (0, 0, 6), r, 3.0)
        for k in range(10): a = k*PI/5; q = V(r*S(a), r*C(a), 7.6); spike(m, FANG, q, q+V(-(6-gape*7)*S(a), -(6-gape*7)*C(a), 5+gape*4), 1.7)
        for k in range(6): a = k*PI/3+.5; q = V(3.4*S(a), 3.4*C(a), 8); t = q+V((8+puff*6)*S(a), (8+puff*6)*C(a), 14+puff*3+2*S(k+sway*3)); m.cap(STAM, q, t, .9, .7); m.ell(CORE, t, 2.+puff*1.6)
    m.pop()
    for s, w in ((-1, whip), (1, None)):                    # two long vines
        b = V(s*22, 6, 8); t = V(s*(48+2*S(sway*2)), 14, 27) if w is None else V(*w); mid = (b+t)/2+V(s*9, -6, 21 if w is None else 21+max(0, t[2]-20)*.5); P = [b, pt(b, mid, .55)+V(s*4, 0, 3), mid, pt(mid, t, .5)+V(s*3, 0, 4), t]; t = P[-1]
        m.limb(LEAF, P, 4.6, 2.6); [spike(m, THRN, pt(P[k], P[k+1], .5), pt(P[k], P[k+1], .5)+V(s*5, 1, 6), 2.) for k in range(4)]; m.k = 1; m.ell(PET, t, (5.6, 6.4, 5)); m.k = 0; [spike(m, FANG, t+V(x, 4, 0), t+V(x*1.9, 11, -1.6*abs(x)), 2.2) for x in (-3.4, 0, 3.4)]; m.parts.append((*t, 8))
    return m
BMAT = {PET: M((226, 52, 104), .5, .06, dirt=.9, bump=.4, scale=6, rim=.12), PET2: M((255, 128, 96), .5, .08, dirt=.7, bump=.3, scale=5, rim=.1), PTIN: M((255, 226, 150), .3, .1, dirt=.3, bump=.1), CORE: M((255, 236, 96), 0, 1.), FANG: M((252, 246, 222), .5, dirt=.2, bump=.1), LEAF: M((62, 132, 62), .4, dirt=1.1, bump=.7, scale=4), ROOT: M((112, 82, 62), .3, dirt=1.2, bump=.9, scale=4),
    FRAM: M((206, 222, 214), .7, dirt=.7, bump=.2), GLAS: M((120, 214, 206), 1.2, .15, .4, 40, dirt=.2, bump=0), STAM: M((150, 40, 92), .5, dirt=.6, bump=.3), THRN: M((226, 200, 130), .3, dirt=.4, bump=.1)}
def film_bloom():
    F = []; add = lambda name, x=0, y=0, **k: F.append((name, x, y, k)); F.append(('gone', 0, 0, None)); s3 = lambda i: S(i*2*PI/3)
    for i in range(3): add('shut', op=.04+.04*s3(i), sway=s3(i))
    for o in (.3, .68): add('open', op=o, sway=.3)
    for i in range(3): add('wide', op=.96+.06*s3(i), sway=s3(i), gape=.15, puff=.1)
    for g, p in ((.6, .5), (1., 1.)): add('spit', op=1.04, gape=g, puff=p)
    for w in ((-52, 4, 52), (-40, 20, 58), (-36, 44, 8), (-36, 45, 2)): add('whip', op=.12, whip=w, sway=-.6)
    for i in range(3): add('stun', op=1., gape=.9, droop=.7+.2*s3(i), sway=s3(i)*.8, puff=.2)
    for i in range(5): add('die', op=.95-.05*i, wilt=.2*(i+1), droop=.8+.12*i, gape=.9-.2*i, sway=.3*S(i), whip=(-44, 20+i*3, max(1, 22-i*6)))
    return F


# ------------------------------------------------------------ 6 THE SMELTER, a man of slag built round a furnace
ROCK, ROC2, LAVA, GRAT, IRO, STAK, HAMM, RIVT, HEAT = range(1, 10)
def smelter(ph=None, arm=(0, 0, 0), arm2=(0, 0, 0), door=0., lean=0., hunch=0., kneel=0., heat=1., crumble=0., stack=1.):
    """arm: where the hammer goes, from its rest; door: how far the furnace is open; kneel, crumble: 0..1"""
    m = Model(); m.sc = 1.2; p = (ph or 0)*2*PI; run = ph is not None; bob = abs(S(p))*2.5 if run else 0; z = 31+bob-kneel*13-crumble*13; sway = S(p)*3 if run else 0
    m.parts = [(sway, 15+lean, z+2, 12), (sway*1.4, 8+lean*1.4, z+27-hunch*5, 9), (sway, 3+lean, z+10, 17)]
    for s in (1, -1):                                       # legs like cooling towers
        up = max(0, S(p)*s)*7 if run else 0; ft = V(s*(16+crumble*4), 5+(kneel*8 if s > 0 else -kneel*3), up); m.k = 2; m.limb(ROCK, [V(s*12+sway, 0, z-12), V(s*15+sway*.5, 3, max((z-12)*.5+up, 7)), ft+V(0, 0, 6)], 10.4, 9.4); m.k = 0; m.box(IRO, ft+V(0, 3, 3), (11, 12, 3.4), .8); [m.ell(RIVT, ft+V(x, 14.4, 3.2), 1.5) for x in (-7, 0, 7)]; m.tor(IRO, ft+V(-s, -2, 11), 10, 1.8)
    m.k = 4; m.ell(ROCK, (sway, lean*.5, z), (23, 16, 17)); m.ell(ROCK, (sway*1.3, lean-2, z+15), (26, 15, 12)); m.k = 0
    # the furnace in its belly
    fx = V(sway, 13+lean*.8, z+1); m.k = .6; m.cyl(IRO, fx, 14, 5, tilt=66, rnd=1.4); m.k = 0; fo = fx+V(0, 5.4, 2.2); m.cyl(LAVA, fo+V(0, -1.2, -.6), 10.8, 1.6, tilt=66)
    for k in range(5):                                      # bars: they swing down when it opens
        x = -8+k*4; m.cap(GRAT, fo+V(x, .8, 8-door*13), fo+V(x, 2+door*8, -8.4-door*7), 1.45, 1.45)
    m.tor(GRAT, fo+V(0, .2, 0), 12, 1.8, tilt=66); [m.ell(RIVT, fo+V(12.4*S(a), 1+5*C(a)*.4, 11.4*C(a)), 1.4) for a in np.arange(8)*PI/4+.4]
    if door > .5: m.ell(HEAT, fo+V(0, 3, -1), (8, 4, 7))
    # head: a ladle with two slits
    h = V(sway*1.5, 7+lean*1.4+hunch*5, z+28-hunch*7-crumble*5); m.push(h, tilt=-lean*1.2-hunch*20); m.k = 1; m.ell(IRO, (0, 0, 0), (9.6, 9, 9)); m.k = 0; m.tor(GRAT, (0, 0, 3.4), 9.4, 1.7); m.box(IRO, (0, 7.4, -4), (6.4, 2.6, 4), .8)
    for s in (1, -1): m.box(LAVA, (s*4.2, 8.6, 1), (2.7, 1.2, 1.3), .4, roll=s*18); spike(m, ROC2, (s*8, -2, 5), (s*15, -4, 13), 3.4)
    for k in (-1, 0, 1): m.box(HEAT if heat > .5 else GRAT, (k*3.2, 9.9, -4), (.8, .6, 2.6), .2)
    m.pop()
    for x, y, r, ln in ((-13, -11, 4.8, 22), (2, -14, 5.6, 28), (15, -10, 4.4, 18)):      # chimneys
        b = V(x+sway, y+lean*.4, z+20); t = b+V(x*.12, -2, ln*(1-crumble*.6)*stack); m.cap(STAK, b, t, r, r*.86); m.tor(IRO, t, r, 1.5); m.ell(LAVA if heat > .3 else GRAT, t+V(0, 0, 1), (r*.75, r*.75, 1.4+2.4*heat))
    for s, D in ((-1, arm), (1, arm2)):                     # shoulders of slag, arms; the left one is a drop hammer
        sh = V(s*27+sway*1.3, lean, z+17-crumble*6); m.k = 2; m.ell(ROCK, sh, (12, 12, 11)); m.k = 0; [spike(m, ROC2, sh+V(s*x, y, 5), sh+V(s*(x+7), y-3, 15-abs(y)*.4), 4.2) for x, y in ((0, 4), (4, -4), (-5, -2))]
        hd = V(s*41, 21, max(13, z-17))+V(*D); hd[2] = max(hd[2], 8); el = (sh+hd)/2+V(s*8, -5, 4+max(0, D[2])*.1); m.k = 1; m.cap(ROCK, sh, el, 8.6, 7.4); m.cap(ROC2, el, hd, 7.4, 7.6); m.k = 0; m.parts.append((*hd, 11))
        if s < 0: m.push(hd, tilt=min(60, max(-10, D[2]*.9))); m.box(HAMM, (0, 3, -1), (13, 11, 9), 1.4); m.box(IRO, (0, 3, -9), (14.4, 12.4, 2.4), .6); m.box(LAVA, (0, 14.2, -1), (8, .7, 1.4), .3); [m.ell(RIVT, (x, 14.6, 5), 1.6) for x in (-9, 9)]; m.pop()
        else:
            m.k = 1; m.ell(ROC2, hd, (9.6, 9, 8)); m.k = 0
            for k in range(3): a = (k-1)*.8; q = hd+V(9*S(a), 6*C(a), -1); m.limb(IRO, [q, q+V(5*S(a), 6*C(a), 1), q+V(3*S(a), 9*C(a), -6)], 3.4, 1.6)
    return m
SMAT = {ROCK: M((92, 72, 82), .3, dirt=1.3, bump=1.4, scale=6, rim=.1, vein=(255, 120, 30), crack=.055), ROC2: M((66, 54, 68), .3, dirt=1.2, bump=1.2, scale=5, rim=.1, vein=(255, 150, 50), crack=.04), LAVA: M((255, 150, 40), 0, 1.), GRAT: M((58, 52, 62), .6, dirt=.7, bump=.3), IRO: M((140, 126, 128), .9, dirt=1., bump=.4, gloss=26, scale=6), STAK: M((128, 72, 54), .4, dirt=1.1, bump=.5), HAMM: M((168, 164, 174), 1., dirt=.9, bump=.3, gloss=28),
    RIVT: M((236, 214, 170), .9, dirt=.2, bump=0), HEAT: M((255, 236, 150), 0, 1.)}
def film_smelter():
    F = []; add = lambda name, x=0, y=0, **k: F.append((name, x, y, k)); F.append(('gone', 0, 0, None)); s4 = lambda i: S(i*PI/2)
    for i in range(4): add('idle', lean=s4(i), hunch=.15+.1*s4(i), arm=(0, 1, 2*s4(i)), arm2=(0, 0, -2*s4(i)), heat=.8+.2*s4(i))
    for i in range(4): add('walk', x=4*(i & 1), ph=i/4, arm=(3*s4(i), 5*s4(i), 3), arm2=(3*s4(i), -5*s4(i), 3))
    for d, ln in (((6, -14, 34), -4), ((12, -10, 52), -7), ((12, 14, -6), 7), ((12, 15, -9), 9), ((4, 6, 4), 3)): add('slam', arm=d, lean=ln, arm2=(2, -4, 4), hunch=.3 if ln > 0 else 0, heat=1.2)
    for d, ln in ((.3, -2), (.7, -4), (1., -3), (1., -5)): add('vent', door=d, lean=ln, arm=(-4, -8, 12), arm2=(4, -8, 12), heat=1.4)
    for d, ln in (((2, -8, 30), -4), ((-10, 14, 20), 5)): add('throw', arm2=d, lean=ln)
    for i in range(3): add('stun', kneel=.9, door=.9+.1*S(i*2.1), lean=5, hunch=.8+.15*S(i*2.1), arm=(6, 4, -8), arm2=(-6, 6, -8), heat=.4)
    for i in range(5): add('die', kneel=.9, crumble=.18*(i+1), lean=5+i, hunch=1., door=1., arm=(4-i*2, 4+i, -8), arm2=(-4+i*2, 6+i, -8), heat=max(0, .5-.15*i), stack=1-.12*i)
    return F


# ------------------------------------------------------------ 7 HALE'S WALKER: the director himself, behind glass
WHIT, NAVY, GOLD, STEE, DRK, GLS, SUIT, SKN, REDL, FLSH, TIE = range(1, 12)
def walker(ph=None, crouch=0., air=0., turn=0., gun=0., fire=0, pod=0., open_=0., wreck=0., tilt=0., legs=1.):
    """crouch: knees bent; gun: 0 down, 1 levelled; pod: hatches of the rockets; open_: the canopy; wreck: 0..1"""
    m = Model(); m.sc = 1.22; run = ph is not None; p = (ph or 0)*2*PI; bob = abs(S(p))*2 if run else 0; z = 36+air-crouch*14+bob-wreck*10; sx = S(p)*2.5 if run else 0
    m.parts = [(sx, 15, z+7, 11), (sx, 2, z+8, 16), (-29, 12, z+2+gun*2, 9), (28, 2, z+18, 11)]
    for s in (1, -1):                                       # legs that bend backwards
        up = max(0, S(p)*s)*8 if run else 0; ft = V(s*(20+crouch*5+wreck*5), 8-(4 if run else 0)*s*C(p), up+air*.75); hip = V(s*13+sx, -2, z-8); kn = V(s*(22+crouch*4), -14-crouch*5, (z-8+ft[2])*.56+4+up*.4); an = ft+V(0, -3, 7)
        m.k = 0; m.ell(STEE, hip, 6.4); m.cap(NAVY, hip, kn, 5.2, 4.2); m.cap(GOLD, pt(hip, kn, .3), pt(hip, kn, .7), 5.4, 4.8); m.ell(STEE, kn, 5); m.cap(STEE, kn, an, 3.4, 4.4); m.cap(WHIT, pt(kn, an, .25)+V(0, 1.5, 0), pt(kn, an, .9)+V(0, 1.5, 0), 4.4, 5.2)
        m.box(DRK, ft+V(0, 2, 2.4), (8, 11, 2.4), .8); m.box(WHIT, ft+V(0, 0, 5.6), (6, 7.4, 2), .8); [m.box(STEE, ft+V(x, 13, 2), (2, 4, 2), .5) for x in (-5, 5)]
    m.push((sx, 0, z), tilt=-tilt-wreck*16, roll=wreck*9+sx*.8, yaw=turn)
    m.k = 1.2; m.ell(NAVY, (0, -5, 5), (19, 15, 11)); m.box(WHIT, (0, -4, 11), (17, 13, 5.4), 2.2); m.k = 0; m.box(GOLD, (0, -3, 5.6), (19.6, 14, 1.3), .5); m.box(DRK, (0, 4, -4), (12, 8, 4), 1.4)
    for s in (1, -1): m.box(WHIT, (s*15, 7, 6), (4, 7, 7), 1.2, yaw=s*16); m.ell(REDL, (s*15.6, 14.4, 9), (2.2, 1.6, 1.8)); m.box(STEE, (s*9, -17, 13), (4, 3, 7), .8); m.ell(FLSH, (s*9, -20.4, 13), (2.6, 1, 4.4))
    # the cockpit, and the man
    m.box(DRK, (0, 9, 6), (9.6, 7, 6), 1.2); m.push((0, 13+open_*2, 5)); m.ell(SUIT, (0, -1, -1), (6.4, 4, 5)); m.box(TIE, (0, 3, -1.6), (1, .6, 3.4), .2); m.box(MASK_W, (0, 2.6, 0), (2.4, .5, 3), .2); m.ell(SKN, (0, .6, 6.4), (3.6, 3.4, 4.2)); m.ell(DRK, (0, -.6, 9.2), (3.8, 3.4, 2.2)); [m.ell(DRK, (s*1.4, 3.7, 6.8), (.8, .5, .6)) for s in (1, -1)]; m.pop()
    if open_ < .4: m.ell(GLS, (0, 12, 8), (10.6, 8.4, 9.6)) if open_ < 0 else [m.cap(GOLD, (s*10, 14, 3), (s*8.6, 11, 17), 1.2, 1.2) for s in (1, -1)]; m.box(GOLD, (0, 10, 17.4), (9, 1.4, 1.2), .4); m.box(GLS, (0, 19, 4), (9, .7, 3.4), .3, tilt=-20)
    else: m.push((0, 4, 17), tilt=62); m.box(GLS, (0, 7, 0), (9, 8, .8), .4); m.tor(GOLD, (0, 7, .4), 8.4, 1.1); m.pop()
    m.cap(GOLD, (0, -8, 16), (0, -10, 27), 1., .7); m.ell(REDL, (0, -10, 28), 1.9)
    # left arm: a gun with six barrels
    m.push((-27, 6, 6), tilt=-18+gun*14); m.k = .6; m.ell(NAVY, (2, -2, 0), 7.4); m.k = 0; m.cyl(WHIT, (0, 6, -1), 7.6, 6, tilt=90); m.tor(GOLD, (0, 11.6, -1), 7.4, 1.3, tilt=90)
    for k in range(6): a = k*PI/3+fire*.5; q = V(4.2*S(a), 12, -1+4.2*C(a)); m.cap(STEE, q, q+V(0, 13, 0), 1.7, 1.7)
    m.tor(DRK, (0, 21, -1), 5.4, 1.2, tilt=90)
    if fire: m.ell(FLSH, (0, 28, -1), (4+fire*2, 5, 4+fire*2)); [spike(m, FLSH, (0, 27, -1), (11*S(a), 33, -1+11*C(a)), 2.4) for a in np.arange(5)*2*PI/5+fire]
    m.pop()
    # right shoulder: a box of rockets
    m.push((27, -1, 14), tilt=-8, roll=-4); m.box(NAVY, (0, 0, 0), (9.4, 10, 8.4), 1.2); m.box(GOLD, (0, 0, 8.4), (9.8, 10.4, 1), .4)
    for i in (-1, 1):
        for k in (-1, 1): m.cyl(DRK, (i*4.4, 10, k*3.8), 3.2, 1, tilt=90); (m.ell(REDL, (i*4.4, 11.6, k*3.8), (2.2, 2.8, 2.2)) if pod > .5 else None)
    if pod > .2: m.box(WHIT, (0, 11, 13), (9.4, 1.2, 5), .4, tilt=-70)
    else: m.box(WHIT, (0, 10.6, 0), (9, 1.2, 8), .4)
    m.pop(); m.pop(); return m
MASK_W = 12
WMAT = {WHIT: M((216, 222, 232), .8, dirt=.7, bump=.15, gloss=30, scale=8), NAVY: M((52, 74, 134), .8, dirt=.8, bump=.2, gloss=28, scale=7), GOLD: M((230, 178, 74), 1., dirt=.5, bump=.1, gloss=26), STEE: M((132, 140, 158), 1., dirt=.8, bump=.2, gloss=30), DRK: M((34, 34, 48), .5, dirt=.5, bump=.1), GLS: M((120, 220, 236), 1.3, .25, .5, 40, dirt=.1, bump=0), SUIT: M((44, 40, 58), .3, dirt=.4, bump=.1), SKN: M((236, 180, 142), .4, .08, dirt=.2, bump=0),
    REDL: M((255, 72, 56), 0, 1.), FLSH: M((255, 220, 110), 0, 1.), TIE: M((206, 40, 52), .2, .2, dirt=0, bump=0), MASK_W: M((240, 240, 240), .2, .1, dirt=0, bump=0)}
def film_walker():
    F = []; add = lambda name, x=0, y=0, **k: F.append((name, x, y, k)); F.append(('gone', 0, 0, None)); s3 = lambda i: S(i*2*PI/3)
    for i in range(3): add('idle', crouch=.1+.06*s3(i), gun=.3)
    for i in range(4): add('walk', x=4*(i & 1), ph=i/4, crouch=.1, gun=.3)
    for i in (1, 2): add('gat', gun=1., fire=i, crouch=.2, tilt=3*(i-1))
    for q in (.3, 1.): add('pod', pod=q, crouch=.3, tilt=-6*q)
    add('jump', crouch=.9); add('jump', air=24, crouch=-.1); add('jump', air=62, crouch=.2); add('land', crouch=1.); add('land', crouch=.6)
    for i in range(3): add('stun', crouch=1.05, open_=.6+.4*(i > 0), tilt=12+2*s3(i), gun=0, turn=3*s3(i))
    for i in range(5): add('die', crouch=1.05, open_=1., wreck=.2*(i+1), tilt=10+i*3)
    return F


# ------------------------------------------------------------ 8 THE CLIMBER, a spider with a cable car for a belly
SHEL, SHL2, LEGB, TIPP, CAB, CAB2, WINL, EYES, JAWS, SILK, SHAD = range(1, 12)
def climber(ph=None, crouch=0., air=0., rear=0., spin=0., curl=0., hot=1., shadow=0.):
    """rear: front legs up; spin: the threads at its mouth; curl: legs drawn in, dead; shadow: only the dark patch of something high above"""
    m = Model(); m.sc = 1.15
    if shadow: m.ell(SHAD, (0, 0, 0), (40*shadow, 26*shadow, .7)); [m.cap(SHAD, (0, 0, 0), (s*66*shadow, y*shadow, 0), .8, .6) for s in (1, -1) for y in (-22, -6, 10, 26)]; m.parts = []; return m
    run = ph is not None; p = (ph or 0)*2*PI; z = 25-crouch*11+air-curl*13+(1.5*abs(S(p)) if run else 0); m.parts = [(0, 21-rear*3, z+3+rear*9, 11), (0, -13, z+10-crouch*3, 18), (0, 7, z+5, 10)]
    # the car: red and cream, lit windows, its cable wheels still on top
    m.push((0, -15, z+11-crouch*3), tilt=6-rear*9); m.k = 1.5; m.box(CAB, (0, 0, 0), (19, 14, 10.4), 4.4); m.k = 0; m.box(CAB2, (0, 0, 4.6), (19.6, 14.6, 3.6), 2.4); m.box(CAB, (0, 0, 9.8), (17, 12, 2.4), 1.8)
    for x in (-12, -4, 4, 12): m.box(WINL, (x, 14.4, 4.4), (3., .8, 2.7), .5)
    for y in (-7, 2): m.box(WINL, (19.4, y, 4.4), (.8, 3.2, 2.7), .5); m.box(WINL, (-19.4, y, 4.4), (.8, 3.2, 2.7), .5)
    m.cap(LEGB, (0, -9, 11), (0, 7, 16), 2.4, 2.4); [m.tor(TIPP, (0, y, 17), 4.2, 1.5, roll=90) for y in (-8, 4)]; m.k = 2
    for x, y, zz, r in ((-14, 6, -5, 8), (13, 7, -6, 8.6), (0, 10, -8, 8), (-8, -12, -5, 7), (10, -11, -4, 7), (18, -3, 9, 4.6), (-17, -8, 9, 5)): m.ell(SHL2, (x, y, zz), (r, r*.9, r*.8))       # flesh that grew round it
    m.k = 0; m.pop()
    m.k = 3; m.ell(SHEL, (0, 7, z+3), (13.5, 11, 9)); m.ell(SHEL, (0, 19-rear*3, z+3+rear*9), (10.5, 9, 8)); m.k = 0; hd = V(0, 20-rear*3, z+3+rear*9)
    for x, y, zz, r in ((3, 8.4, 3.4, 2.5), (8, 6.2, 4.6, 1.9), (4.6, 7, 7.4, 1.7), (9.4, 2.6, 7.6, 1.4)): [m.ell(EYES, hd+V(s*x, y, zz), r*(.6+.4*hot)) for s in (1, -1)]
    for s in (1, -1): b = hd+V(s*5, 7, -4); t = b+V(s*(3+spin*4), 6, -3); m.cap(JAWS, b, t, 3.4, 2.8); spike(m, TIPP, t, t+V(-s*(3-spin*5), 4, -7), 2.4); spike(m, SHL2, (s*7, 2, z+10), (s*13, -2, z+19), 3); spike(m, SHL2, (s*3, 9, z+10), (s*5, 7, z+18), 2.4)
    if spin: m.ell(SILK, hd+V(0, 12, -5), 3+spin*3); [m.cap(SILK, hd+V(0, 12, -5), hd+V(9*S(a), 16+3*C(a), -5+9*C(a)), 1., .5) for a in np.arange(6)*PI/3]
    for s in (1, -1):                                       # eight long legs
        for i, (y0, x, y, h) in enumerate(((13, 42, 36, 25), (8, 60, 14, 29), (2, 60, -9, 29), (-4, 46, -27, 27))):
            a = p+i*PI*.5+(PI*.5 if s > 0 else 0); dx = S(a)*7 if run else 0; up = max(0, C(a))*7 if run else 0; q = rear*(1 if i == 0 else .15 if i == 1 else 0); cx = 1-curl*.52+crouch*.10
            hip = V(s*9, y0, z+3); ft = V(s*x*cx+dx, y*(1-curl*.4)+q*2, .8+up+air*.8+q*38); kn = V(s*x*.56*cx+dx*.5, (y0+y)*.5-2, z+h-crouch*3-curl*6+q*17+up*.5); m.limb(LEGB, [hip, kn], 4.2, 3.2); m.cap(SHL2, pt(hip, kn, .5)+V(0, 0, 1), kn, 3.6, 4.0); m.ell(SHEL, kn, 4.4); m.cap(LEGB, kn, pt(kn, ft, .62), 3.2, 2.2); spike(m, TIPP, pt(kn, ft, .55), ft, 2.7); spike(m, SHL2, kn, kn+V(s*3, -2, 9), 2.4)
            if i == 0: m.parts.append((*pt(kn, ft, .7), 7))
    return m
LMAT = {SHEL: M((56, 78, 112), .8, dirt=1.1, bump=.7, scale=4, rim=.2, gloss=26), SHL2: M((96, 134, 164), .7, dirt=1., bump=.6, scale=4, rim=.15), LEGB: M((44, 54, 86), .7, dirt=.9, bump=.5, rim=.2), TIPP: M((236, 240, 246), .9, dirt=.4, bump=.1, gloss=28), CAB: M((206, 58, 48), .8, dirt=.8, bump=.15, gloss=30, scale=8), CAB2: M((240, 222, 184), .6, dirt=.7, bump=.1), WINL: M((255, 226, 130), 0, 1.), EYES: M((255, 96, 160), 0, 1.),
    JAWS: M((150, 60, 96), .7, dirt=.8, bump=.4), SILK: M((226, 246, 255), 0, .8), SHAD: M((6, 8, 20), 0, 0, 0, dirt=0, bump=0)}
def film_climber():
    F = []; add = lambda name, x=0, y=0, **k: F.append((name, x, y, k)); F.append(('gone', 0, 0, None)); s3 = lambda i: S(i*2*PI/3)
    for i in range(3): add('idle', crouch=.12+.12*s3(i), rear=.05)
    for i in range(4): add('walk', x=4*(i & 1), ph=i/4)
    add('jump', crouch=1.); add('jump', air=22, crouch=-.2); add('jump', air=58, crouch=-.2); add('shadow', shadow=.5); add('shadow', shadow=.95); add('land', crouch=1.1); add('land', crouch=.6)
    for r, sp in ((.6, .2), (1., 1.), (.8, .5)): add('spit', rear=r, spin=sp)
    for r in ((1.2, .1), (-.1, 0), (0, .1)): add('stab', rear=max(0, r[0]), crouch=.5 if r[0] < 0 else 0)
    for i in range(3): add('stun', crouch=.95, curl=.25+.08*s3(i), hot=.3, rear=.1*s3(i))
    for i in range(4): add('die', crouch=.95, curl=.3+.22*i, hot=max(0, .3-.1*i))
    return F


# ------------------------------------------------------------ 9 THE CALLER: a dish that listens, a brain that sings; and what steps out of it
BRAN, BRN2, IRIS, PUPI, DISH, DSH2, SPAR, TEND, POD, PODG, NODE = range(1, 12)
def caller(pulse=0., eye=.6, look=(0, 0), sing=0., arms=0., crack=0., drop=0.):
    """pulse: how the brain swells; eye: how far it is open; sing: how bright the ring is; crack: 0..1 it comes apart"""
    m = Model(); m.sc = 1.22; o = V(0, 4+drop*5, 31-drop*13); m.parts = [(0, 17+drop*5, 31-drop*13, 12), (0, 4, 42-drop*12, 16), (-46, 14, 14, 9), (46, 14, 14, 9)]
    # the dish: petals of steel round it, some bent away
    m.push(o+V(0, -9, 4), tilt=30-drop*22)
    for i in range(12):
        a = i*30+15; b = math.radians(a); k = crack*(9+(i*7 % 5)*4) if i % 2 else crack*4; m.push((0, 0, 0), roll=a); m.box(DISH if i % 2 else DSH2, (0, -4+k*.4, 24+k), (6.4, 1.3, 9), .8, tilt=-26-k); m.box(SPAR, (0, -5.4, 20+k*.5), (.9, 1.4, 14), .4, tilt=-26); m.ell(NODE, (0, .4, 32.5+k), (1.7+sing*1.3, 1.4, 1.7+sing*1.3)) if i % 2 == 0 else None; m.pop()
    m.tor(SPAR, (0, -3, 0), 19, 1.8, tilt=90); m.tor(NODE, (0, 0, 0), 16.4, .7+sing*1.6, tilt=90); m.pop()
    r = 14+pulse*1.6; m.k = 1.4; m.ell(BRAN, o, (r*1.08, r, r))      # the brain
    for i in range(9): a = i*2*PI/9; m.ell(BRN2 if i % 2 else BRAN, o+V(r*.74*S(a), r*.4, r*.74*C(a)+2), (5.8+pulse, 5.4, 5.8+pulse))
    m.k = 0; e = o+V(0, r*.93, 0); m.ell(PODG, e+V(0, -2, 0), (8.6, 5.4, 8.2)); m.ell(IRIS, e+V(look[0]*3, 2, look[1]*2), (5.4, 3.4, 5.4)); m.ell(PUPI, e+V(look[0]*4, 5, look[1]*2.6), (1.7, 1.5, 3.8)); lid = 1-eye
    if lid > .05: m.ell(BRN2, e+V(0, -1.4, 6*(1-lid)+1.4), (9.6, 7.4, 8.4*lid+.8)); m.ell(BRN2, e+V(0, -1.4, -6*(1-lid)-1.4), (9.6, 7.4, 6*lid+.8))
    for s in (1, -1):
        for i in range(4):                                  # what holds it up, and drinks through
            a = .5+i*.62; b = o+V(s*r*S(a)*.8, 2, -r*C(a)*.8); f = V(s*(12+i*13), 16-i*7+drop*2, 1); q = (b+f)/2+V(s*(7+3*S(pulse*3+i)), 3, 5+i*2); m.k = 1; m.limb(TEND, [b, q, f], 4.2-i*.3, 2.6); m.k = 0; m.ell(BRN2, f, (6, 5, 2.6))
        u = V(s*46, 12, 1); m.k = 1; m.ell(TEND, u+V(0, 0, 5), (9.6, 8.4, 7)); m.k = 0; m.ell(POD, u+V(0, 1, 14), (8.4, 7.6, 11.5)); m.ell(PODG, u+V(0, 4.6, 14+arms), (5, 5, 7.6)); [spike(m, SPAR, u+V(9*S(a), 7*C(a), 5), u+V(8*S(a), 7*C(a), 24+arms*4), 2) for a in (-1.7, -.9, .9, 1.7)]       # two pods beside it
        T = [o+V(s*r, -2, 4), V(s*31, 0, 41+arms*8), V(s*47, 9, 47+arms*15), V(s*43, 19, 37+arms*17)]; m.limb(TEND, T, 3.8, 1.6); [spike(m, SPAR, pt(T[k], T[k+1], .5), pt(T[k], T[k+1], .5)+V(s*3, 0, 7), 1.7) for k in range(3)]
    return m
KMAT = {BRAN: M((214, 92, 132), .8, dirt=.9, bump=.8, scale=3.5, gloss=22, vein=(90, 230, 220), crack=.02), BRN2: M((158, 58, 112), .8, dirt=.9, bump=.8, scale=3.5, gloss=22), IRIS: M((90, 255, 220), 0, 1.), PUPI: M((10, 14, 30), 1., 0, dirt=0, bump=0), DISH: M((206, 212, 222), .9, dirt=.8, bump=.15, gloss=28), DSH2: M((150, 160, 180), .9, dirt=.8, bump=.15, gloss=28), SPAR: M((236, 206, 180), .5, dirt=.6, bump=.2), TEND: M((108, 48, 98), .7, dirt=1., bump=.7),
    POD: M((120, 60, 110), .8, dirt=.8, bump=.5), PODG: M((190, 255, 236), 0, .9), NODE: M((120, 255, 230), 0, 1.)}
def film_caller():
    F = []; add = lambda name, x=0, y=0, **k: F.append((name, x, y, k)); F.append(('gone', 0, 0, None)); s4 = lambda i: S(i*PI/2)
    for i in range(4): add('idle', pulse=.4*s4(i), eye=.45, look=(s4(i)*.7, 0), arms=.3*s4(i+1))
    for i, sg in enumerate((.5, 1., 1.5, 1.)): add('sing', pulse=.5+.5*(i & 1), eye=1., sing=sg, arms=.8+.3*(i & 1))
    for i in range(3): add('shut', pulse=.3*S(i*2.1), eye=.02, arms=-.3+.1*S(i*2.1))
    for i in range(3): add('stun', eye=1., look=(S(i*2.1), -.6), drop=.6+.1*S(i*2.1), arms=-.8, crack=.15)
    for i in range(5): add('die', eye=1-.18*i, look=(0, .8), drop=.7+.06*i, crack=.25+.2*i, arms=-1+.1*i, pulse=1.-.4*i, sing=max(0, 1-.4*i))
    return F
BODY, BOD2, GLOW, FACE, WING, WNG2, EDGE, CLAWS, VEIL = range(1, 10)
def voice(hover=0., lean=0., arms=(0., 0.), fwd=(0., 0.), wing=0., veil=0., fall=0., hot=1.):
    """a thin tall figure with wings of dish steel. arms: raised -1..1; fwd: reaching; wing: spread; fall: 0..1"""
    m = Model(); m.sc = 1.3; z = 20+hover*3-fall*19; bow = fall*22; m.parts = [(lean*4, 4+fall*6, z+44-fall*22, 9), (lean*2, 4, z+27-fall*10, 11), (0, 0, z+8, 8)]
    m.push((0, 0, z), roll=lean*13, tilt=-bow)
    for s in (1, -1):                                       # wings: long plates like feathers
        for i in range(6):
            a = 28+i*23+wing*(6+i*5)-fall*18; m.push((s*4, -6, 33), roll=s*a, tilt=5); ln = 34-i*2.6; m.box(WING if i % 2 else WNG2, (0, 0, 6+ln*.5), (3.7, .9, ln*.5), .6, roll=s*2); m.cap(EDGE, (0, .4, 5), (0, .4, 6+ln), .7+.5*hot*(i % 2), .4); m.pop()
    for i in range(7): a = i*2*PI/7; q = V(5*S(a), 3.6*C(a), 14); f = V((9+3*S(i*2+veil*3))*S(a)-lean*7, 7*C(a)-3, -7-3*(i % 2)-3*S(i*3+veil*2)); m.limb(VEIL, [q, (q+f)/2+V(2*S(a), 1, 0), f], 4, 1.2)      # the lower half is a veil
    m.k = 2; m.limb(BODY, [(0, 0, 13), (0, 1.5, 22), (0, 0, 31)], 5.4, 7.2); m.ell(BODY, (0, 1, 33), (10, 6.4, 5.6)); m.k = 0; m.ell(GLOW, (0, 7.2, 29), (3.6*hot+.4, 2, 5*hot+.4)); [m.cap(BOD2, (s*1.6, 6, 24+k*3.6), (s*8.4, 3.4, 26+k*3.8), 1.1, .8) for s in (1, -1) for k in range(3)]
    m.k = 1; m.cap(BODY, (0, 0, 36), (0, 2, 42), 3, 3); m.k = 0; m.push((0, 3, 46), sc=1.12); m.k = 1; m.ell(FACE, (0, 0, 0), (6.6, 6.4, 8.4)); m.ell(BOD2, (0, -3, 3), (7.4, 6, 8)); m.k = 0
    for s in (1, -1): m.ell(GLOW, (s*2.9, 5.6, .8), (2.1, 1.3, .9*hot+.4), roll=s*20); spike(m, SPAR2, (s*5, -2, 7), (s*13, -5, 17), 2.4); spike(m, SPAR2, (s*2, -2, 9), (s*5, -5, 23), 2.2)
    m.box(BOD2, (0, 5.4, -4.6), (.6, .8, 2.6), .2); m.pop()
    for s, u, f in ((-1, arms[0], fwd[0]), (1, arms[1], fwd[1])):
        sh = V(s*10, 1, 34); el = sh+V(s*(11+abs(u)*2), 2+f*6, -9+u*14); wr = el+V(s*(6-f*9), 6+f*14, -5+u*17-f*2); m.k = .8; m.cap(BODY, sh, el, 3.2, 2.5); m.cap(BOD2, el, wr, 2.6, 2.1); m.k = 0
        for k in range(4): d = V(s*(k-1.5)*3, 5+f*4, -8+u*9); spike(m, CLAWS, wr, wr+d, 1.6)
        g = m.T+m.R@(wr*m.sc); m.parts.append((g[0]/m.sc, g[1]/m.sc, g[2]/m.sc, 7))
    m.pop(); return m
SPAR2 = 10
VMAT = {BODY: M((96, 60, 122), .8, dirt=.8, bump=.4, scale=4, rim=.3, gloss=24), BOD2: M((58, 38, 92), .8, dirt=.8, bump=.4, rim=.3), GLOW: M((130, 255, 226), 0, 1.), FACE: M((240, 232, 226), .7, dirt=.3, bump=.05), WING: M((214, 220, 230), 1., .05, dirt=.7, bump=.1, gloss=30), WNG2: M((150, 162, 188), 1., dirt=.7, bump=.1, gloss=30), EDGE: M((110, 246, 226), 0, .9), CLAWS: M((250, 240, 226), .7, dirt=.2, bump=0), VEIL: M((206, 74, 122), .6, .1, dirt=.8, bump=.4), SPAR2: M((240, 196, 160), .5, dirt=.5, bump=.1)}
def film_voice():
    F = []; add = lambda name, x=0, y=0, **k: F.append((name, x, y, k)); F.append(('gone', 0, 0, None)); s4 = lambda i: S(i*PI/2)
    for i in range(4): add('idle', hover=s4(i), wing=.2+.25*s4(i), arms=(-.1+.15*s4(i), -.1-.15*s4(i)), veil=i*1.57)
    for i in range(2): add('dash', lean=.9+.15*i, wing=-.6, arms=(-.4, .3), fwd=(0, .5), veil=i*2., hover=.5)
    for a, f, w in ((.8, 0, .7), (1.2, 0, 1.1), (.2, 1., .3), (.3, .9, .5)): add('cast', arms=(a, a), fwd=(f, f), wing=w, hover=1., hot=1.2)
    for a, f, l in ((1.2, 0, .5), (-.1, 1., -.6)): add('claw', arms=(a, -.2), fwd=(f, 0), lean=l, wing=.2)
    for i in range(3): add('stun', fall=.5+.06*S(i*2.1), arms=(-.7, -.7), wing=-.8, hot=.4+.4*(i & 1), veil=i)
    for i in range(5): add('die', fall=.55+.11*i, arms=(-.6-.1*i, -.6), wing=-.8-.35*i, hot=max(.01, .8-.2*i), lean=.2*i)
    return F
