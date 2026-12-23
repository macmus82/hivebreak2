"""Runs the game without a window, on SameBoy (default) or on the Chromatic's own core, and watches what a real console would drop."""
import ctypes as C, os, re, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROM = os.path.join(ROOT, 'build', 'hivebreak2.gbc')
CORE = os.environ.get('CORE', 'sameboy')
if CORE == 'chroma': LIB, BOOT = os.path.join(ROOT, 'build/chromatic/libchroma.dylib'), ''; os.environ.setdefault('CHROMA_DIR', os.path.join(ROOT, 'build/chromatic/v'))
else: LIB, BOOT = os.path.join(ROOT, 'build/sameboy/libsb.dylib'), os.path.join(ROOT, 'build/ext/SameBoy/BootROMs/prebuilt/cgb_boot.bin')
L = C.CDLL(LIB); vp = C.c_void_p; u8p = C.POINTER(C.c_uint8)
for n, r, a in (('m_new', vp, (C.c_char_p, C.c_char_p, C.c_int)), ('m_run', None, (vp, C.c_int)), ('m_run2', None, (vp, vp, C.c_int, C.c_int)), ('m_link', None, (vp, vp)), ('m_cut', None, (vp, vp)), ('m_key', None, (vp, C.c_int, C.c_int)), ('m_ram', u8p, (vp,)), ('m_dir', u8p, (vp, C.c_int, C.POINTER(C.c_int))), ('m_px', u8p, (vp,)), ('m_rd', C.c_int, (vp, C.c_int)), ('m_lines', None, (vp,)), ('m_dirty', None, (vp, C.c_uint)), ('m_aud', None, (vp, C.c_void_p, C.c_int)), ('m_an', C.c_int, (vp,))):
    try: f = getattr(L, n); f.restype = r; f.argtypes = a
    except AttributeError: pass
HOOK = C.CFUNCTYPE(None)
try: L.m_watch.restype = C.POINTER(C.c_uint); L.m_watch.argtypes = (vp, C.c_int, C.c_int, HOOK)
except AttributeError: pass
K = dict(r=0, l=1, u=2, d=3, a=4, b=5, e=6, s=7)          # e: select, s: start


def symbols(p=None):
    s = {}
    for l in open(p or os.path.join(ROOT, 'build', 'code.noi')):
        m = re.match(r'DEF (\S+) 0x([0-9A-Fa-f]+)', l)
        if m: s[m.group(1)] = int(m.group(2), 16)
    return s
def fields(name):
    """offsets of a struct in src/hb.h"""
    t = open(os.path.join(ROOT, 'src', 'hb.h')).read(); b = re.search(r'typedef struct \{((?:(?!typedef)[^}])*)\} '+name+';', t).group(1); b = re.sub(r'/\*.*?\*/', '', b, flags=re.S); o = 0; F = {}
    for d in b.split(';'):
        d = d.strip()
        if not d: continue
        ty, rest = d.split(None, 1); n = {'u8': 1, 'i8': 1, 'u16': 2, 'i16': 2}[ty]
        for v in rest.split(','):
            v = v.strip(); q = re.match(r'(\w+)(?:\[(\d+)\])?', v); F[q.group(1)] = (o, n, ty[0] == 'i'); o += n*int(q.group(2) or 1)
    return F, o


FIX = dict(sto=0xC460, sh=0xC480, box=0xC5C0, bu=0xC600, en=0xC700, ex=0xC400, ey=0xC410, er=0xC420, cm=0xC300, oam=0xC000, bgp=0xC200, obp=0xC240, hudb=0xC280)


