"""Where the time goes. prof.py [frames]: runs a fight and lists the costliest functions, in per cent of one frame."""
import bisect, sys
from gb import *
L.m_prof.restype = None; L.m_prof.argtypes = (vp, C.c_void_p, C.c_int)
def profile(g, n):
    a = np.zeros(0x400000, np.uint32); L.m_prof(g.m, a.ctypes.data, n); s = sorted((((v >> 16)*0x4000+(v & 0x3FFF)) if v & 0x4000 else v & 0x3FFF, k) for k, v in g.sym.items() if v < 0x1000000 and (v & 0xFFFF) < 0x8000 and k[0] == '_' and not k.startswith('___') and '$' not in k)
    at = [x[0] for x in s]; idx = np.nonzero(a)[0]; T = {}
    for i in idx: j = bisect.bisect_right(at, i)-1; k = s[j][1]; T[k] = T.get(k, 0)+int(a[i])
    tot = a.sum()/100; return sorted(((v/tot, k) for k, v in T.items()), reverse=True)
if __name__ == '__main__':
    g = GB(); g.run(300); 
    for p, k in profile(g, int(sys.argv[1]) if len(sys.argv) > 1 else 200)[:32]: print(f'{p:5.1f}  {k}')
