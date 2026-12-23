"""Skyfire: a column of light 16 wide in two pictures and the place where it burns the ground, 32x16. Sprite colours 1-3 (blue to white)."""
import numpy as np, spr
from field import noise
SS = 6
def lev(v, w, h, t):
    c = v.reshape(h, SS, w, SS).mean((1, 3)); a = np.zeros((h, w), np.uint8)
    for i, q in enumerate(t): a[c > q] = i+1
    return a
def frames():
    y, x = np.mgrid[0:16*SS, 0:16*SS]; x = (x+.5)/SS-8; y = (y+.5)/SS; out = []
    for k in (0, 1):                                          # the edge runs down in waves; top and bottom fit together
        w = 5.6+1.1*np.sin(2*np.pi*(y/16+k*.5))+.7*np.sin(2*np.pi*(y/8+k*.25)+x*.2); v = 1-np.abs(x)/w; out.append(lev(v, 16, 16, (.0, .28, .56)))
    y, x = np.mgrid[0:16*SS, 0:32*SS]; x = (x+.5)/SS-16; y = (y+.5)/SS-8; a = np.arctan2(y*2, x); d = np.hypot(x, y*1.9); n = noise(32*SS, 32*SS, 4*SS, 5, 3)[:16*SS]
    r = 13.5*(1+.13*np.sin(a*9)+.08*np.sin(a*5+1)); v = 1-d/r+(n-.5)*.35; col = (np.abs(x) < 6.2) & (y < 1); v = np.where(col, np.maximum(v, 1-np.abs(x)/6.4), v); out.append(lev(v, 32, 16, (.0, .26, .54))); return out
def build(pk): a, b, c = frames(); pk.add('BEAM', spr.grid(a, 2, 1)+spr.grid(b, 2, 1)+spr.grid(c, 4, 1))
if __name__ == '__main__':
    import sys; from PIL import Image
    c = np.array([(60, 60, 84), (24, 48, 140), (64, 184, 255), (232, 255, 255)], np.uint8); a, b, g = frames(); im = np.vstack([np.pad(v, ((0, 0), (8, 8))) for v in (a, b, a, b)]+[g]); im = Image.fromarray(c[im]); im.resize((im.width*8, im.height*8), 0).save(sys.argv[1])
