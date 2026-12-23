"""Looks for good pictures: a bot plays an area, and the busiest moments are kept. usage: shots.py area seed frames out-folder [boss]"""
import sys
from bot import *
area, seed, N, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; boss = 'boss' in sys.argv; g = GB(); a = g.sym['_dbg_area'] & 0xFFFF; r = g.sym['_dbg_room'] & 0xFFFF
for _ in range(40):
    g.ram[a-0xC000] = area
    if boss: g.ram[r-0xC000] = 1
    g.run(1)
while g.get('wy') != 128: g.run(5)
W = [(0, 1), (1, 2), (5, 2), (3, 7), (10, 5), (2, 9), (4, 6), (6, 8), (11, 1)]
for i in (0, 1): g.set('pl', W[(area+seed) % 9][i], i, 'wpn'); g.set('pl', 1, i, 'mk')
g.set('hud_new', 1); b = Bot(g, seed); best = []; os.makedirs(out, exist_ok=True)
for f in range(N):
    for i in (0, 1): g.set('pl', max(4, g.get('pl', i, 'hp')), i, 'hp')
    b.play(1) if g.get('wy') == 128 else g.run(1, 'a' if f % 8 < 4 else '')
    if f % 6 == 0 and g.get('wy') == 128:
        X, Y = g.get('scx') if '_scx' in g.sym else 0, g.get('scy') if '_scy' in g.sym else 0; on = lambda x, y: 8 < x-X < 152 and 8 < y-Y < 120
        s = 3*sum(on(ax, ay) for _, ax, ay in b.aliens())+sum(on(g.get('bu', k, 'x') >> 8, g.get('bu', k, 'y') >> 8) for k in range(14) if g.get('bu', k, 'k'))+1.5*sum(on(g.get('fx', k, 'x'), g.get('fx', k, 'y')) for k in range(14) if g.get('fx', k, 'k'))
        best.append((s, f, g.shot()))
best.sort(key=lambda t: -t[0]); keep = []
for s, f, im in best:
    if all(abs(f-q[0]) > 90 for q in keep): keep.append((f, im))
    if len(keep) == 6: break
for i, (f, im) in enumerate(keep): im.save(f'{out}/{area}{"b" if boss else ""}_{seed}_{i}.png')
