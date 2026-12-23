"""Cole Brandt and Mara Quill, photographed for every pair of run direction and gun direction."""
import math, sys
import numpy as np
from rt import Model, Mat, shoot, pixels, rot

ARM, CLOTH, DARK, STEEL, SKIN, GLOW, HAIR, PLATE, HELM = range(9)
MATS = {
    ARM:   Mat((1, 2, 3), .33, .60, 1.0),
    PLATE: Mat((2, 3, 3), .30, .52, 1.15),
    CLOTH: Mat((1, 1, 2), .22, .46, .9),
    DARK:  Mat((1, 1, 2), .40, .80, 1.0),
    STEEL: Mat((1, 5, 7), .24, .86, 1.5),
    SKIN:  Mat((6, 6, 7), .15, .97, 2.6),
    GLOW:  Mat((6, 6, 7), .10, .62, 3.0),
    HELM:  Mat((1, 2, 3), .40, .80, 1.0),
    HAIR:  Mat((6, 6, 7), .30, .80, 1.0),
}
PAL = {  # rgb of colours 1..3 and 5..7
    'cole': [(12, 20, 20), (62, 116, 62), (166, 214, 116)],
    'mara': [(12, 14, 34), (52, 92, 176), (138, 196, 248)],
    'over': [(118, 124, 146), (244, 160, 84), (255, 246, 206)],
}
W, H, AX, AY = 32, 32, 16, 27


def legs(m, who, phase, moving, crouch=0.):
    """legs facing south; phase 0..1 of a running step pair"""
    hw = 2.0 if who == 'cole' else 1.7; hip = 8.6-crouch
    for s in (1, -1):
        a = 2*math.pi*(phase+(0 if s > 0 else .5))
        sw = math.sin(a) if moving else 0; up = max(0., math.cos(a))*3.0 if moving else 0
        fy = 5.0*sw; fz = 1.2+up*.9
        ky = fy*.5+1.6+(1.2 if up else 0); kz = 4.9+up*.7-crouch*.4
        if not moving: ky, fy = 1.0, (.8 if s > 0 else -.6)
        x = s*(hw+.25)
        m.cap(CLOTH, (s*hw*.8, 0, hip), (x, ky, kz), 1.9 if who == 'cole' else 1.6, 1.6 if who == 'cole' else 1.35)
        m.cap(ARM, (x, ky, kz), (x, fy-.3, fz+.8), 1.75 if who == 'cole' else 1.45, 1.5)
        m.ell(PLATE, (x, ky+.9, kz), (1.3, 1.0, 1.3))
        m.ell(ARM, (x, fy+.7, fz), (1.65, 2.6, 1.3))


def torso(m, who, kick=0., gun='rifle', bob=0., lean=0.):
    """from the hips up, gun pointing south"""
    c = who == 'cole'
    m.push((0, 0, 8.2+bob), tilt=-lean)
    m.ell(CLOTH, (0, 0, .6), (3.0 if c else 2.4, 2.1, 1.8))
    m.box(ARM, (0, 0, 4.2), (3.7 if c else 2.9, 2.5 if c else 2.2, 3.0), 1.6)
    m.box(PLATE, (0, 2.0, 4.6), (2.5 if c else 1.9, 1.0, 1.7), .7)
    m.box(ARM, (0, -3.0, 4.6), (2.6 if c else 1.9, 1.5, 2.6), .7)                 # the pack
    m.box(GLOW, (1.2 if c else 0, -4.3, 6.2), (.7, .5, .6), .2)
    for s in (1, -1):                                                              # shoulders
        m.ell(PLATE if c else ARM, (s*(4.9 if c else 3.8), 0, 6.3), (2.3 if c else 1.7, 2.5 if c else 1.9, 1.9 if c else 1.6))
    y = -kick
    if gun:
        gx = 1.9; gz = 4.3
        m.cap(ARM, (4.8 if c else 3.8, .4, 5.4), (4.3 if c else 3.6, 2.6+y, 3.4), 1.5 if c else 1.2, 1.3)
        m.cap(ARM, (4.3 if c else 3.6, 2.6+y, 3.4), (gx+.4, 4.4+y, gz-.2), 1.3, 1.2)
        m.cap(ARM, (-4.8 if c else -3.8, .4, 5.4), (-2.6, 4.2+y, 3.6), 1.5 if c else 1.2, 1.3)
        m.cap(ARM, (-2.6, 4.2+y, 3.6), (gx-.6, 7.4+y, gz-.1), 1.3, 1.2)
        m.box(STEEL, (gx, 5.6+y, gz), (1.05, 4.4, 1.25), .3)
        m.cap(STEEL, (gx, 9+y, gz+.3), (gx, 13.2+y, gz+.3), .85)
        m.box(DARK, (gx, 6.4+y, gz-1.6), (.7, 1.0, 1.5), .2)
    m.push((0, .5, 9.6))
    if c:                                                                          # full helmet with a lit visor
        m.ell(HELM, (0, -.2, .9), (3.5, 3.7, 3.5))
        m.box(DARK, (0, 2.6, -1.6), (2.2, 1.5, 1.2), .8)
        m.ell(GLOW, (0, 1.6, .2), (3.2, 2.9, 1.5))
        m.box(PLATE, (0, -.6, 3.7), (.8, 2.8, .9), .3)
        m.cyl(STEEL, (3.4, -.2, 1.2), 1.0, .7, roll=90)
    else:                                                                          # open face, headset, long fair hair
        m.ell(HAIR, (0, -.8, 1.0), (3.4, 3.4, 3.3))
        m.ell(SKIN, (0, 1.6, -.5), (2.6, 2.3, 2.5))
        m.box(DARK, (1.25, 3.7, .1), (.6, .5, .7), .2); m.box(DARK, (-1.25, 3.7, .1), (.6, .5, .7), .2)
        m.tor(ARM, (0, -.3, 1.7), 3.3, .75, tilt=14)
        m.limb(HAIR, [(0, -3.2, 1.6), (0, -5.2, .2), (0, -5.6, -3.4)], 1.7, .8)
    m.pop(); m.pop()


