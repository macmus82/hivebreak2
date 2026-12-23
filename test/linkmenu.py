"""Everything around a game for two: pause, giving up, the saved game, both down, and the cable pulled on every kind of screen.
usage: linkmenu.py flow|cut-pause|cut-story|cut-armoury|cut-over|cut-menu out.png"""
import sys, time
from bot import *
t0 = time.time(); what, out = sys.argv[1], sys.argv[2]; I = []; bad = []; L.m_ser.argtypes = (vp,)
a, b = GB(dirty=3), GB(dirty=11); T = (a, b)
def both(n, ka=None, kb=None):
    if ka is not None: a.hold(ka)
    if kb is not None: b.hold(kb)
    L.m_run2(a.m, b.m, n, 30)
def tap(ka, kb='', after=14): both(4, ka, kb); both(after, '', '')
def pair(): im = Image.new('RGB', (324, 144), (90, 90, 90)); im.paste(a.shot(), (0, 0)); im.paste(b.shot(), (164, 0)); I.append(im)
def ck(t, ok): print('ok  ' if ok else 'FAIL', t); ok or bad.append(t)
def w(g, n): return g.get(n) | g.get(n, 1) << 8
IN = lambda: a.get('wy') == 128 and b.get('wy') == 128
def link():                                                  # both at the title: to the entry for two, whatever the list holds
    for g in T: g.run(1)
    tap('l', 'l'); tap('l', 'l'); pair(); tap('a', 'a', 60); n = 0
    while not (a.get('lk_on') and b.get('lk_on')) and n < 900: both(5); n += 5
    ck('linked', a.get('co') and b.get('co')); both(110)
def room(n=900):
    k = 0
    while not (IN() and a.get('gst') == 1) and k < n: tap('s'); both(20); k += 38
    both(60)
def same(ns=('area', 'depth', 'cores', 'owned', 'rs')): return [(n, a.get(n), b.get(n)) for n in ns if a.get(n) != b.get(n)]
def set_(W):                                               # change both at the same step
    poke_both(T, W); n = 0
    while not (L.m_poked(0) and L.m_poked(1)) and n < 60: both(1); n += 1
    if n >= 60: ck('changed', 0)
def out_():                                                  # open the way and leave
    d = a.get('depth'); set_([('gst', 3, 0, None), ('pl', 5 << 8, 0, 'y')])
    for _ in range(300):
        both(1)
        if a.get('depth') != d: break
    both(120)
DOWN = [q for i in (0, 1) for q in (('pl', 0, i, 'hp'), ('pl', 3, i, 'act'), ('pl', 95, i, 't'))]
L.m_poked.argtypes = (C.c_int,); L.m_idle.argtypes = (vp, C.c_int, C.c_int); L.m_snap.restype = u8p; L.m_snap.argtypes = (vp,)
for g in T: L.m_idle(g.m, g.sym['_frame'] & 0xFFFF, (g.sym['_frame'] & 0xFFFF)+0x74)
def alone(t):
    pair(); L.m_cut(a.m, b.m); a.hold(''); b.hold('')
    for g in T: g.run(400)
    pair(); ck(t+': both know', not (a.get('lk_on') or b.get('lk_on') or a.get('co') or b.get('co')))
    for g in T:                                              # and each of them can play on
        k = Bot(g, 5); n = m = 0
        while m < 400 and n < 300:
            n += 1
            if g.get('wy') == 128: k.play(10); m += 10
            else: g.tap('s' if n % 3 else 'a'); g.run(15)
        print('   plays on:', m, 'frames, area', g.get('area'), 'kills', w(g, 'kills')); m >= 400 or bad.append(t+': stuck')
    pair()
both(200, '', ''); tap('s', 's', 40); L.m_link(a.m, b.m); link()
if what == 'cut-menu': alone('in the menu')
else:
    tap('a'); tap('a'); pair(); tap('a', '', 100)
    if what == 'cut-story': pair(); alone('in the story')
    else:
        room(); ck('in the first room together', IN() and not same()); out_(); ck('second room', a.get('depth') == 1 and not same()); pair()
        if what == 'flow':
            tap('', 's', 40); pair(); s0 = [w(g, 'secs') for g in T]; both(150); ck('the second player can pause, time stands still', [w(g, 'secs') for g in T] == s0); tap('s', '', 50); both(90); ck('the first one goes on', [w(g, 'secs') for g in T] != s0 and not same())
            tap('', 's', 40); tap('', 'e'); tap('', 'e', 200); pair(); ck('gave up: back at the title, alone', not a.get('co') and not b.get('co') and not a.get('lk_on'))
            tap('s', 's', 40); link(); pair(); ck('the game for two is offered', a.get('sv', 2) == 1 and b.get('sv', 2) == 1); tap('a'); tap('a', '', 100); room(); pair(); ck('continues in the second room', a.get('depth') == 1 and b.get('depth') == 1 and not same())
            set_(DOWN)
            both(420); pair(); tap('', 'r'); tap('r'); pair(); tap('', 'a', 100); room(); pair(); ck('both down, try again', IN() and a.get('deaths') == 1 and b.get('deaths') == 1 and not same()); A, B = Bot(a, 1), Bot(b, 2); A.me = lambda: a.get('cur'); B.me = lambda: b.get('cur')
            for _ in range(300): both(2, A.think(), B.think())
            both(4)
            ck('still the same game', a.get('area') == b.get('area') and a.get('secs') == b.get('secs') and a.get('lk_on')); pair()
        elif what == 'cut-pause': tap('s', '', 40); alone('while paused')
        elif what == 'cut-over':
            set_(DOWN)
            both(420); alone('both down')
        elif what == 'cut-armoury':
            set_([('area', 1, 0, None), ('depth', 4, 0, None)]); set_([('gst', 3, 0, None), ('pl', 5 << 8, 0, 'y')])
            for _ in range(250):                             # the giant, the story, the armoury (its song tells)
                both(12)
                if a.get('song_now') == 15: break
                if IN(): set_([('pl', 6, i, 'hp') for i in (0, 1)]+([('bo_on', 0, 0, None), ('gst', 3, 0, None)] if a.get('task') == 5 and a.get('depth') == 5 else []))
                else: tap('a')
            ck('in the armoury', a.get('song_now') == 15 and b.get('song_now') == 15); both(120); tap('a', 'r', 40); alone('in the armoury')
pair(); print('ok' if not bad else 'FAILED '+str(bad), round(time.time()-t0, 1), 's'); sheet(I, 4, out, 1)
