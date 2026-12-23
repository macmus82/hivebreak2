"""Every weapon in the hands of the bot, in the same rooms: how long a room takes, what it costs. usage: guns.py weapon mark seed frames [area] [style]"""
import sys, time
from bot import *
t0 = time.time(); w, mk, seed, N = map(int, sys.argv[1:5]); area = int(sys.argv[5]) if len(sys.argv) > 5 else 3; sty = sys.argv[6] if len(sys.argv) > 6 else 'good'
NAMES = 'rifle breacher dragon arc longbolt ripsaw swarm frost singularity thresher stickies edge'.split()
g = GB(); a = g.sym['_dbg_area'] & 0xFFFF
for _ in range(40): g.ram[a-0xC000] = area; g.run(1)
g.watch(at='_frame'); b = Bot(g, seed, sty); hurt = 0; hp = None; jam = 0; rooms = 0; d = g.get('depth'); kills = 0
for f in range(N):
    for i in (0, 1): g.set('pl', w, i, 'wpn'); g.set('pl', mk, i, 'mk')
    if g.get('wy') != 128: g.run(1); continue
    b.play(1); h = g.get('pl', 0, 'hp')+g.get('pl', 1, 'hp')
    if hp is not None and h < hp: hurt += hp-h
    for i in (0, 1): g.set('pl', g.get('pl', i, 'hpmax'), i, 'hp')
    hp = g.get('pl', 0, 'hp')+g.get('pl', 1, 'hp'); jam += g.get('pl', g.get('cur'), 'jam') > 0
    if g.get('depth') != d: d = g.get('depth'); rooms += 1
kills = g.get('kills') | g.get('kills', 1) << 8
print(f'{NAMES[w]:12s} mark {mk+1} {sty:5s} kills {kills:3d} hurt {hurt:3d} rooms {rooms} jammed {jam*100//N:2d}% ', {k: v for k, v in g.seen().items() if k in ('tiles', 'palettes', 'sprites', 'wild')}, g.busy(), round(time.time()-t0, 1), 's')
