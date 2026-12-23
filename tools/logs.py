"""The nine pieces of evidence: what is still on the screen of a cracked slate that somebody dropped."""
import math
from scenes import *
from story import eye
X0, Y0, X1, Y1 = 30, 9, 130, 71                                  # the screen
CY, CD, AM, RD, WH, BK = (96, 226, 226), (30, 96, 108), (255, 190, 84), (240, 74, 62), (226, 250, 244), (8, 24, 34)


def man(p, x, y, h, c, eyes=None):
    """somebody standing, in outline"""
    w = h*.2; p.disc(x, y-h*.88, h*.13, c); p.poly([(x-w, y-h*.68), (x-w*.6, y-h*.76), (x+w*.6, y-h*.76), (x+w, y-h*.68), (x+w*.7, y-h*.36), (x+w*.6, y), (x+w*.1, y), (x, y-h*.34), (x-w*.1, y), (x-w*.6, y), (x-w*.7, y-h*.36)], c)
    if eyes: p.rect(x-h*.07, y-h*.91, x-h*.01, y-h*.86, eyes); p.rect(x+h*.02, y-h*.91, x+h*.08, y-h*.86, eyes)
def wave(p, x0, x1, y, f, c, w=1.1):
    q = [(x, y-f((x-x0)/(x1-x0))) for x in np.arange(x0, x1+.5, 1.)]; [p.line(*a, *b, w, c) for a, b in zip(q, q[1:])]
def bug(p, x, y, r, c):
    p.disc(x, y+r*.5, r*.62, c); p.disc(x, y-r*.45, r*.42, c)
    for s in (-1, 1):
        for k in (-.5, .1, .7): p.line(x, y+k*r*.6, x+s*r*1.05, y+k*r*1.5-r*.2, .9, c); p.line(x+s*r*1.05, y+k*r*1.5-r*.2, x+s*r*1.25, y+k*r*1.5+r*.5, .8, c)


def shaft(p):                                                    # a speaker on a wire, and an answer from below
    p.rect(X0, Y0, 66, Y1, (18, 52, 62)); p.rect(94, Y0, X1, Y1, (18, 52, 62)); [p.line(66, y, 62, y+3, 1, CD) or p.line(94, y+4, 98, y+7, 1, CD) for y in range(14, 70, 9)]
    p.line(80, Y0, 80, 26, 1.2, WH); p.poly([(76, 26), (84, 26), (88, 34), (72, 34)], AM)
    for i in range(3): a = np.arctan2(p.y-32, p.x-80); p.lay(np.clip(1.2-abs(np.hypot(p.x-80, p.y-32)-(7+i*5)), 0, 1)*((a > .7) & (a < 2.44)), AM, .95-.25*i) if 0 else p.lay(np.clip(1.2-abs(np.hypot(p.x-80, p.y-32)-(7+i*5)), 0, 1)*((a > .7) & (a < 2.44))*(1-.25*i), AM)
    for i in range(3): a = np.arctan2(p.y-74, p.x-80); p.lay(np.clip(1.2-abs(np.hypot(p.x-80, p.y-74)-(8+i*5)), 0, 1)*((a < -.7) & (a > -2.44))*(1-.25*i), RD)
def notes(p):                                                    # four go out, five come back
    p.rect(X0, 39, X1, 40, CD)
    for i in range(4): x = 44+i*14; p.disc(x, 28-(i % 2)*6, 3.4, AM); p.line(x+3, 28-(i % 2)*6, x+3, 16-(i % 2)*3, 1.2, AM)
    for i in range(5): x = 44+i*17; p.disc(x, 62-(i % 3)*5, 3.4, RD); p.line(x+3, 62-(i % 3)*5, x+3, 49-(i % 3)*3, 1.2, RD)
    p.poly([(112, 20), (120, 25), (112, 30)], AM); p.poly([(40, 47), (32, 52), (40, 57)], RD) if 0 else None
def sleepers(p):                                                 # rows of beds in a wagon, from above
    p.rect(34, 16, 126, 65, (20, 58, 68)); p.rect(34, 38, 126, 43, (12, 34, 44)); [p.rect(x, 13, x+7, 16, CD) or p.rect(x, 65, x+7, 68, CD) for x in range(40, 124, 14)]
    for r in range(2):
        for i in range(7): x, y = 38+i*12.6, 18+r*26; p.rect(x, y, x+9, y+18, (52, 126, 132)); p.disc(x+4.5, y+3.6, 2.2, WH); p.rect(x+2, y+6.6, x+7, y+16, CY); p.rect(x+2, y+11, x+7, y+12, CD)
    p.rect(38+4*12.6, 44, 38+4*12.6+9, 62, (90, 26, 34)); p.disc(38+4*12.6+4.5, 47.6, 2.2, RD)
