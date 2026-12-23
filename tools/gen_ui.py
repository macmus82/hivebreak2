"""Letters, the status bar's pieces, the faces beside the health."""
import math, sys
import numpy as np
import quant
from rt import shoot, pixels, PITCH, Model
import marines as M
F57 = dict(A='7E1111117E', B='7F49494936', C='3E41414122', D='7F4141221C', E='7F49494941', F='7F09090901', G='3E4149497A', H='7F0808087F', I='00417F4100', J='2040413F01', K='7F08142241', L='7F40404040', M='7F020C027F', N='7F0408107F', O='3E4141413E', P='7F09090906', Q='3E4151215E', R='7F09192946', S='4649494931', T='01017F0101', U='3F4040403F', V='1F2040201F', W='3F4038403F', X='6314081463', Y='0708700807', Z='6151494543')
F57.update({'0': '3E5149453E', '1': '00427F4000', '2': '4261514946', '3': '2141454B31', '4': '1814127F10', '5': '2745454539', '6': '3C4A494930', '7': '0171090503', '8': '3649494936', '9': '064949291E', '.': '0060600000', '!': '00005F0000', '-': '0808080808', '/': '2010080402', ':': '0036360000', "'": '0005030000', ',': '0050300000', '?': '0201510906', '+': '08083E0808', '%': '2313086462', '"': '0007000700', '(': '001C224100', ')': '0041221C00', '*': '14083E0814', '>': '0041221408', '<': '0814224100', '=': '1414141414'})


def glyph(c):
    """8x8, bold"""
    a = np.zeros((8, 8), bool)
    if c in F57:
        for i in range(5):
            v = int(F57[c][i*2:i*2+2], 16)
            for y in range(7):
                if v >> y & 1: a[y, i+1] = a[y, i+2] = True
    return a


HUDC = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.!-/:'"
def px(rows): return np.array([[int(c) for c in r] for r in rows], np.uint8)


def face(who):
    """16x16, status bar colours: 0 steel, 1 dark, 2 amber, 3 cream"""
    m = Model(); m.push((0, 0, -9)); M.torso(m, who, gun=None); m.pop(); P = m.arr(); P[:, [1, 3, 4, 5, 6, 7, 8, 9, 10]] *= 1.55
    pr, o = shoot(P, 16, 16, 8, 18.5, yaw=-18, ss=6, pitch=math.radians(24)); img = pixels(pr, o, M.MATS, P, 16, 16, 6, outline=False)
    lut = np.array([1, 1, 0, 3, 0, 0, 2, 3], np.uint8) if who == 'cole' else np.array([1, 1, 0, 0, 0, 0, 2, 3], np.uint8); return lut[img]


def hud():
    t = []
    for c in HUDC: g = glyph(c); a = np.where(g, 3, 1).astype(np.uint8); t.append(a)
    t.append(px(['11111111', '12222211', '12333211', '12322211', '12322211', '12222211', '12222211', '11111111'])); t.append(px(['11111111', '10000011', '10111011', '10111011', '10111011', '10111011', '10000011', '11111111']))
    for i in range(5): a = np.ones((8, 8), np.uint8); a[2:6] = 0; a[3:5] = 1; a[2:6, :i*2] = 2; a[2, :i*2] = 3; t.append(a)
    t += [np.ones((8, 8), np.uint8)]*4
    t.append(px(['11111111', '11111111', '12222111', '12222111', '12222111', '11111111', '11111111', '11111111'])); t.append(px(['11111111', '11111111', '10000111', '10110111', '10000111', '11111111', '11111111', '11111111'])); return t


def build(pk):
    t = hud(); assert len(t) == 56, len(t); pk.add('HUD', quant.enc(np.array(t).reshape(-1, 64)))
    pk.add('HUDAT', bytes([0x8F]*64)); f = b''.join(quant.enc(quant_split(face(w))) for w in ('cole', 'mara')); pk.add('FACES', f)
def quant_split(a): h, w = a.shape; return a.reshape(h//8, 8, w//8, 8).transpose(0, 2, 1, 3).reshape(-1, 64)


if __name__ == '__main__':
    from PIL import Image
    c = np.array([(56, 98, 98), (16, 24, 24), (255, 165, 58), (255, 238, 222)], np.uint8); a = np.hstack([face('cole'), face('mara')]); b = np.hstack(hud()[:28]); a = np.pad(a, ((0, 0), (0, b.shape[1]-32))); im = Image.fromarray(c[np.vstack([a, b])]); im.resize((im.width*5, im.height*5), 0).save(sys.argv[1])
