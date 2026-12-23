"""The timed reload: every weapon runs hot by itself, then B is pressed at every single step of the reload. Also: doing nothing, mashing, holding on,
reloading by choice, swapping in the middle. usage: reload.py [out.png]"""
import sys, time, threading
from bot import *
t0 = time.time(); bad = []; ims = []; AT = [2, 1, 2, 3, 3, 2, 2, 2, 3, 1, 3, 1]; NAMES = 'rifle breacher dragon arc longbolt ripsaw swarm frost singularity thresher stickies edge'.split()
def fail(*t): bad.append(t); print('FAIL', *t)
def game(w, seed=1, by_step=True):
    g = GB(dirty=seed); g.end = None; g.watch(lambda: between(g), at='_pads'); g.run(150); d = [0, 0, 1, 0, 1, 2, 1, *range(6), w, 0, 9, 9, 9, 9, 0, *[0]*12, 0, 0, 255, 15, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    for i, v in enumerate(d): g.set('sv', v, i)
    g.tap('s'); g.run(30); g.tap('a'); m = 0
    while g.get('wy') != 128 and m < 300: g.run(1); m += 1
    g.run(40, ''); return stepwise(g) if by_step else g
# the game works ahead: when a picture ends it is often in the middle of the next step. So the emulator runs in a thread of its own and stops
# where a step begins (the pads are read there): the test looks and changes things exactly between two steps
def stepwise(g):
    g.at, g.go, g.end = threading.Semaphore(0), threading.Semaphore(0), False
    def runs():
        while not g.end: g.run(1)
    g.th = threading.Thread(target=runs, daemon=True); g.th.start(); g.at.acquire(); return g
def between(g):
    if g.end is False: g.at.release(); g.go.acquire()
def close(g): g.end = True; g.go.release(); g.th.join()
P = lambda g, f: g.get('pl', g.get('cur'), f)
def S(g, f, v): g.set('pl', v, g.get('cur'), f)
def step(g, keys, n=1):                                      # n steps of the game with these keys
    for _ in range(n): S(g, 'inv', 5); g.set('stop_t', 0); g.set('slow_t', 0); g.hold(keys); g.go.release(); g.at.acquire()      # nothing bites, nothing distracts
for w in range(12):
    if w == 6: continue                                      # the swarm has no heat
    g = game(w, w+1); n = 0
    if w in (5, 10): S(g, 'heat', 250)                       # these two wait for their disc and their charges: held down they never run hot
    while not P(g, 'jam') and n < 2500: step(g, 'b' if n % 60 < 56 else ''); n += 1
    if not P(g, 'jam'): fail(NAMES[w], 'never ran hot'); close(g); continue
    for _ in range(4): step(g, 'b')
    ims.append(g.shot()) if w in (0, 1, 3) else None
    k = 0
    while P(g, 'jam') and k < 300: step(g, 'b'); k += 1      # holding on: nothing but the wait
    if not 80 <= k <= (104 if w == 11 else 92): fail(NAMES[w], 'waits', k)      # the edge lunges first
    if P(g, 'hot'): fail(NAMES[w], 'strong for nothing')
    res = ''
    for e in range(1, 90):
        for _ in range(2): step(g, '')
        S(g, 'act', 0); S(g, 'hot', 0); S(g, 'jam', 91-e); S(g, 'rl', e-1); S(g, 'heat', 255); S(g, 'trig', 0); step(g, 'b'); j, h, r = P(g, 'jam'), P(g, 'hot'), P(g, 'rl')
        res += 'P' if not j and h > 170 else 'g' if not j and e < 90 else 'x' if r & 128 and j > 90-e+30 else '.' if not r & 128 else '?'
    a = 8+AT[w]*16; want = ''.join('.' if e <= 8 else 'P' if 4 <= e-a < 12 else 'g' if 0 <= e-a < 16 else 'x' for e in range(1, 90))
    if res != want: fail(NAMES[w], res, 'instead of', want)
    # mashing only makes it longer
    for _ in range(2): step(g, '')
    S(g, 'act', 0); S(g, 'hot', 0); S(g, 'jam', 90); S(g, 'rl', 0); k = 0
    while P(g, 'jam') and k < 300: step(g, 'b' if k & 2 else ''); k += 1
    if not 125 <= k <= 131 or P(g, 'hot'): fail(NAMES[w], 'mashing takes', k)
    # by choice, while the gun is steered by hand
    step(g, '', 30); S(g, 'act', 0); S(g, 'jam', 0); S(g, 'dcd', 0)
    for _ in range(3): step(g, 'ar')
    for _ in range(4): step(g, 'au')
    if P(g, 'steer') != 1: step(g, 'au'); step(g, 'aul')
    S(g, 'heat', 120); S(g, 'act', 0); st = P(g, 'steer'); step(g, 'aub')
    if st != 1 or not P(g, 'jam'): fail(NAMES[w], 'does not reload by choice', st, P(g, 'jam'), P(g, 'heat'))
    # a swap in the middle: the other one is ready at once
    step(g, ''); S(g, 'act', 0); step(g, '', 4); step(g, 'e'); step(g, 'e'); step(g, '')
    if P(g, 'jam'): fail(NAMES[w], 'jam goes with the swap')
    s = g.seen(); close(g)
    if s['tiles']+s['palettes']+s['sprites']+s['wild']: fail(NAMES[w], s)
g = game(0, 5); S(g, 'heat', 255)                             # pictures of one good reload
for _ in range(30): step(g, 'b')
while P(g, 'jam') and P(g, 'rl') < 46: step(g, ''); ims.append(g.shot()) if P(g, 'rl') in (10, 24, 40) else None
step(g, 'b'); ims.append(g.shot())
for i in range(40): step(g, 'b'); ims.append(g.shot()) if i % 13 == 12 else None
close(g)
if len(sys.argv) > 1: sheet(ims, 5, sys.argv[1], 2)
for back in range(5):                                        # a press while everything stands still after a hit is not lost
    g = game(0, 9, False); g.run(30, ''); S(g, 'inv', 60); c = g.get('cur'); g.set('stop_t', 4); g.run(back, ''); g.run(3, 'e'); g.run(9, '')
    if g.get('cur') == c: fail('swap lost in the stop, pressed at', back)
print('11 weapons, 89 moments each:', f'{len(bad)} bad' if bad else 'ok', round(time.time()-t0, 1), 's')
