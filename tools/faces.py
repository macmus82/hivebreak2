"""The two marines' portraits for the armoury, 40 x 40, drawn by hand in three sets of colours: green, amber (skin, hair and visor), blue.
A tile can only use one set, so the visor, the goggles and the shoulders keep to the 8 x 8 grid."""
import numpy as np
SETS = np.array([[(26, 62, 40), (76, 142, 70), (176, 226, 126)], [(122, 50, 44), (238, 142, 66), (255, 220, 160)], [(28, 46, 108), (66, 122, 212), (168, 220, 252)]])/255.
G, A, B = 1, 4, 7                                              # first colour of each set; 0 = ground


class Face:
    def __init__(s): s.a = np.zeros((40, 40), int); s.y, s.x = np.mgrid[0:40, 0:40]
    def put(s, m, c): s.a[m] = c; return s
    def ell(s, cx, cy, rx, ry, c, y0=0, y1=40, x0=0, x1=40): return s.put((((s.x-cx)/rx)**2+((s.y-cy)/ry)**2 <= 1) & (s.y >= y0) & (s.y < y1) & (s.x >= x0) & (s.x < x1), c)
    def box(s, x0, y0, x1, y1, c): s.a[y0:y1, x0:x1] = c; return s
    def rows(s, y, spans, c):
        """one line after another: (from, to) for each, or None"""
        for i, p in enumerate(spans):
            if p: s.a[y+i, p[0]:p[1]] = c
        return s
    def dots(s, pts, c):
        for x, y in pts: s.a[y, x] = c
        return s


def cole():
    f = Face(); D, M, L = G, G+1, G+2
    f.ell(6.5, 38, 8, 8.5, D).ell(33.5, 38, 8, 8.5, D).ell(6.5, 38.5, 6.6, 7.4, M).ell(33.5, 38.5, 6.6, 7.4, M).ell(5, 36.5, 4, 4, L).ell(32, 36.5, 3, 3.2, L)                   # shoulders
    f.box(12, 31, 29, 40, D).rows(33, [(14, 27)]*2+[(15, 26)]*5, M).box(16, 34, 20, 38, L).box(15, 38, 26, 39, D)                                                               # chest
    f.box(33, 2, 34, 14, D).dots([(33, 1), (33, 2)], L)                                                                                                                        # antenna
    f.ell(20, 16, 13.4, 13.6, D, y1=30).ell(20, 16, 12.3, 12.5, M, y1=28).ell(16.5, 9.6, 7, 5.4, L, y1=16)                                                                       # helmet
    f.box(19, 3, 22, 13, M).box(19, 3, 20, 14, D).box(22, 4, 23, 14, D).box(20, 4, 21, 12, L)                                                                                      # crest
    f.rows(13, [(9, 32), (8, 33), (8, 33)], D)                                                                                                                                  # brow
    f.box(8, 16, 32, 24, A).rows(17, [(9, 31)]*6, A+1).rows(17, [(10, 21), (10, 20), (10, 18), (10, 15)], A+2).rows(17, [(23, 25), (22, 24), (21, 23), (20, 22), (19, 21)], A+2).rows(21, [(24, 31), (22, 31)], A)      # visor
    f.box(6, 16, 8, 26, M).box(32, 16, 34, 26, M).box(5, 17, 6, 25, D).box(34, 17, 35, 25, D)                                                                                      # ears
    f.rows(24, [(8, 32), (9, 31), (10, 30), (11, 29), (12, 28), (13, 27), (14, 26), (15, 25)], D).rows(25, [(11, 29), (12, 28), (13, 27), (14, 26), (15, 25)], M)                 # jaw
    f.box(17, 25, 23, 30, D); [f.box(18, y, 22, y+1, L) for y in (26, 28)]; f.dots([(12, 25), (13, 25), (13, 26), (14, 26)], L); return f.a


