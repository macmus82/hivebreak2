"""Pulls the plug at every single byte of a save. usage: save.py [part parts]"""
import sys, time
from bot import *
t0 = time.time(); part, parts = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)
L.m_saves.argtypes = (C.POINTER(C.c_uint32), C.c_int)
def cart(g): n = C.c_int(); p = L.m_dir(g.m, 2, C.byref(n)); return p, n.value
NF = ('magic', 'seq', 'area', 'diff', 'depth', 'entry', 'prize')
def start(g): g.run(140); g.tap('s'); g.run(30)
def leave(g):
    k = g.get('depth')
    for _ in range(8): g.set('gst', 3); g.set('pl', 5 << 8, g.get('cur'), 'y'); g.run(1)
    for _ in range(300):
        g.run(1)
        if g.get('depth') != k and g.get('wy') == 128: break
def boot(mem):
    g = GB(boot=0); p, n = cart(g); C.memmove(p, bytes(mem), n); g.run(330); return g
g = GB(); g.watch(at='_frame'); start(g); g.tap('a'); g.run(20); g.tap('a'); g.run(60)
while g.get('wy') != 128 or not g.get('area'): g.tap('s'); g.run(30)      # past the story
g.run(120); leave(g); g.run(60); leave(g); g.run(60)
p, n = cart(g); before = bytes(p[:n]); old = g.get('depth'); buf = (C.c_uint32*4000)(); L.m_saves(buf, 4000); leave(g); W = [(buf[i] >> 8, buf[i] & 255) for i in range(L.m_savesn())]; new = g.get('depth')
print('one save is', len(W), 'writes; room', old, '->', new); res = {}; bad = []
for cut in range(part, len(W)+1, parts):
    m = bytearray(before)
    for a, v in W[:cut]: m[a-0xA000] = v
    if cut < len(W): m[W[cut][0]-0xA000] = 0xE7                   # the byte that was being written: anything
    h = boot(m); d = h.get('sv', 4), h.get('sv', 2); res[d] = res.get(d, 0)+1
    if d not in ((old, 1), (new, 1)) or h.get('opt') != 7: bad.append((cut, d))
print('found after the cut (room, area): times', res, 'BAD' if bad else 'all good', bad[:5])
if part == 0:                                                  # rubbish in a new cartridge must not look like a game
    for seed in (1, 77, 4242): h = GB(dirty=seed, boot=0); h.run(330); print('new cartridge, rubbish', seed, ': area', h.get('sv', 2), 'options', h.get('opt'))
    h = boot(bytes(cart(g)[0][:n])); start(h); h.tap('a'); h.run(200); print('continue: area', h.get('area'), 'room', h.get('depth'), 'in room', h.get('wy') == 128)
print(round(time.time()-t0, 1), 's')
