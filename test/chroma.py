"""One area on the Chromatic's own core (about 5 pictures a second, so in parts): title, story or armoury, the first room or the giant.
Counts writes the console would drop and wrong starts of the copier, and keeps pictures. usage: CORE=chroma chroma.py area room|boss frames out.png [seed]"""
import os, sys, time
os.environ['CORE'] = 'chroma'
from bot import *
t0 = time.time(); area, what, N, out = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4]; seed = int(sys.argv[5]) if len(sys.argv) > 5 else area
os.environ['CHROMA_SEED'] = str(seed); g = GB(); g.watch(at='_frame'); ims = []
while not g.seen()['frames']: old = g.seen(); g.run(1)
assert not old['tiles']+old['sprites'] and (not old['palettes'] or 0x200 <= old['pc'] < 0x900), old          # the console's own start-up program writes colours while it draws; not ours
g.watch(at='_frame')
while g.get('song_now') != 1: g.run(10)
g.run(20); ims.append(g.shot())
if area == 1 and what == 'room':                              # a new game from the title, story and all
    g.tap('s'); g.run(24); ims.append(g.shot()); g.tap('a'); g.run(12); g.tap('a'); g.run(60); ims.append(g.shot()); n = 0
    while g.get('wy') != 128 and n < 60: g.tap('s'); g.run(16); n += 1
else:
    d = [0, 0, area, area % 2, 6 if what == 'boss' else 0, 2, 1, *range(6), (area*5) % 12, (area*7+1) % 12, 7, 5, 7, 5, 0, *[area % 3]*12, 0, 0, 255, 15, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    for i, v in enumerate(d): g.set('sv', v, i)
    g.tap('s'); g.run(24); ims.append(g.shot()); g.tap('a'); g.run(50); ims.append(g.shot()); n = 0
    while g.get('wy') != 128 and n < 60: g.tap('s'); g.run(14); ims.append(g.shot()) if n % 3 == 1 and len(ims) < 7 else None; n += 1
print('in the', what, 'after', g.n, 'pictures', round(time.time()-t0), 's', g.seen(), flush=True)
b = Bot(g, seed, 'quick'); b.play(40 if what == 'room' else 110); k = max(1, N//8)
for f in range(N):
    for i in (0, 1): g.set('pl', max(4, g.get('pl', i, 'hp')), i, 'hp')
    if f == 20: g.set('pl', 250, g.get('cur'), 'heat')        # so that a reload is seen as well
    if g.get('wy') == 128: b.play(1)
    else: g.run(1, '')
    if f % k == k-1: ims.append(g.shot())
s = g.seen(); bad = s['tiles']+s['palettes']+s['sprites']+s['wild']+s['copies']
print(f'area {area} {what}: {g.n} pictures, {"BAD" if bad else "clean"}', s, round(time.time()-t0), 's'); sheet(ims, 8, out, 2)
