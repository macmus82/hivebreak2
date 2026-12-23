"""Explosions: puffs that swell, cool and drift apart. 32x32, eight pictures."""
import numpy as np, spr
from field import noise
def frames(seed=1, n=8, size=32):
    ss = 6; g = np.random.default_rng(seed); P = [(0, 0, 9.5, 0)]+[(np.cos(a)*r, np.sin(a)*r, q, d) for a, r, q, d in zip(g.uniform(0, 6.28, 11), g.uniform(4, 10, 11), g.uniform(3.5, 7, 11), g.uniform(0, .25, 11))]
    y, x = np.mgrid[0:size*ss, 0:size*ss]; x = (x+.5)/ss-size/2; y = (y+.5)/ss-size/2; nz = noise(size*ss, size*ss, 5*ss, seed, 3); out = []
    for i in range(n):
        t = (i+.6)/n; v = np.full(x.shape, -1.)
        for px, py, r, d in P:
            u = np.clip((t-d)/(1-d), 0, 1)
            if u <= 0: continue
            q = r*(u**.35)*1.12; k = 1.5+u*.9; dd = np.hypot(x-px*k*.8, y-py*k*.8+u*3); hole = max(0, u-.45)*2.1; h = 1-dd/q; h = np.where(dd < q*hole, h-1.8*(hole-dd/q), h); v = np.maximum(v, h*(1.35-u*1.05)+(nz-.5)*(.25+u*1.1))
        c = v.reshape(size, ss, size, ss).mean((1, 3)); a = np.zeros((size, size), np.uint8); a[c > .02] = 1; a[c > .20+.10*t] = 2; a[c > .50+.12*t] = 3; out.append(a)
    return out
def build(pk): pk.add('BOOM', b''.join(spr.grid(f, 4, 2) for f in frames()))
if __name__ == '__main__':
    import sys; from PIL import Image
    c = np.array([(60, 60, 84), (120, 24, 8), (255, 140, 24), (255, 244, 180)], np.uint8); im = Image.fromarray(c[np.hstack(frames())]); im.resize((im.width*5, im.height*5), 0).save(sys.argv[1])