class GB:
    def __init__(s, rom=ROM, dirty=0, rate=0, boot=None):
        s.m = L.m_new(BOOT.encode(), rom.encode(), rate); assert s.m; s.held = set(); s.n = 0; s.sym = symbols(); s.S = {}
        if dirty: L.m_dirty(s.m, dirty)
        s.ram = L.m_ram(s.m); L.m_run(s.m, (200 if CORE == 'sameboy' else 2) if boot is None else boot)
    def hold(s, keys):
        k = set(keys)
        for x in s.held-k: L.m_key(s.m, K[x], 0)
        for x in k-s.held: L.m_key(s.m, K[x], 1)
        s.held = k
    def run(s, n=1, keys=None):
        if keys is not None: s.hold(keys)
        L.m_run(s.m, n); s.n += n
    def tap(s, key, n=3, after=3): s.run(n, s.held | {key}); s.run(after, s.held-{key})
    def rd(s, a): return s.ram[a-0xC000] if 0xC000 <= a < 0xE000 else L.m_rd(s.m, a)
    def ad(s, name): return FIX.get(name) or s.sym['_'+name] & 0xFFFF
    def get(s, name, i=0, f=None):
        """a variable, or field f of element i of an array of structs"""
        a = s.ad(name)
        if f is None: return s.rd(a+i)
        t = {'pl': 'marine', 'en': 'alien', 'bu': 'bullet', 'sh': 'shot', 'fx': 'effect', 'it': 'item', 'hp_': 'helper'}[name]
        if t not in s.S: s.S[t] = fields(t)
        F, sz = s.S[t]; o, n, sg = F[f]; a += i*sz+o; v = s.rd(a) | (s.rd(a+1) << 8 if n == 2 else 0)
        return v-(1 << 8*n) if sg and v >> (8*n-1) else v
    def set(s, name, v, i=0, f=None):
        a = s.ad(name); n = 1
        if f: s.get(name, 0, f); F, sz = s.S[{'pl': 'marine', 'en': 'alien', 'bu': 'bullet', 'sh': 'shot', 'fx': 'effect', 'it': 'item', 'hp_': 'helper'}[name]]; o, n, _ = F[f]; a += i*sz+o
        else: a += i
        for k in range(n): s.ram[a-0xC000+k] = v >> 8*k & 255
    def watch(s, hook=None, at='_frame'): s.cb = HOOK(hook or (lambda: None)); q = s.sym[at]; hasattr(L, 'm_tick') and L.m_tick(s.ad('tick')); s.w = L.m_watch(s.m, s.sym['_vbl_tail'] & 0xFFFF, q, s.cb)
    def seen(s): return {n: s.w[i] for i, n in enumerate('tiles palettes sprites pc addr stack wild line perline over frames late copies long torn'.split())}
    def busy(s):
        """share of a frame each step took: middle, 90 of 100, 99 of 100, worst; and the share that didn't fit"""
        L.m_hist.restype = C.POINTER(C.c_uint); h = np.array([L.m_hist()[i] for i in range(64)]); c = np.cumsum(h)/max(h.sum(), 1); q = lambda p: round(float(np.searchsorted(c, p)+1)/14, 2)
        return dict(mid=q(.5), p90=q(.9), p99=q(.99), worst=round((np.nonzero(h)[0].max()+1)/14, 2), late=round(float(h[14:].sum()/h.sum()), 3))
    def shot(s, path=None, z=1):
        im = Image.frombytes('RGBA', (160, 144), C.string_at(L.m_px(s.m), 160*144*4)).convert('RGB')
        if z != 1: im = im.resize((160*z, 144*z), 0)
        if path: im.save(path)
        return im


def sheet(ims, cols, path, z=3):
    w, h = ims[0].size; o = Image.new('RGB', ((w+4)*cols, (h+4)*(-(-len(ims)//cols))), (30, 30, 34))
    for i, m in enumerate(ims): o.paste(m, ((w+4)*(i % cols)+2, (h+4)*(i//cols)+2))
    o.resize((o.width*z, o.height*z), 0).save(path)

def poke_both(T, W, own=()):
    """test changes for two linked machines: W is a list of (name, value, index, field); both get them at the same step of the game. own: machines that are watched"""
    L.m_poke.argtypes = (C.c_int, vp, C.c_int, C.c_int, C.c_int, C.c_void_p, C.c_int, C.c_int); k = (max(T, key=lambda g: (g.get('tick')-T[0].get('tick')+128) & 255).get('tick')+3) & 255
    for i, g in enumerate(T):
        l = []
        for n, v, j, f in W:
            a = g.ad(n); z = 1
            if f: g.get(n, 0, f); F, sz = g.S[{'pl': 'marine', 'en': 'alien'}[n]]; o, z, _ = F[f]; z = z if z < 3 else 1; a += j*sz+o
            else: a += j
            l += [(a+q, v >> 8*q & 255) for q in range(z)]
        L.m_poke(i, g.m, g.ad('pads'), g.ad('tick'), k, np.array(l, np.int32).ctypes.data, len(l), int(g in own))