def mara():
    f = Face(); D, M, L = A, A+1, A+2; d, m, l = B, B+1, B+2
    f.ell(4.5, 39, 7, 9.5, d, x1=8).ell(35.5, 39, 7, 9.5, d, x0=32).ell(4, 39.5, 5.4, 8, m, x1=8).ell(36, 39.5, 5.4, 8, m, x0=32).ell(3, 37, 3, 4, l, x1=8).ell(34.6, 37.4, 1.6, 3.4, l, x0=32)       # shoulders
    f.box(8, 32, 32, 40, d).rows(33, [(9, 15), (9, 16), (9, 17), (9, 18), (9, 18), (9, 18), (9, 18)], m).rows(33, [(25, 31), (24, 31), (23, 31), (22, 31), (22, 31), (22, 31), (22, 31)], m).rows(34, [(10, 14), (10, 15), (10, 13)], l).box(19, 34, 21, 39, l)
    f.ell(20, 14, 11.6, 13, D, y0=2, y1=31).ell(20, 14, 10.8, 12.2, M, y0=2, y1=31).rows(1, [(16, 24)], D)                                                                                                         # hair
    f.rows(16, [(8, 32)]*4+[(8, 32), (8, 32), (9, 31), (9, 31), (9, 31), (10, 30), (10, 30), (10, 30), (11, 29), (11, 29), (12, 28)], D).rows(16, [(9, 31)]*6+[(10, 30)]*3+[(11, 29)]*3+[(12, 28)]*2, M)
    f.rows(2, [(15, 20), (13, 18), (12, 16), (11, 14)], L); f.rows(3, [(22, 24), (24, 26), (26, 28), (27, 29)], D)                                                                         # shine and parting
    f.rows(16, [(12, 28)]*8+[(12, 28), (13, 27), (13, 27), (14, 26), (15, 25), (16, 24), (17, 23)], L)                                                                               # face
    f.rows(16, [(12, 28), (12, 15)], M).rows(17, [(12, 14), (12, 13), (12, 13)], M).rows(16, [(24, 28), (25, 28), (26, 28), (27, 28), (27, 28), (27, 28), (27, 28), (26, 28), (26, 28), (25, 27), (25, 27), (24, 26), (23, 25), (22, 24)], M)     # shade
    f.rows(17, [(13, 16), (15, 19)], D).rows(17, [(24, 27), (21, 25)], D)                                                                                                                              # brows
    f.box(14, 20, 18, 21, D).box(15, 21, 17, 23, D).box(22, 20, 26, 21, D).box(23, 21, 25, 23, D)                                                      # eyes
    f.dots([(20, 22), (20, 23), (21, 24), (20, 24)], M).box(17, 27, 23, 28, D).dots([(18, 28), (19, 28), (20, 28), (21, 28)], M)                                                       # nose and mouth
    f.box(17, 30, 23, 32, M).box(18, 30, 21, 32, L).box(17, 31, 23, 32, D)                                                                                                         # neck
    f.box(8, 8, 32, 16, 0); f.rows(8, [(9, 31)]*8, d); f.box(9, 10, 31, 13, m).box(9, 10, 31, 11, l)                                                                               # strap
    for x in (11, 21): f.rows(8, [(x+1, x+7), (x, x+8), (x, x+8), (x, x+8), (x, x+8), (x, x+8), (x, x+8), (x+1, x+7)], d).rows(9, [(x+1, x+7)]*6, m).rows(9, [(x+2, x+6), (x+1, x+4), (x+1, x+3), (x+1, x+2)], l).dots([(x+5, 13), (x+5, 12), (x+4, 13)], l)
    f.box(19, 10, 21, 13, m); return f.a


def face(who):
    """colours used by the armoury, a set for each tile (counted from the marine's first), tiles"""
    a = dict(cole=cole, mara=mara)[who](); base = (0, 1)[who == 'mara']; own, idx = [], []
    for ty in range(5):
        for tx in range(5):
            t = a[ty*8:ty*8+8, tx*8:tx*8+8]; u = [((t > 3*k) & (t <= 3*k+3)).sum() for k in range(3)]; k = int(np.argmax(u)) if sum(u) else base; assert k-base in (0, 1), (who, tx, ty, u)
            v = np.where(t == 0, 0, (t-1) % 3+1); own.append(k-base); idx.append(v.reshape(64))
    return SETS[base:base+2], np.array(own), np.array(idx), a
def shown(who, bg):
    P, own, idx, a = face(who); C = np.array([np.vstack([bg, P[o]]) for o in own]); q = np.take_along_axis(C, idx[..., None], 1); return q.reshape(5, 5, 8, 8, 3).transpose(0, 2, 1, 3, 4).reshape(40, 40, 3)
if __name__ == '__main__':
    import sys
    from PIL import Image
    im = np.hstack([shown(w, np.array((8, 16, 24))/255) for w in ('cole', 'mara')]); Image.fromarray((im*255).astype(np.uint8)).resize((960, 480), 0).save(sys.argv[1])
