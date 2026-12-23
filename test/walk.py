"""Walks through the whole campaign in a few minutes of game time by opening the ways out itself: every picture, armoury, room and giant
once, with the strict watcher on. usage: walk.py easy|hard logs(0-9) out.png [die]"""
import sys, time
from bot import *
t0 = time.time(); hard = sys.argv[1] == 'hard'; nlog = int(sys.argv[2]); die = 'die' in sys.argv; g = GB(dirty=1 if 'dirty' in sys.argv else 0); g.watch(at='_frame'); ims = []; seen = []
def snap(): ims.append(g.shot())
def w(n): return g.get(n) | g.get(n, 1) << 8
g.run(150); snap(); g.tap('s'); g.run(30)
g.tap('a'); g.run(20)
if hard: g.tap('r'); g.run(10)
snap(); g.tap('a'); g.run(60)
prev = None; quiet = 0; T = 0; rooms = 0; died = 0; stuck = 0
IN = lambda: g.get('wy') == 128
while T < 60000:
    if IN():                                                 # in a room: look at it for a while, then open the way out
        for i in range(90): g.run(1); T += 1
        k = (g.get('area'), g.get('depth'), g.get('task')); rooms += 1; seen.append(k); g.run(100); snap()
        if die and not died and k[0] == 2 and k[1] == 2:
            died = 1; g.set('pl', 0, 0, 'hp'); g.set('pl', 0, 1, 'hp'); g.set('pl', 3, 0, 'act'); g.set('pl', 3, 1, 'act'); g.set('pl', 95, 0, 't'); g.set('pl', 95, 1, 't'); g.run(400); snap(); g.tap('a'); g.run(60); continue
        if k[2] == 5: g.set('bo_on', 0); g.run(200)
        a = k[0]
        if a <= nlog: v = w('logs') | 1 << (a-1); g.set('logs', v & 255); g.set('logs', v >> 8, 1)
        g.set('cores', 47); g.set('gst', 3); c = g.get('cur'); 
        for i in range(6): g.set('gst', 3); g.set('pl', 5 << 8, c, 'y'); g.run(1)
        for i in range(400):
            g.run(1); T += 1
            if not IN() or g.get('depth') != k[1]: break
        g.run(40)
    else:                                                    # a screen: wait until it stands still, then press A
        g.run(70); T += 70; a = np.array(g.shot())
        if prev is not None and np.abs(a.astype(int)-prev.astype(int)).mean() < .6:
            if a.max() > 60: snap(); g.tap('a' if g.get('song_now') != 15 else 's'); T += 6
            quiet += 1
            if quiet > 400: break
        prev = a
    if g.get('song_now') == 1 and rooms > 3: g.run(100); snap(); break
print('rooms', rooms, 'last', seen[-1] if seen else None, 'pictures', len(ims), {k: v for k, v in g.seen().items() if k in ('tiles', 'palettes', 'sprites', 'stack', 'wild', 'frames', 'late')}, round(time.time()-t0, 1), 's'); sheet(ims, 12, sys.argv[3], 1)