def listen(p):                                                   # a crowd, all facing one loudspeaker
    p.glow(80, 20, 40, (60, 180, 180), .35); p.poly([(72, 12), (88, 12), (84, 20), (76, 20)], AM)
    for i in range(3): a = np.arctan2(p.y-18, p.x-80); p.lay(np.clip(1.1-abs(np.hypot(p.x-80, p.y-18)-(7+i*5)), 0, 1)*((a > .6) & (a < 2.54))*(1-.25*i), AM)
    for i in range(8): man(p, 37+i*12.3, 62, 26, (22, 66, 76), None)
    for i in range(7): man(p, 43+i*12.3, 74, 31, (50, 132, 138) if i != 4 else RD, WH)
def dome(p):                                                     # what grows under glass, week by week
    p.lay(np.clip(1.3-abs(np.hypot((p.x-80)/1.35, p.y-66)-32), 0, 1), CY); [p.line(80, 66, 80+math.cos(a)*43, 66-math.sin(a)*32, .8, CD) for a in (.5, 1., 1.57, 2.14, 2.64)]; p.rect(X0+4, 65, X1-4, 67, CY)
    for i, h in enumerate((5, 9, 15, 24)):
        x = 50+i*19; p.line(x, 65, x+S(i)*2, 65-h, 1.6, (110, 220, 120)); p.disc(x+S(i)*2, 65-h, 2+i*1.5, RD if i == 3 else AM); [p.line(x, 65-h*.5, x+s*(2+i*1.6), 65-h*.7, 1.1, (110, 220, 120)) for s in (-1, 1)]
    p.disc(80+27, 38, 3.2, (255, 230, 160)); p.line(34, 24, 46, 14, 1, AM) if 0 else None
def links(p):                                                    # chain links counted, men not
    for r in range(3):
        for i in range(6): x, y = 40+i*9.2, 18+r*10; p.lay(np.clip(1.3-abs(np.hypot((p.x-x)/1.5, (p.y-y)*1.1)-3), 0, 1), AM)
    p.line(100, Y0, 100, Y1, 1., CD); [p.rect(106, 16+i*6, 106+(18 if i % 2 else 13), 18+i*6, CY) for i in range(5)]
    p.rect(X0, 49, 100, 50, CD)
    for i in range(6): man(p, 40+i*10, 69, 16, (36, 92, 100))
    p.line(36, 67, 94, 54, 1.8, RD); p.rect(106, 56, 124, 62, RD); p.rect(108, 58, 122, 60, BK)
def force(p):                                                    # the hive with numbers on
    for r in range(2):
        for i in range(4):
            x, y = 34+i*24, 13+r*29; p.rect(x, y, x+21, y+26, (18, 54, 64)); p.rect(x, y, x+21, y+1, CD); bug(p, x+10.5, y+11, 6, CY if (r, i) != (1, 2) else RD); [p.rect(x+3+k*2.6, y+22, x+4.4+k*2.6, y+25, AM) for k in range(6) if (k*7+i*3+r) % 4]
def caller(p):                                                   # a ring in orbit, and every star answers
    p.disc(80, 40, 30, (12, 40, 52)); r = np.hypot(p.x-80, p.y-40); p.lay(np.clip(1.6-abs(r-9), 0, 1), WH); p.disc(80, 40, 4, RD); [p.line(80+math.cos(a)*4, 40+math.sin(a)*4, 80+math.cos(a)*9, 40+math.sin(a)*9, 1.2, WH) for a in np.arange(6)*math.pi/3]
    for k in (16, 23, 30): p.lay(np.clip(1.-abs(r-k), 0, 1)*(1.1-k*.022), RD)
    for x, y in ((38, 18), (46, 58), (60, 14), (102, 13), (118, 26), (122, 56), (100, 64), (36, 40), (64, 66)): d = math.hypot(80-x, 40-y); p.line(x, y, x+(80-x)*10/d, y+(40-y)*10/d, .9, AM, .8); p.disc(x, y, 2.4, AM)
