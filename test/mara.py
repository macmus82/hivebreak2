"""Continue and 'try again' as Mara: she must obey the pad."""
import sys
from bot import *
g = GB(); g.run(150); g.tap('s'); g.run(30); g.tap('a'); g.run(20); g.tap('a'); g.run(60)
while g.get('wy') != 128: g.tap('s'); g.run(30)
def leave():
    k = g.get('depth')
    for _ in range(8): g.set('gst', 3); g.set('pl', 5 << 8, g.get('cur'), 'y'); g.run(1)
    for _ in range(300):
        g.run(1)
        if g.get('depth') != k and g.get('wy') == 128: break
g.run(100); g.tap('e'); g.run(60); assert g.get('cur') == 1; leave(); g.run(100)
def moves(t): x = g.get('pl', g.get('cur'), 'x'); g.run(20, 'l'); g.hold(''); ok = g.get('pl', g.get('cur'), 'x') != x; print(t, 'cur', g.get('cur'), 'moves', ok); return ok
a = moves('before')
for i in (0, 1): g.set('pl', 0, i, 'hp'); g.set('pl', 3, i, 'act'); g.set('pl', 95, i, 't')
g.run(300); g.tap('a'); g.run(200); b = moves('after try again'); n = C.c_int(); p = L.m_dir(g.m, 2, C.byref(n)); mem = bytes(p[:n.value])
h = GB(boot=0); q = L.m_dir(h.m, 2, C.byref(n)); C.memmove(q, mem, n.value); h.run(330); g = h; g.tap('s'); g.run(30); g.tap('a'); g.run(200); c = moves('after continue'); print('ok' if a and b and c else 'FAIL')
