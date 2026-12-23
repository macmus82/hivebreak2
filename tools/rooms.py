"""The rooms: a small plan of 16 x 14 cells each, and a painter for each area.
  #  wall        .  floor       o  solid thing     c  crate (breaks)     f  fuel tank (breaks, burns)
  ~  the area's danger          =  low thing: stops walking, not shots   L  lamp or fire       w  the area's moving liquid: can't be walked, shots go over
"""
import sys, math
import numpy as np
from scipy.ndimage import gaussian_filter
from field import Field, tone, noise
import quant, areas as A_
C = 16


def grid(plan): return np.array([list(r) for r in plan])


class Room:
    def __init__(s, area, plan, seed, doors='NESW', broken=False):
        s.g = grid(plan); s.f = Field(seed=seed); s.seed = seed; s.doors = doors; s.broken = broken; s.area = area; s.rng = np.random.default_rng(seed*7+1)
    def at(s, ch): return [(x, y) for y in range(14) for x in range(16) if s.g[y, x] in ch]
    def mask(s, ch, grow=0., rough=0., scale=6):
        """soft shape of all cells with these marks"""
        f = s.f; g = np.isin(s.g, list(ch)).astype(float); pad = f.PAD*f.ss; big = np.kron(g, np.ones((C*f.ss, C*f.ss)))
        big = np.pad(big, pad, mode='edge'); m = gaussian_filter(big, 3.2*f.ss)
        if rough: m = m+(f.noise(scale)-.5)*rough
        return m+grow


def ash(r):
    """crash site: ash dunes at night, wreckage, fires"""
    f = r.f; n1 = f.noise(46, 5); n2 = f.noise(9, 4); n3 = f.noise(3, 2)
    base = np.array((92, 92, 112))/255; f.RGB[:] = base*(.62+.5*n1+.22*n2)[..., None]; f.H[:] = n1*5+n2*1.6+n3*.35
    rip = np.sin((f.y*.9+f.x*.35+n1*26)*.75); f.H += rip*.32*np.clip(n1*2-.7, 0, 1)
    wall = r.mask('#', rough=.34, scale=15); rock = np.clip((wall-.46)*9, 0, 1); d1, d2, who = f.cells(13)
    tint = np.random.default_rng(5).random(who.max()+1)[who]
    f.H = f.H+rock*(12+11*np.clip((wall-.5)*3, 0, 1)+tint*7-np.clip(1.6-(d2-d1), 0, 2)*3); f.RGB += (np.array((74, 70, 84))/255*(.7+.6*tint)[..., None]-f.RGB)*(rock*.9)[..., None]
    for x, y in r.at('o'):                          # torn hull plates standing in the ash
        cx, cy = x*C+8, y*C+9; a = r.rng.uniform(-.5, .5); u = (f.x-cx)*math.cos(a)+(f.y-cy)*math.sin(a); v = -(f.x-cx)*math.sin(a)+(f.y-cy)*math.cos(a)
        m = (np.abs(u) < 8) & (np.abs(v) < 5.5+n2*3); hh = 9+n2*7+np.abs(u)*.4; f.H = np.where(m, hh, f.H); f.paint(m, (150, 156, 170), spec=.5); f.paint(m & (np.abs((u+20) % 5-2.5) < .3), (60, 62, 74), add=-.6)
        f.paint(m & (v > 2) & (np.abs(u) < 7), (176, 74, 46))
    for x, y in r.at('='):
        cx, cy = x*C+8, y*C+8; m = f.disc(cx, cy, 6.5+2*n2); f.paint(m, (70, 72, 86), add=4+n2*3, spec=.3)
    crates(r); tanks(r)
    for x, y in r.at('~'):                          # burning debris
        cx, cy = x*C+8, y*C+8; d = np.hypot(f.x-cx, f.y-cy)+n2*6-3; m = np.clip((8-d)*.8, 0, 1); f.paint(m, (46, 34, 34), add=1.0*n3)
        q = np.clip((6.6-d)/4, 0, 1)*np.clip(n3*2.4-.5, 0, 1); f.G += q[..., None]*np.array((1.5, .62, .16)); f.lamp(cx, cy, 11, (255, 132, 44), 74, 1.55)
    for x, y in r.at('L'):
        cx, cy = x*C+8, y*C+8; f.lamp(cx, cy, 16, (255, 150, 60), 88, 1.5); q = np.clip((4-np.hypot(f.x-cx, f.y-cy)-n3*3)/3, 0, 1); f.G += q[..., None]*np.array((1.8, .8, .2)); f.paint(q > .1, (40, 30, 30), add=1.5)
    f.sun((-.55, -.35, .62), (120, 150, 235), .62); f.amb = np.array((.17, .18, .31))