def figure(who, run, phase, aim, moving=True, kick=0., gun='rifle', duck=0.):
    """run and aim: degrees, 0 south, clockwise on the screen (90 west)"""
    m = Model(); d = (aim-run+180) % 360-180; back = moving and abs(d) > 112
    ly = run+180 if back else run; ph = -phase if back else phase
    if not moving: ly = aim
    d2 = (aim-ly+180) % 360-180                      # the hips follow the gun a little
    m.push(yaw=ly+d2*(.25 if moving else 0)); legs(m, who, ph, moving, duck); m.pop()
    bob = abs(math.sin(2*math.pi*phase))*.9 if moving else 0
    m.push(yaw=aim); torso(m, who, kick, gun, bob-duck*1.15, 16 if duck else 6 if moving and not back else 0); m.pop()
    return m


def fallen(who, k):
    """going down in four pictures; the last one lies there"""
    t = (24, 52, 80, 88)[k]; m = Model(); m.push((t*.105, t*.02, 1.2+t*.02), yaw=-72)
    m.push((0, 0, 0), tilt=t); m.push((0, -1.5 if k > 1 else 0, 0)); legs(m, who, .12*k, False, crouch=(1.5, 2.5, 1, 0)[k]); torso(m, who, gun=None); c = who == 'cole'
    for s in (1, -1): m.cap(ARM, (s*(4.8 if c else 3.8), 0, 14.2), (s*(6.4 if c else 5.4), 1.5, 10.2-k), 1.5 if c else 1.2, 1.3)
    m.pop(); m.pop(); m.pop()
    return m


def frame(*a, **k):
    m = fallen(a[0], k['down']) if 'down' in k else figure(*a, **k); P = m.arr(); pr, o = shoot(P, W, H, AX, AY, ss=4)
    return pixels(pr, o, MATS, P, W, H, 4)


def rgb(img, who):
    lut = np.zeros((8, 3), np.uint8); lut[0] = (70, 66, 60)
    for i in range(3): lut[1+i] = PAL[who][i]; lut[5+i] = PAL['over'][i]
    return lut[img]


if __name__ == '__main__':
    from PIL import Image
    rows = []
    for who in ('cole', 'mara'):
        rows.append(np.hstack([rgb(frame(who, 0, 0, a, False), who) for a in range(0, 360, 45)]))
        rows.append(np.hstack([rgb(frame(who, 270, p/8, 180), who) for p in range(8)]))
        rows.append(np.hstack([rgb(frame(who, 270, p/8, 270), who) for p in range(8)]))
        rows.append(np.hstack([rgb(frame(who, down=p % 4), who) for p in range(8)]))
    im = Image.fromarray(np.vstack(rows)); im.resize((im.width*5, im.height*5), 0).save(sys.argv[1])