def back(p):                                                     # the song, and the song turned round
    f = lambda t: (6*math.sin(t*19)+4*math.sin(t*43+1))*(.25+.75*t)*1.1; wave(p, 36, 124, 25, f, RD, 1.4); wave(p, 36, 124, 56, lambda t: f(1-t), (130, 240, 150), 1.4)
    p.rect(X0, 40, X1, 41, CD); p.poly([(116, 36), (124, 40.5), (116, 45)], RD); p.poly([(44, 36), (36, 40.5), (44, 45)], (130, 240, 150)); p.rect(108, 40, 116, 41, RD); p.rect(44, 40, 52, 41, (130, 240, 150))
SHOW = [shaft, notes, sleepers, listen, dome, links, force, caller, back]


def log(n):
    p = Pic(seed=40+n); g = p.noise(16, 10, 3); p.I = np.stack([.12+.10*g, .11+.09*g, .15+.11*g], -1); p.glow(20, 4, 110, (120, 130, 170), .16); r = np.random.default_rng(60+n)
    for _ in range(50): x, y, w = r.random()*160, r.random()*96, 1+r.random()*3; p.poly([(x, y), (x+w, y-w*.5), (x+w*1.6, y+w*.4), (x+w*.5, y+w*.8)], (72, 68, 86) if r.random() < .6 else (24, 22, 34))
    for i in range(3): x, y, a = (12, 146, 18)[i]+r.random()*6-3, (34, 66, 78)[i]+r.random()*10-5, r.random()*3; p.line(x, y, x+math.cos(a)*7, y+math.sin(a)*7, 3.2, (150, 96, 40)); p.line(x+.6, y-.8, x+.6+math.cos(a)*6, y-.8+math.sin(a)*6, 1., (255, 214, 130))
    p.poly([(26, 6), (134, 6), (140, 12), (140, 88), (132, 94), (28, 94), (22, 88), (22, 12)], (10, 8, 16), .8); p.poly([(24, 3), (132, 3), (137, 8), (137, 85), (130, 91), (26, 91), (20, 85), (20, 9)], (62, 68, 86)); p.poly([(24, 3), (132, 3), (137, 8), (22, 8), (20, 9)], (150, 160, 180)); p.rect(20, 9, 22, 85, (112, 122, 144)); p.rect(134, 9, 137, 85, (34, 36, 50)); p.rect(26, 88, 130, 91, (30, 32, 46))
    p.rect(X0-3, Y0-3, X1+3, Y1+3, (18, 18, 28)); p.rect(X0, Y0, X1, Y1, BK); keep = p.I.copy(); SHOW[n-1](p); k = ((p.x >= X0) & (p.x < X1) & (p.y >= Y0) & (p.y < Y1))[..., None]; p.I = np.where(k, p.I, keep)
    p.lay(k[..., 0]*((p.y.astype(int) % 2) == 0)*.28, (4, 16, 24)); p.glow(80, 40, 70, (40, 120, 130), .10)
    eye(p, 80, 81, 5, (190, 200, 214)); [p.rect(x, 78, x+10, 83, (36, 38, 54)) or p.rect(x, 78, x+10, 79, (120, 130, 150)) for x in (34, 48, 102, 116)]; p.disc(66, 81, 1.8, RD)
    cx, cy = ((118, 18), (44, 60), (120, 62))[n % 3]                # where it hit the ground
    for i in range(7):
        a = i*.9+n; x, y = cx, cy
        for j in range(3): nx, ny = x+math.cos(a)*(5+r.random()*6), y+math.sin(a)*(4+r.random()*5); a += (r.random()-.5)*1.1; p.lay(np.clip(1.1-np.abs((p.x-x)*(ny-y)-(p.y-y)*(nx-x))/(math.hypot(nx-x, ny-y)+1e-6), 0, 1)*((p.x >= min(x, nx)-.5) & (p.x <= max(x, nx)+.5) & (p.y >= min(y, ny)-.5) & (p.y <= max(y, ny)+.5))*k[..., 0]*.8, (200, 236, 236)); x, y = nx, ny
    if n > 3:                                                    # the later ones were not put down by hand
        q = p.noise(9, 6, 5+n); sx, sy = ((30, 80), (134, 24), (126, 84))[n % 3]; p.lay((np.hypot(p.x-sx, p.y-sy)+(q-.5)*22 < 12)*.9, (112, 20, 32)); [p.disc(sx+(r.random()-.5)*34, sy+(r.random()-.5)*26, .8+r.random()*1.4, (132, 24, 36)) for _ in range(9)]
    return p.bloom(.3, 3).done(1.05)
PICS = {f'log{n}': (lambda n=n: log(n)) for n in range(1, 10)}