def wreck(r, x0, y0, x1, y1, w):
    """a long piece of the ship's body lying across the room (over # cells)"""
    f = r.f; d, t = f.seg(x0, y0, x1, y1); n = f.noise(7, 3); rad = w*(1-.25*t); m = d < rad; hh = np.sqrt(np.clip(rad*rad-d*d, 0, None))*1.05
    L = math.hypot(x1-x0, y1-y0); f.H = np.where(m, np.maximum(hh, f.H*.0), f.H); c = (np.abs((t*L) % 13-6.5) < .5); f.paint(m, np.array((168, 172, 184)), spec=.55)
    f.paint(m & (np.abs(d-rad*.45) < 2.2), (190, 78, 44), spec=.4); f.paint(m & c, (72, 76, 90), add=-.7)
    hole = m & (n > .60); f.paint(hole, (24, 20, 26)); f.H = np.where(hole, f.H*.35, f.H)


def crates(r):
    f = r.f
    for x, y in r.at('c'):
        X, Y = x*C, y*C
        if r.broken:
            for i in range(9):
                a, b = r.rng.uniform(2, 13, 2); m = f.rect(X+a, Y+b, X+a+r.rng.uniform(1.5, 5), Y+b+r.rng.uniform(1, 2.4)); f.paint(m, (120, 96, 58), add=1.4)
            continue
        m = f.rect(X+1.2, Y+2.5, X+14.8, Y+15); f.paint(m, (188, 150, 84)); f.H = np.where(m > .5, 10, f.H); e = f.rect(X+3, Y+4.3, X+13, Y+13.2); f.paint(e, (140, 104, 56), add=-1.3)
        u, v = f.x-X-8, f.y-Y-8.7; f.paint(e*((np.abs(u-v) < 1.2) | (np.abs(u+v) < 1.2)), (190, 154, 90), add=1.1)


def tanks(r):
    f = r.f
    for x, y in r.at('f'):
        cx, cy = x*C+8, y*C+9; d = np.hypot(f.x-cx, f.y-cy)
        if r.broken:
            f.paint(np.clip((8.5-d-f.noise(5)*4)/2, 0, 1), (22, 20, 24)); f.paint((np.abs(d-5) < .8) & (f.noise(6) > .45), (110, 60, 50), add=2); continue
        f.paint(d < 6.2, (206, 62, 44), h=13, spec=.6); f.paint(np.abs(d-4.4) < .7, (120, 34, 30), add=-1); f.paint(d < 1.8, (240, 220, 170), add=1.2, spec=.6); f.paint((np.abs(f.x-cx) < 6.2) & (d < 6.4) & (np.abs(f.y-cy-3) < .9), (240, 206, 84))


WALK, SHOT, BAD, PROP, TANK, DOOR, SLOW = 1, 2, 4, 8, 16, 32, 64
KIND = {'w': 1, 'W': 1, '#': 3, 'o': 3, 'c': 11, 'f': 27, '~': 4, '=': 129, '.': 0, 'L': 1, 'D': 0}
GATES = [(7, 0, 9, 1), (15, 6, 16, 8), (7, 13, 9, 14), (0, 6, 1, 8)]          # north, east, south, west


def gates(r):
    """every way out has two posts; shut, red beams run between them"""
    f = r.f
    for i, (x0, y0, x1, y1) in enumerate(GATES):
        X0, Y0, X1, Y1 = x0*C, y0*C, x1*C, y1*C; f.H = np.where(f.rect(X0-1, Y0-(20 if i == 0 else 1), X1+1, Y1+(20 if i == 2 else 1)) > .5, np.minimum(f.H, 2+f.noise(5)), f.H)
        if i in (0, 2): posts = ((X0+1.5, Y0+9), (X1-1.5, Y0+9)); beams = [((X0+2, Y0+9), (X1-2, Y0+9))]
        else: posts = ((X0+8, Y0+2.5), (X0+8, Y1-1)); beams = [((X0+8, Y0+3), (X0+8, Y1-1))]
        for px, py in posts:
            f.paint(f.rect(px-3, py-3, px+3, py+3), (112, 118, 134), h=15, spec=.5); f.paint(f.rect(px-1.6, py-1.6, px+1.6, py+1.6), (40, 40, 48), add=.6)
            col = (255, 60, 40) if r.shut else (70, 255, 130)
            f.paint(f.disc(px, py, 1.5), (30, 30, 30), glow=col); f.lamp(px, py+3, 17, col, 26, .5)
        if r.shut:
            for (ax, ay), (bx, by) in beams:
                d, t = f.seg(ax, ay, bx, by); m = np.clip(1.6-d, 0, 1); f.H = np.where(m > .3, 8.5, f.H); f.paint(m, (90, 10, 10), glow=(255, 70, 50)); f.lamp((ax+bx)/2, (ay+by)/2+2, 9, (255, 50, 36), 34, .9)
        else:
            f.paint(np.clip(f.rect(X0+3, Y0+3, X1-3, Y1-3)*(np.sin((f.x+f.y)*.9) > 0)*.35, 0, 1), (220, 200, 90))


AREAS = {1: ash, 2: A_.docks, 3: A_.train, 4: A_.ward, 5: A_.glass, 6: A_.foundry, 7: A_.tower, 8: A_.cablecar, 9: A_.cradle}


def build(area, plan, seed, extra=None, broken=False, shut=False, name=''):
    r = Room(area, plan, seed, broken=broken); r.shut = shut; r.name = name; AREAS[area](r)
    if area % 10 != 1: crates(r); tanks(r)
    if extra: extra(r)
    gates(r)
    r.cm = np.array([[KIND[c] for c in row] for row in r.g])
    for i, (x0, y0, x1, y1) in enumerate(GATES): r.cm[y0:y1, x0:x1] = DOOR | 3
    return r


DECK = {'plate': ("0000000000000000", "0222222222222221", "0211111111111111", "0210111111110111", "0211111111111111", "0211111111111111", "0211111112111111", "0211111121111111",
                  "0211111211111111", "0211111111111111", "0211111111112111", "0211111111121111", "0210111111210111", "0211111111111111", "0211111111111111", "0111111111111111"),
    'sea': ("0000110000000001", "0001221100000011", "1000011000000000", "1110000000111000", "0000000011221100", "0000000000000011", "0011000000000000", "0112211000000000",
            "0000110000011000", "0000000000112210", "1000000000000110", "2110000110000001", "1100001221000001", "0000000011000000", "0000000000000000", "0110000000000110"),
    'roof': ("0000000000000000", "2222222222222222", "1111111111111111", "1111111111111111", "1101111111110111", "1111111111111111", "1111111111111111", "0000000000000000",
             "2222222222222222", "1111111111111111", "1111111111111111", "1111111111111111", "1101111111110111", "1111111111111111", "1111111111111111", "1111111111111111"),
    'check': ("1111111022222220", "1111111022222220", "1111111022222220", "1111111022222220", "1111111022222220", "1111111022222220", "1111111022222220", "0000000000000000",
              "2222222011111110", "2222222011111110", "2222222011111110", "2222222011111110", "2222222011111110", "2222222011111110", "2222222011111110", "0000000000000000"),
    'soil': ("1111011111110111", "1112211101111111", "1122210111111101", "1012101112211111", "1101011122221111", "1111111012210111", "0111111100101111", "1112111111111112",
             "1122111110111122", "1110101111111011", "1011111221111111", "1111112222101111", "1110110221011111", "1211111001111101", "2210111111112111", "1101111101122111"),
    'grate': ("0000000000000000", "0122100000012210", "0111210000121110", "0000121001210000", "0000012112100000", "0000001221000000", "0000001221000000", "0000012112100000",
              "0000121001210000", "0001210000121000", "0012100000012100", "0121000000001210", "0111000000001110", "0000000000000000", "0111111111111110", "0000000000000000"),
    'marble': ("2222222222222222", "2111111111111110", "2111011111111110", "2111101111111110", "2111110111111110", "2111111001111110", "2111111110111110", "2111111111011110",
               "2111111111011110", "2111111111101110", "2111111111110110", "2111111111111010", "2111111111111110", "2111111111111110", "2111111111111110", "2000000000000000"),
    'deck': ("0111111111111111", "0122222222222221", "0121111111111121", "0121111111111121", "0121112112111121", "0121111221111121", "0121111221111121", "0121112112111121",
             "0121111111111121", "0121111111111121", "0121111111111121", "0121111111111121", "0122222222222221", "0111111111111111", "0111111111111111", "0000000000000000"),
    'flesh': ("1111011111110111", "1220122221012221", "2221012222101222", "2222101221110122", "1222110110222011", "0111001102222210", "1022211012222210", "1222221012222101",
              "2222221101221011", "2222210110110122", "1222101222011222", "0110012222210122", "1012201222221011", "0122220122210111", "1222221011101222", "1122210122210122")}
def deck16(A):
    """a piece of floor that repeats every 16 pixels: arenas have it wherever their giant can stand. Colours as seen, 0..1: gap, plate, bevel"""
    return np.array(A['col'], float)[np.array([[int(c) for c in r] for r in DECK[A['kind']]])]/255
def pad(r):
    """a landing pad in the ash: steel deck, a striped edge, lamps on posts"""
    ash(r); f = r.f; x0, y0, x1, y1 = [q*8 for q in ARENA[r.name]['zone']]; e = 7
    out = f.rect(x0-e, y0-e, x1+e, y1+e) > .5; inn = f.rect(x0, y0, x1, y1) > .5; band = out & ~inn; f.G[out] = 0
    f.H = np.where(out, 5., f.H); f.paint(band, (70, 72, 84), spec=.3); f.paint(band & (((f.x+f.y) % 12) < 6), (214, 168, 44), spec=.3); f.paint(inn, (70, 74, 92)); f.H = np.where(out & (f.rect(x0-e+1, y0-e+1, x1+e-1, y1+e-1) < .5), 3.6, f.H)
    for x, y in ((x0-3, y0-2), (x1+3, y0-2), (x0-3, y1+3), (x1+3, y1+3)):
        f.paint(f.disc(x, y, 4.4), (104, 108, 124), h=17, spec=.6); f.paint(f.disc(x, y, 2.6), (30, 30, 30), glow=(255, 214, 140)); f.lamp(x, y+(7 if y < 100 else -7), 22, (255, 190, 110), 66, 1.25)
def ring(r):
    """the other giants' grounds: the area's own floor and walls, a rim, lamps in its colour"""
    A = ARENA[r.name]; AREAS[r.area-10](r); f = r.f; x0, y0, x1, y1 = [q*8 for q in A['zone']]; e = 5; a, b, lc = A['rim']
    out = f.rect(x0-e, y0-e, x1+e, y1+e) > .5; inn = f.rect(x0, y0, x1, y1) > .5; w = f.L > .5; band = out & ~inn & ~w; f.G[out] = 0; f.H = np.where(inn, 1., np.where(band, 3.2, f.H)); f.paint(band, a, spec=.4); f.paint(band & (((f.x+f.y) % 10) < 4), b, spec=.4); f.paint(inn, A['col'][1]); f.S[inn] = 0; f.L = np.where(inn, 0, f.L)
    for x, y in ((x0-4, y0-1), (x1+4, y0-1), (x0-4, y1+4), (x1+4, y1+4)): f.paint(f.disc(x, y, 4.2), (120, 122, 132), h=16, spec=.6); f.paint(f.disc(x, y, 2.6), (30, 30, 30), glow=lc); f.lamp(x, y+(7 if y < 100 else -7), 22, lc, 74, 1.35)
for i_ in range(12, 20): AREAS[i_] = ring
AREAS[11] = pad
#               zone: where the giant can stand, in tiles; col: gap, plate, bevel as seen; rim: its two colours and that of the lamps
ARENA = {'boss1': dict(kind='plate', col=((34, 34, 52), (66, 68, 92), (92, 96, 124)), zone=(3, 4, 29, 21)),
    'boss2': dict(kind='sea', col=((12, 46, 78), (22, 74, 108), (70, 140, 164)), zone=(4, 2, 28, 18), rim=((112, 88, 66), (74, 58, 48), (255, 180, 90))),
    'boss3': dict(kind='roof', col=((40, 40, 62), (82, 86, 114), (118, 124, 152)), zone=(3, 2, 29, 26), rim=((150, 156, 178), (92, 96, 120), (130, 255, 200))),
    'boss4': dict(kind='check', col=((72, 104, 104), (110, 150, 146), (148, 184, 174)), zone=(3, 2, 29, 24), rim=((206, 222, 218), (60, 150, 140), (190, 240, 255))),
    'boss5': dict(kind='soil', col=((36, 28, 26), (66, 52, 42), (94, 78, 56)), zone=(4, 3, 28, 24), rim=((130, 134, 112), (86, 120, 66), (255, 232, 150))),
    'boss6': dict(kind='grate', col=((36, 28, 34), (68, 56, 60), (106, 88, 86)), zone=(3, 2, 29, 23), rim=((120, 104, 104), (196, 150, 50), (255, 160, 70))),
    'boss7': dict(kind='marble', col=((26, 32, 62), (48, 60, 104), (78, 94, 146)), zone=(3, 2, 29, 24), rim=((212, 174, 92), (120, 92, 60), (214, 230, 255))),
    'boss8': dict(kind='deck', col=((74, 80, 104), (120, 128, 154), (160, 168, 192)), zone=(3, 3, 29, 25), rim=((226, 196, 90), (66, 66, 80), (255, 210, 160))),
    'boss9': dict(kind='flesh', col=((14, 14, 34), (32, 30, 62), (58, 54, 96)), zone=(3, 2, 29, 24), rim=((196, 160, 150), (120, 60, 90), (120, 250, 235)))}
ARENA['boss10'] = ARENA['boss9']              # the same ground: only the giant's colours differ
ROOMS = {}
DOORSTEP = {(1, 7): (0, -1), (1, 8): (0, 1), (12, 7): (0, -1), (12, 8): (0, 1), (6, 1): (-1, 0), (7, 1): (1, 0), (6, 14): (-1, 0), (7, 14): (1, 0)}      # cell: which way to move
def room(name, area, seed, plan, extra=None, gain=1.25):
    p = [list(r) for r in plan.split()]
    if area != 1:                                   # things right behind the tall south wall couldn't be seen
        for y in range(1, 13):
            for x in range(16):
                if p[y][x] in 'cfo=L' and p[y+1][x] == '#' and p[y-1][x] == '.' and y > 9: p[y][x], p[y-1][x] = '.', p[y][x]
    for (y, x), (dy, dx) in DOORSTEP.items():       # nobody may start inside a thing: what stands behind a door moves along the wall
        if p[y][x] in 'cfo=L~':
            for k in range(1, 5):
                if p[y+dy*k][x+dx*k] == '.': p[y+dy*k][x+dx*k], p[y][x] = p[y][x], '.'; break
    ROOMS[name] = (area, [''.join(r) for r in p], seed, extra, gain)


room('ash1', 1, 3, """
#######..#######
##o...........##
#..............#
#..c........f..#
#...........c..#
#...===........#
.........~......
................
#...f..........#
#..........==..#
#~.........c...#
#......L.......#
##............##
#######..#######""", lambda r: wreck(r, 40, 22, 118, 40, 15))

room('boss1', 11, 11, """
#######..#######
#..............#
#..............#
#..............#
#..............#
#..............#
................
................
#..............#
#..............#
#..............#
#######..#######
#######..#######
#######..#######""")


room('boss2', 12, 12, """
################
#.WWWWWWWWWWWW.#
#.WWWWWWWWWWWW.#
#.WWWWWWWWWWWW.#
#.WWWWWWWWWWWW.#
#.WWWWWWWWWWWW.#
..WWWWWWWWWWWW..
..WWWWWWWWWWWW..
#.WWWWWWWWWWWW.#
#..............#
#..............#
#..............#
#######..#######
#######..#######""")
room('boss3', 13, 13, """
wwwwwww..wwwwwww
w..............w
w..............w
w..............w
w..............w
w..............w
................
................
w..............w
w..............w
w..............w
w..............w
w..............w
wwwwwww..wwwwwww""")
for n_, k_ in ((4, 14), (5, 15), (6, 16), (7, 17), (9, 19)): room(f'boss{n_}', k_, k_, """
#######..#######
#..............#
#..............#
#..............#
#..............#
#..............#
................
................
#..............#
#..............#
#..............#
#..............#
#######..#######
#######..#######""")
ROOMS['boss10'] = ROOMS['boss9']
room('boss8', 18, 18, """
wwwwwww..wwwwwww
wo............ow
w..............w
w..............w
w..............w
w..............w
................
................
w..............w
w..............w
w..............w
w..............w
wo............ow
wwwwwww..wwwwwww""")


def check():
    """every floor cell can be reached from every way out"""
    bad = []
    for n, (a, plan, *_) in ROOMS.items():
        if len(plan) != 14 or any(len(r) != 16 for r in plan): bad.append((n, 'size', [len(r) for r in plan])); continue
        g = grid(plan); ok = np.isin(g, list('.~D')); 
        for x0, y0, x1, y1 in GATES:
            if n == 'boss2' and y1 == 1: continue          # the sea is there
            if not ok[y0:y1, x0:x1].all(): bad.append((n, 'gate', x0, y0))
        if n not in ARENA and not all(g[c] in '.D' for c in DOORSTEP): bad.append((n, 'something behind a door', [c for c in DOORSTEP if g[c] not in '.D']))
        seen = np.zeros_like(ok); todo = [(13, 7)]
        while todo:
            y, x = todo.pop()
            if not (0 <= y < 14 and 0 <= x < 16) or seen[y, x] or not ok[y, x]: continue
            seen[y, x] = 1; todo += [(y+1, x), (y-1, x), (y, x+1), (y, x-1)]
        if (ok & ~seen).any(): bad.append((n, 'cut off', [(x, y) for y, x in np.argwhere(ok & ~seen)]))
        for y in range(14):                         # a body is 10 wide: single gaps are fine, but not as the only way
            for x in range(16):
                if g[y, x] == '~' and (x in (0, 1, 14, 15)) and y in (6, 7): bad.append((n, 'danger at a gate', x, y))
        if (g == 'c').sum()+(g == 'f').sum() > 24: bad.append((n, 'too many things'))
        if ok.sum() < 90 and n != 'boss2': bad.append((n, 'small', int(ok.sum())))
    return bad


import sys as _s
if __name__ != '__main__' and 'plans' not in _s.modules: import plans
