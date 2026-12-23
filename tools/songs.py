"""The music of HIVEBREAK 2. Every song has two halves: a stem (drums, bass, guitars, choirs), worked out here and streamed from
the cartridge, and notes for the two tone channels and the noise channel that play on top of it.
Melodies: note/length in sixteenths, ./length rests, @name changes the voice, | ends a bar (each bar is checked to be 16 long)."""
import numpy as np
from synth import *
N = {'c': 0, 'c#': 1, 'db': 1, 'd': 2, 'd#': 3, 'eb': 3, 'e': 4, 'f': 5, 'f#': 6, 'gb': 6, 'g': 7, 'g#': 8, 'ab': 8, 'a': 9, 'a#': 10, 'bb': 10, 'b': 11}
def num(t): return N[t[:-1]]+12*(int(t[-1])+1)                    # midi: c4 = 60
Q = {'m': (0, 3, 7), 'M': (0, 4, 7), 'd': (0, 3, 6), 'p': (0, 1, 7), '5': (0, 7, 12), '7': (0, 3, 10), 'M7': (0, 4, 11), 's': (0, 5, 7)}
def chord(c): r, q = c.split(':') if ':' in c else (c, 'm'); r = num(r); return r, [r+k for k in Q[q]]

# voices of the tone channels: duty, envelope, arpeggio, vibrato depth, delay, second duty, after how many frames
ARP = [(0, 0, 0, 0), (0, 3, 7, 12), (0, 4, 7, 12), (0, 7, 12, 7), (0, 3, 6, 9), (0, 12, 0, 12), (0, 1, 7, 12), (0, 5, 7, 12)]
VOICE = {'lead': (0x80, 0x85, 0, 2, 12, 0x40, 4), 'bright': (0x40, 0x74, 0, 2, 10, 0x00, 3), 'soft': (0x80, 0x66, 0, 2, 14, 0x80, 0), 'echo': (0x40, 0x34, 0, 1, 8, 0x80, 6), 'hero': (0x80, 0x97, 0, 3, 14, 0x40, 10),
         'siren': (0x40, 0x77, 0, 4, 4, 0x80, 8), 'pluck': (0x00, 0x61, 0, 0, 0, 0x40, 2), 'tick': (0x00, 0x41, 0, 0, 0, 0x00, 0), 'stab': (0x40, 0x72, 1, 0, 0, 0x80, 3), 'stabM': (0x40, 0x72, 2, 0, 0, 0x80, 3), 'stab5': (0x80, 0x72, 3, 0, 0, 0x40, 3),
         'dim': (0x40, 0x63, 4, 0, 0, 0x80, 3), 'oct': (0x80, 0x63, 5, 0, 0, 0x40, 4), 'bell': (0x00, 0x63, 0, 1, 10, 0x40, 1), 'low': (0x80, 0x65, 0, 1, 20, 0x40, 6), 'wide': (0x80, 0x57, 1, 0, 0, 0x40, 12), 'wideM': (0x80, 0x57, 2, 0, 0, 0x40, 12)}
VN = list(VOICE); HATS = {'h': 1, 'o': 2, 's': 3, 'r': 4, 'c': 5, 'n': 6}      # closed, open, snare top, shaker, crash, gust
def notes(txt, shift=0):
    o = bytearray(); tot = 0; bar = 0
    for t in txt.split():
        if t == '|': assert bar == 16, (txt[:60], 'bar of', bar); bar = 0; continue
        if t[0] == '@': o.append(0xC0 | VN.index(t[1:])); continue
        n, l = t.split('/') if '/' in t else (t, 1); l = int(l); bar += l; tot += l; o += bytes((0 if n == '.' else num(n)+shift-23, l))
    assert bar in (0, 16), (txt[-60:], bar); return bytes(o)+b'\xff', tot
def hats(txt):
    o = bytearray(); txt = txt.replace(' ', ''); i = 0
    while i < len(txt):
        j = i+1
        while j < len(txt) and txt[j] == '.' and j-i < 60: j += 1
        o += bytes((HATS.get(txt[i], 0), j-i)); i = j
    return bytes(o)+b'\xff', len(txt)
NM = ['c', 'c#', 'd', 'd#', 'e', 'f', 'f#', 'g', 'g#', 'a', 'a#', 'b']
def nm(m): return NM[m % 12]+str(m//12-1)
def arp(ch, pat, v='pluck', up=12):
    """rolls through the chord of each bar; pat: 16 of 0-5 or ."""
    o = ['@'+v]
    for c in ch:
        r, k = chord(c); k = k+[x+12 for x in k]; i = 0
        while i < 16:
            j = i+1
            while j < 16 and pat[j] == '-': j += 1
            o.append(('.' if pat[i] == '.' else nm(k[int(pat[i])]+up))+f'/{j-i}'); i = j
        o.append('|')
    return ' '.join(o)
def stabs(ch, pat, up=12):
    o = []
    for c in ch:
        r, k = chord(c); q = c.split(':')[1] if ':' in c else 'm'; o.append('@'+{'m': 'stab', 'M': 'stabM', '5': 'stab5', 'd': 'dim'}.get(q, 'stab')); i = 0
        while i < 16:
            j = i+1
            while j < 16 and pat[j] in ('.' if pat[i] == '.' else '-'): j += 1
            o.append(('.' if pat[i] == '.' else nm(r+up))+f'/{j-i}'); i = j
        o.append('|')
    return ' '.join(o)
def echo(txt, d=3, v='echo'):
    """the same tune, later and softer"""
    t = [x for x in txt.split() if x[0] not in '@|']; o = [f'./{d}']; left = d
    for x in t: n, l = (x.split('/')+[1])[:2]; o.append(f'{n}/{l}')
    tot = sum(int(x.split('/')[1]) for x in o)-d; out = ['@'+v]; pos = 0
    for x in o:
        n, l = x.split('/'); l = min(int(l), tot-pos)
        while l > 0: k = min(l, 16-pos % 16); out.append(f'{n}/{k}') if pos % 16+l <= 16 or n == '.' else out.append(f'{n}/{k}'); pos += k; l -= k; out += ['|'] if pos % 16 == 0 else []; n = '.' if l > 0 else n
    return ' '.join(out)

# ------------------------------------------------------------ stems
B = {'saw': b_saw, 'dirt': b_dirt, 'sub': b_sub, 'reese': b_reese, 'fm': b_fm, 'acid': b_acid}
def stem(R, bars, ch, drums, bass=None, gt=None, pads=None, extra=None, mix=(1., .62, .5, .34), loud=1.):
    """ch: a chord a bar. drums: one or more strings of 16, bar after bar. bass: (voice, pattern): r root, o octave, f fifth, t third,
    s seventh, u a semitone up, d one down, - hold. gt: x open, m muted, - hold. pads: (kind, vowel)"""
    row = R*SR//256; n = bars*16*row; o = np.zeros(n+2*SR); L = lambda x: x if isinstance(x, (list, tuple)) else [x]
    def put(x, r, g): o[int(r*row):int(r*row)+len(x)] += x*g
    for b in range(bars):
        for lay in L(drums):
            p = lay[b % len(lay)] if isinstance(lay, (list, tuple)) else lay
            for i, c in enumerate(p.replace(' ', '')):
                if c != '.': put(drum(c.lower()), b*16+i, mix[0]*(1. if c.islower() else .55))
        r, ks = chord(ch[b % len(ch)])
        if bass:
            v, p = bass; p = p[b % len(p)] if isinstance(p, (list, tuple)) else p; lo = r
            while lo > 43: lo -= 12
            while lo < 31: lo += 12
            i = 0
            while i < 16:
                j = i+1
                while j < 16 and p[j] == '-': j += 1
                if p[i] != '.': put(B[v](lo+{'r': 0, 'o': 12, 'f': 7, 't': 3, 'T': 4, 's': 10, 'u': 1, 'd': -1, 'w': -2, 'q': 5}[p[i]], (j-i)*row/SR), b*16+i, mix[1])
                i = j
        if gt:
            p = gt[b % len(gt)] if isinstance(gt, (list, tuple)) else gt; g = r
            while g > 51: g -= 12
            while g < 39: g += 12
            i = 0
            while i < 16:
                j = i+1
                while j < 16 and p[j] == '-': j += 1
                if p[i] != '.': put(gtr(g+{'x': 0, 'm': 0, 'u': 1, 'M': 1, 't': 3, 'q': 5}[p[i]], (j-i)*row/SR, p[i] in 'mM'), b*16+i, mix[2])
                i = j
        if pads:
            k, v = pads; ks = [x if x < 72 else x-12 for x in ks]; s = 16*row/SR+.05
            put(choir(ks, s, v) if k == 'choir' else pad(ks, s) if k == 'pad' else drone(ks[0]-24, s), b*16, mix[3])
    if extra: extra(o, put, row)
    o[:2*SR] += o[n:n+2*SR]*1.; o = o[:n]                          # tails run on into the start
    return ready(o, loud)

class Song:
    def __init__(s, name, R): s.name = name; s.R = R; s.stems = []; s.secs = []; s.order = []; s.loop = 0
    def stem(s, bars, *a, **k): s.stems.append((bars, a, k)); return len(s.stems)-1
    def sec(s, st, lead=None, harm=None, hat=None):
        bars = s.stems[st][0]; n = bars*16; f = lambda t, fn: fn(t) if t else (bytes((0, min(n, 255), 0xff)), n)
        L, H, C = f(lead, notes), f(harm, notes), f(hat*(n//len(hat.replace(' ', ''))) if hat else None, hats)
        for x, w in ((L, 'lead'), (H, 'harmony'), (C, 'hats')): assert x[1] == n, (s.name, len(s.secs), w, x[1], n)
        s.secs.append((st, L[0], H[0], C[0])); return len(s.secs)-1
    def play(s, *o, loop=0): s.order = list(o); s.loop = loop; return s

def make():
    S = []
    # ---- the theme. The first game's title tune comes back, and this time it finds an answer
    s = Song('title', 30); ch = ['d3', 'bb2:M', 'g2', 'a2:M']; ch2 = ['d3', 'f3:M', 'bb2:M', 'a2:M']; H8 = 'h.h.h.hhh.h.h.h.'
    a = s.stem(4, ch, ['b.......v.......', 'b...............', 'b.......v.......', 'b.......v.v.uutt'], ('sub', 'r---------------'), None, ('choir', 'a'), mix=(.8, .5, .5, .6))
    b = s.stem(4, ch, ['k.....k.s.......', 'k..k..k.s.....k.', 'k.....k.s.......', 'k..k..k.s..tuuvv'], ('saw', 'r.r.r.r.r.r.r.o.'), None, ('choir', 'a'), mix=(1., .55, .5, .4))
    c = s.stem(4, ch2, ['x..k..k.s..k....', 'k..k..k.s..k..k.'], ('dirt', 'r.rrr.r.r.rrr.of'), 'x-------x-----x-', None)
    A1 = './16 | ./16 | ./16 | ./16 |'; T1 = '@hero d5/6 a4/2 f4/4 d5/4 | e5/2 f5/10 d5/4 | g4/6 bb4/2 d5/4 c5/4 | c#5/12 a4/4 |'; T2 = '@hero f5/6 e5/2 d5/4 a5/4 | g5/2 f5/6 d5/4 bb4/4 | g5/4 f5/4 d5/4 bb4/4 | a4/4 c#5/4 e5/4 g5/4 |'
    T3 = '@hero a5/6 g5/2 f5/4 d5/4 | c5/4 f5/4 a5/6 g5/2 | f5/4 d5/4 bb5/6 a5/2 | a5/4 g5/2 f5/2 e5/4 c#5/4 |'; T4 = '@hero d5/6 f5/2 a5/4 d6/4 | c6/6 a5/2 f5/4 c5/4 | d5/4 f5/4 bb5/4 d6/4 | c#6/8 a5/4 e5/4 |'
    I0 = arp(ch, '0-2-4-2-3-2-4-2-', 'bell', 24); s.sec(a, A1, I0); s.sec(b, T1, arp(ch, '0123210301232103', 'pluck', 24), H8); s.sec(b, T2, arp(ch, '0123210301232103', 'pluck', 24), H8); s.sec(c, T3, echo(T3), 'h.hhs.h.h.hhs.hh'); s.sec(c, T4, arp(ch2, '0213021302130213', 'pluck', 24), 'h.hhs.h.h.hhs.hh')
    S.append(s.play(0, 0, 1, 2, 3, 4, 1, loop=1))
    # ---- story
    s = Song('story', 36); ch = ['d3', 'bb2:M', 'f3:M', 'c3:M']
    a = s.stem(4, ch, ['b...............', '................'], ('sub', 'r---------------'), None, ('choir', 'o'), mix=(.5, .4, .5, .8)); s.sec(a, './16 | ./8 @soft a4/4 d5/4 | c5/8 a4/8 | g4/12 ./4 |', arp(ch, '0---2---4---2---', 'bell', 24)); s.sec(a, '@soft f5/8 e5/4 d5/4 | d5/8 bb4/4 f4/4 | a4/8 c5/4 f5/4 | e5/8 g5/4 e5/4 |', arp(ch, '0-2-4-5-4-2-0-2-', 'bell', 24))
    S.append(s.play(0, 0, 1))
    # ---- 1 crash site: burning, fast, E minor
    s = Song('ash', 26); ch = ['e3', 'c3:M', 'd3:M', 'b2:M']; c2 = ['e3', 'g3:M', 'a3', 'b2:M']; c3 = ['c3:M', 'd3:M', 'e3', 'e3']
    a = s.stem(4, ch, ['k..k..k.s..k....', 'k..k..k.s..k.k..'], ('dirt', 'r-r.r.rrr-r.r.of'), 'm.mmx-..m.mmx-x-', None)
    b = s.stem(4, c2, ['x..k..k.s..k..k.', 'k..k..k.s..k.ss.'], ('dirt', 'r-r.r.rrr-r.r.of'), 'x-----m.x-----mm', None)
    c = s.stem(4, c3, ['k.......s.......', 'k.....k.s.....k.', 'k.......s.......', 'k.k.s.s.ssssttuu'], ('saw', 'r---------------'), None, ('choir', 'a'))
    L1 = '@lead e4/3 g4/3 b4/3 a4/2 g4/1 f#4/2 g4/2 | e4/6 c4/4 e4/2 g4/4 | f#4/3 a4/3 d5/3 c5/2 b4/1 a4/2 f#4/2 | b4/10 a#4/2 b4/2 d#5/2 |'
    L2 = '@hero e5/3 d5/3 b4/4 g4/2 b4/2 d5/2 | d5/6 b4/4 g4/6 | a4/2 b4/2 c5/3 b4/1 a4/4 e4/4 | f#4/4 b4/4 d#5/4 f#5/4 |'
    L3 = '@siren g5/8 e5/4 c5/4 | f#5/8 d5/4 a4/4 | e5/6 f#5/2 g5/4 b5/4 | b5/8 a5/4 g5/2 f#5/2 |'
    HH = 'h.h.o.h.h.h.o.hh'; s.sec(a, './16 | ./16 | ./16 | ./16 |', stabs(ch, '..x-..x-..x-.x-.'), HH); s.sec(a, L1, stabs(ch, '..x-..x-..x-.x-.'), HH); s.sec(b, L2, echo(L2), 'c.h.o.h.h.h.o.hhh.h.o.h.h.h.o.hh'); s.sec(c, L3, arp(c3, '0123012301230123', 'pluck', 24), 'r.r.r.r.r.r.r.r.'); s.sec(b, L2, arp(c2, '0241024102410241', 'pluck', 24), HH)
    S.append(s.play(0, 1, 1, 2, 3, 4, 1, 2, loop=1))
    # ---- 2 drowned docks: slow, deep, G minor
    s = Song('docks', 30); ch = ['g3', 'g3', 'eb3:M', 'd3:M']; c2 = ['c3', 'g3', 'ab3:M', 'd3:M']
    a = s.stem(4, ch, ['k.....k.....k...', '....s.......s..S'], ('reese', 'r--r..o-r--.s-f-'), None, None)
    b = s.stem(4, c2, ['k.....k...k.k...', '....s..S....s...'], ('reese', 'r-----r-o-----f-'), None, ('choir', 'u'), mix=(1., .6, .5, .5))
    c = s.stem(4, ch, ['k..k..k..k..k.k.', '....c.......c.cc'], ('acid', 'r.rro.r.rr.or.sf'), None, None)
    L1 = '@lead d4/4 g4/3 f4/3 d4/4 c4/2 | d4/12 ./4 | bb3/2 c4/2 d4/2 eb4/2 g4/3 bb4/3 a4/2 | a4/4 f#4/4 d4/8 |'; L2 = '@siren eb5/8 d5/4 c5/4 | d5/8 bb4/4 g4/4 | c5/6 ab4/2 eb5/4 c5/4 | d5/8 f#5/4 a5/4 |'
    L3 = '@bright g4/1 ./1 g4/1 bb4/2 ./1 d5/2 ./2 c5/2 bb4/2 c5/2 | d5/2 g4/6 ./2 f4/2 g4/4 | eb5/2 ./1 eb5/2 ./1 d5/2 c5/2 bb4/2 g4/4 | a4/2 c5/2 d5/4 f#5/4 a5/4 |'
    H2 = 'r...h.r.r...h.ro'; s.sec(a, L1, stabs(ch, '....x-......x-..'), H2); s.sec(a, './16 | ./8 @bell d5/4 g5/4 | bb5/6 a5/2 g5/8 | f#5/8 d5/8 |', stabs(ch, '....x-..x-..x-..'), H2); s.sec(b, L2, arp(c2, '0-2-3-4-3-2-1-2-', 'bell', 12), 'r...r...r...r...'); s.sec(c, L3, echo(L3, 3), 'h.hhh.hoh.hhh.ho')
    S.append(s.play(1, 0, 2, 3, 0, 3, 2))
    # ---- 3 night line: the rhythm of the rails, A minor
    s = Song('train', 23); ch = ['a2', 'a2', 'f2:M', 'g2:M']; c2 = ['d3', 'f2:M', 'a2', 'e3:M']
    a = s.stem(4, ch, ['k..kk..kk..kk..k', 's..ss..ss..ss.ss'.upper(), '....s.......s...'], ('acid', 'rrorrrorrrorrsof'), None, None, mix=(.9, .55, .5, .3))
    b = s.stem(4, c2, ['x..k..k...kk..k.', '....s.......s..s'], ('dirt', 'r.rrr.rrr.rrr.of'), 'x---x---x-m.x-m.', None)
    c = s.stem(4, ch, ['k...k...k...k...', '..A...A...A...A.'], ('saw', 'r---r-r-r---r-f-'), None, ('pad', ''), mix=(1., .55, .5, .45))
    L1 = '@lead a4/2 c5/2 e5/3 d5/3 c5/2 d5/2 b4/2 | a4/6 g4/2 a4/8 | f4/2 a4/2 c5/3 b4/3 a4/2 c5/2 e5/2 | d5/6 b4/2 g4/4 b4/4 |'; L2 = '@hero f5/4 e5/2 d5/4 a4/2 d5/4 | c5/4 a4/2 f4/4 a4/2 c5/4 | e5/4 d5/2 c5/4 a4/2 e5/4 | g#5/4 e5/4 b4/4 e5/4 |'
    L3 = '@siren e5/12 d5/4 | c5/8 a4/8 | a5/12 g5/4 | f5/4 e5/4 d5/8 |'; H3 = 'hhohhhohhhohhhoh'
    s.sec(a, './16 | ./16 | ./16 | ./16 |', arp(ch, '0123012301230123', 'tick', 24), H3); s.sec(a, L1, arp(ch, '0.2.3.2.0.2.3.4.', 'pluck', 24), H3); s.sec(b, L2, echo(L2, 2), 'hhohhhohhhohhhoh'); s.sec(c, L3, arp(ch, '0123210301232103', 'pluck', 24), 'h...h...h...h.h.'); s.sec(b, L2, arp(c2, '0123012301230123', 'pluck', 24), H3)
    S.append(s.play(0, 1, 1, 2, 4, 3, 1, 2, loop=1))
    # ---- 4 quarantine: a heartbeat and a corridor, C minor
    s = Song('ward', 32); ch = ['c3', 'ab2:M', 'f2', 'g2:M']; c2 = ['c3', 'db3:M', 'c3', 'b2:d']
    a = s.stem(4, ch, ['v.v.........v...', '................'], ('sub', 'r---......r-....'), None, ('drone', ''), mix=(.9, .7, .5, .5))
    b = s.stem(4, c2, ['k.k.......k.....', '........s.......', '......A.......A.'], ('fm', 'r-..r-..r-....u-'), None, ('choir', 'u'), mix=(1., .6, .5, .5))
    c = s.stem(4, ch, ['k..k....k.k.....', '....s.......s..S'], ('fm', 'r.rr..r.r..r.of.'), None, None)
    L1 = '@bell g5/4 ab5/4 g5/4 eb5/4 | c5/12 ./4 | f5/4 g5/4 ab5/4 f5/4 | d5/8 b4/8 |'; L2 = '@siren g5/12 ab5/4 | f5/8 db5/8 | eb5/12 d5/4 | d5/8 f5/8 |'; L3 = '@bright c5/2 ./1 c5/2 ./1 eb5/2 d5/2 c5/2 b4/2 c5/2 | ab4/4 eb4/4 ab4/4 c5/4 | ab4/2 ./1 ab4/2 ./1 c5/2 bb4/2 ab4/2 g4/2 ab4/2 | b4/4 d5/4 g5/4 f5/4 |'
    s.sec(a, './16 | ./16 | ./16 | ./16 |', arp(ch, '0...2...1...3...', 'bell', 24)); s.sec(a, L1, arp(ch, '0.1.2.1.0.1.2.3.', 'tick', 24), 'r.......r...r...'); s.sec(b, L2, arp(c2, '0-1-2-1-0-1-2-1-', 'tick', 24), 'r...h...r...h.r.'); s.sec(c, L3, echo(L3, 3), 'h.r.h.rrh.r.h.ro')
    S.append(s.play(0, 1, 2, 1, 3, 3, 2))
    # ---- 5 glasshouse: drums made of wood, E phrygian
    s = Song('glass', 29); ch = ['e3', 'f3:M', 'e3', 'd3']; c2 = ['a2', 'bb2:M', 'g2:d', 'b2:d']
    a = s.stem(4, ch, ['v..u..v...u.t...', '................', '............s...'], ('fm', 'r-..r.u-r-..o.u.'), None, ('choir', 'o'), mix=(1., .6, .5, .45))
    b = s.stem(4, ch, ['k..u..k.t.u.k.tt', '....s.......s...'], ('acid', 'r.rru.r.rr.ro.u.'), None, None)
    c = s.stem(4, c2, ['k.k.u.k.k.t.u.t.', '....c.......c...'], ('dirt', 'r-r.r-r.r-r.u-r.'), 'x-------x---x---', ('choir', 'a'), mix=(1., .55, .38, .35))
    L1 = '@siren e4/6 f4/2 e4/8 | ./4 a4/4 g4/4 f4/4 | e4/6 f4/2 e4/4 b4/4 | a4/8 f4/4 d4/4 |'; L2 = '@lead e5/2 f5/2 e5/2 b4/4 ./2 g4/2 b4/2 | e5/2 f5/6 c5/4 a4/4 | g4/2 bb4/2 e5/4 d5/2 c5/2 b4/4 | d5/4 a5/4 g5/2 f5/2 e5/2 d5/2 |'; L3 = '@hero c5/4 e5/4 a5/6 g5/2 | f5/8 d5/8 | bb4/4 c#5/4 e5/4 g5/4 | f5/4 d5/4 b4/8 |'
    s.sec(a, L1, arp(ch, '0..1..0..2..1...', 'tick', 24), 'r..r..r..r..r.r.'); s.sec(b, L2, echo(L2, 3), 'r.hrr.hrr.hrr.ho'); s.sec(c, L3, arp(c2, '0123012301230123', 'pluck', 24), 'h.r.h.r.h.r.h.r.'); s.sec(b, './16 | ./16 | ./16 | ./16 |', arp(ch, '01.0.21.013.0.12', 'pluck', 24), 'r.hrr.hrr.hrr.ho')
    S.append(s.play(0, 0, 1, 3, 1, 2, 2))
    # ---- 6 foundry: metal on metal, F# minor
    s = Song('foundry', 27); ch = ['f#2', 'f#2', 'd3:M', 'c#3:M']; c2 = ['b2', 'f#2', 'g2:M', 'c#3:M']
    a = s.stem(4, ch, ['k.k...k.k.k...k.', '....a.......a...', '....S.......S..S'], ('dirt', 'rr.rr.r.rr.rr.uf'), 'm.mm..x-m.mm..u-', None)
    b = s.stem(4, c2, ['k..k..k.k..k..k.', '....s..a....s.a.'], ('dirt', 'r-r.r-r.r-r.r-o.'), 'x-----x---------', None)
    c = s.stem(4, ch, ['k...a...k...a.a.', '................'], ('acid', 'r.r.r.r.r.r.r.uo'), None, ('drone', ''))
    L1 = '@bright f#4/2 f#4/2 a4/2 c#5/4 b4/2 a4/2 g#4/2 | f#4/4 ./2 f#4/2 e4/2 f#4/6 | d5/3 c#5/3 a4/4 f#4/2 a4/4 | g#4/4 f4/4 c#5/8 |'; L2 = '@hero d5/6 c#5/2 b4/4 f#5/4 | c#5/6 b4/2 a4/4 f#4/4 | b4/4 d5/4 g5/4 b5/4 | g#5/8 f5/4 c#5/4 |'
    H6 = 'h.hoh.hoh.hoh.ho'; s.sec(c, './16 | ./16 | ./16 | ./16 |', stabs(ch, 'x-....x-....x-x-'), 'h.h.h.h.h.h.h.h.'); s.sec(a, L1, stabs(ch, '..x-..x-..x-..x-'), H6); s.sec(b, L2, echo(L2, 3), H6); s.sec(b, L2, arp(c2, '0123012301230123', 'pluck', 24), H6); s.sec(a, './16 | ./16 | ./16 | ./16 |', stabs(ch, 'x-.x-.x-x-.x-.xx'), H6)
    S.append(s.play(0, 4, 1, 1, 2, 3, 4, 1, loop=1))
    # ---- 7 Halden tower: clean, rich, wrong. D minor
    s = Song('tower', 26); ch = ['d3', 'bb2:M', 'c3:M', 'a2']; c2 = ['g2', 'a2', 'bb2:M', 'a2:M']
    a = s.stem(4, ch, ['k...k...k...k...', '....c.......c...'], ('saw', '..r-..r-..r-..o-'), None, ('pad', ''), mix=(1., .6, .5, .45))
    b = s.stem(4, ch, ['k...k...k...k.k.', '....s.......s..S'], ('acid', 'r.rrr.rrr.rrr.of'), None, None)
    c = s.stem(4, c2, ['k...k...k...k...', '....s.......s.ss'], ('dirt', 'r.o.r.o.r.o.r.o.'), 'x---------------', None)
    L1 = '@bright d5/2 a4/2 f5/2 a4/2 e5/2 a4/2 d5/2 f5/2 | d5/2 bb4/2 f5/2 bb4/2 e5/2 d5/2 c5/2 bb4/2 | c5/2 g4/2 e5/2 g4/2 d5/2 g4/2 c5/2 e5/2 | a4/4 c5/4 e5/8 |'; L2 = '@hero a5/6 f5/2 d5/8 | bb5/6 a5/2 f5/8 | g5/6 e5/2 c5/4 g5/4 | a5/12 g5/2 f5/2 |'; L3 = '@siren g5/8 bb5/4 a5/4 | e5/8 c5/8 | f5/4 d5/4 bb4/4 d5/4 | c#5/4 e5/4 a5/8 |'
    H7 = '..h...h...h...hh'; s.sec(a, L1, None, H7); s.sec(a, './16 | ./16 | ./16 | ./16 |', arp(ch, '0214021402140214', 'pluck', 24), H7); s.sec(b, L2, L1.replace('@bright', '@tick'), 'h.o.h.o.h.o.h.oh'); s.sec(c, L3, arp(c2, '0123210301232103', 'pluck', 24), 'h.o.h.o.h.o.h.oh')
    S.append(s.play(1, 0, 2, 2, 3, 0, 2, 3, loop=1))
    # ---- 8 the cable: up and up, B minor
    s = Song('cable', 24); ch = ['b2', 'g2:M', 'd3:M', 'a2:M']; c2 = ['e3', 'g2:M', 'a2:M', 'f#2:M']
    a = s.stem(4, ch, ['k.....k...k.....', '....s.......s...'], ('saw', 'r.rrr.rrr.rrr.ro'), None, ('choir', 'a'), mix=(1., .55, .5, .38))
    b = s.stem(4, c2, ['x..k..k...k..k..', '....s.......s.s.'], ('dirt', 'r.rrr.rrr.rrr.ro'), 'x-------x---x---', None)
    c = s.stem(4, ch, ['k.......u.......', '................', 'k.......u.......', '........tttuuuvv'], ('sub', 'r---------------'), None, ('choir', 'a'), mix=(.8, .5, .5, .6))
    L1 = '@hero f#4/2 b4/2 c#5/2 d5/6 c#5/2 b4/2 | b4/8 g4/4 b4/4 | a4/2 d5/2 e5/2 f#5/6 e5/2 d5/2 | e5/10 c#5/2 a4/4 |'; L2 = '@hero g5/6 f#5/2 e5/4 b4/4 | d5/6 e5/2 g5/4 b5/4 | a5/6 g5/2 e5/4 c#5/4 | f#5/8 a#5/4 c#6/4 |'; L3 = '@soft f#5/12 d5/4 | g5/8 d5/8 | a5/12 f#5/4 | e5/8 c#5/8 |'
    H8b = 'h.hhh.hhh.hhh.ho'; s.sec(c, L3, arp(ch, '0-1-2-3-4-3-2-1-', 'bell', 24)); s.sec(a, L1, arp(ch, '0123012301230123', 'pluck', 24), H8b); s.sec(b, L2, echo(L2, 3), H8b); s.sec(b, L2, arp(c2, '0123432101234321', 'pluck', 24), H8b)
    S.append(s.play(0, 1, 1, 2, 3, 0, 1, 2, loop=1))
    # ---- 9 the Cradle: a cathedral that breathes, C phrygian
    s = Song('cradle', 28); ch = ['c3', 'db3:M', 'c3', 'bb2']; c2 = ['ab2:M', 'g2', 'f2', 'g2:M']
    a = s.stem(4, ch, ['b.......v.....v.', '................'], ('reese', 'r-------------u-'), None, ('choir', 'a'), mix=(.9, .5, .5, .7))
    b = s.stem(4, ch, ['k..k..k.v..k..k.', '....s.......s...'], ('reese', 'r--r--u-r--r--o-'), None, ('choir', 'o'), mix=(1., .55, .5, .4))
    c = s.stem(4, c2, ['x..k..k.k..k..kk', '....s.......s..s'], ('dirt', 'r.rrr.rrr.rrr.ro'), 'm.mmx---m.mmx---', None)
    L1 = '@siren c5/8 db5/4 c5/4 | f5/8 db5/8 | eb5/6 db5/2 c5/4 g4/4 | bb4/8 db5/8 |'; L2 = '@lead c5/2 g4/2 c5/2 db5/4 c5/2 eb5/4 | db5/4 ab4/4 f4/8 | c5/2 g4/2 c5/2 eb5/4 f5/2 g5/4 | f5/4 db5/4 bb4/8 |'; L3 = '@hero ab5/6 g5/2 eb5/4 c5/4 | d5/4 g5/4 bb5/8 | ab5/4 f5/4 c5/4 ab4/4 | b4/4 d5/4 g5/4 b5/4 |'
    s.sec(a, './16 | ./16 | ./16 | ./16 |', arp(ch, '0---1---2---1---', 'bell', 24)); s.sec(a, L1, arp(ch, '0.2.1.2.0.2.1.2.', 'tick', 24), 'n...............'); s.sec(b, L2, echo(L2, 3), 'r.h.r.h.r.h.r.ho'); s.sec(c, L3, arp(c2, '0123012301230123', 'pluck', 24), 'h.hoh.hoh.hoh.ho')
    S.append(s.play(0, 1, 2, 2, 3, 3, 1, 2, loop=1))
    # ---- bosses
    s = Song('boss1', 22); ch = ['b2', 'b2', 'c3:M', 'b2']; c2 = ['g2:M', 'a2:M', 'b2', 'f#2:M']
    a = s.stem(4, ch, ['k.k.k.k.k.k.kkkk', '....s.......s...'], ('dirt', 'rrorrrurrrorrdru'), 'mmmmx-mmmmu-x-mm', None); b = s.stem(4, c2, ['x.k...k.k.k...k.', '....s.......s.ss'], ('dirt', 'r.rrr.rrr.rrr.ro'), 'x-----------x---', ('choir', 'a'), mix=(1., .55, .42, .3)); c = s.stem(4, ch, ['k...s...k...s...', 'k...s...k...s.ss', 'k.s.k.s.k.s.k.s.', 'ssssttttuuuuvvvv'], ('acid', 'rrurrrurrrurrruo'), None, None)
    L1 = '@lead b4/2 d5/2 f#5/4 e5/2 d5/2 c#5/2 d5/2 | b4/4 f#4/4 b4/2 c#5/2 d5/2 e5/2 | g5/4 e5/4 c5/4 e5/4 | d5/2 c#5/2 b4/4 a#4/4 f#4/4 |'; L2 = '@hero b5/6 a5/2 g5/4 d5/4 | e5/6 f#5/2 a5/4 c#5/4 | d5/4 f#5/4 b5/6 a5/2 | a#5/4 f#5/4 c#5/4 e5/4 |'
    HB = 'hhohhhohhhohhhoh'; s.sec(a, './16 | ./16 | ./16 | ./16 |', stabs(ch, 'x-.x-.x-x-.x-.x-'), HB); s.sec(a, L1, stabs(ch, 'x-.x-.x-x-.x-.x-'), HB); s.sec(b, L2, arp(c2, '0123012301230123', 'pluck', 24), HB); s.sec(c, './16 | ./16 | ./16 | ./16 |', arp(ch, '0101020201010202', 'pluck', 24), 'h.h.h.h.h.h.h.h.'); s.sec(b, L2, echo(L2, 2), HB)
    S.append(s.play(0, 1, 1, 2, 4, 3, 1, 2, loop=1))
    s = Song('boss2', 23); ch = ['f2', 'f2', 'gb2:M', 'eb2']; c2 = ['db3:M', 'ab2:M', 'bb2', 'c3:M']
    a = s.stem(4, ch, ['k..k.k..k..k.k.k', '....s.......s..a'], ('acid', 'r.rur.rrr.rur.of'), 'm.mMm.x-m.mMm.x-', None); b = s.stem(4, c2, ['x..k..k.k..k..k.', '....s..s....s..s'], ('dirt', 'r.rrr.rrr.rrr.ro'), 'x-------x-------', None); c = s.stem(4, ch, ['b.......b.....b.', '....a.......a.a.'], ('reese', 'r---------------'), None, ('choir', 'a'), mix=(.9, .5, .5, .6))
    L1 = '@bright f4/2 ab4/2 c5/3 b4/3 c5/2 ab4/2 f4/2 | c5/2 ./2 c5/2 eb5/4 db5/2 c5/4 | bb4/3 db5/3 gb5/4 f5/2 eb5/2 db5/2 | eb5/4 bb4/4 gb4/8 |'; L2 = '@hero f5/6 ab5/2 db6/4 c6/4 | c6/6 bb5/2 ab5/4 eb5/4 | f5/4 db5/4 bb5/6 ab5/2 | g5/4 e5/4 c5/4 e5/4 |'; L3 = '@siren c5/16 | db5/8 c5/8 | gb5/16 | eb5/8 bb4/8 |'
    s.sec(a, L1, stabs(ch, 'x-.x-.x-x-.x-.x-'), HB); s.sec(b, L2, echo(L2, 2), HB); s.sec(b, L2, arp(c2, '0123012301230123', 'pluck', 24), HB); s.sec(c, L3, arp(ch, '0---1---0---2---', 'bell', 24), 'n...............'); s.sec(a, './16 | ./16 | ./16 | ./16 |', stabs(ch, 'x-.x-.x-x-.x-.xx'), HB)
    S.append(s.play(4, 0, 0, 1, 2, 3, 0, 1, loop=1))
    s = Song('final', 21); ch = ['c3', 'ab2:M', 'bb2:M', 'g2:M']; c2 = ['f2', 'c3', 'ab2:M', 'g2:M']; c3 = ['d3', 'bb2:M', 'g2', 'a2:M']
    a = s.stem(4, ch, ['k.k.k.kkk.k.k.kk', '....s.......s...'], ('dirt', 'rrorrrorrrorrrof'), 'mmmmmmx-mmmmx-x-', None); b = s.stem(4, c2, ['x.k.k.k.k.k.k.k.', '....s.......s.ss'], ('dirt', 'r.rrr.rrr.rrr.ro'), 'x---------------', ('choir', 'a'), mix=(1., .5, .4, .42)); c = s.stem(4, c3, ['x..k..k.k..k..k.', '....s..s....s.ss'], ('dirt', 'r.rrr.rrr.rrr.ro'), 'x-----x-x-----x-', ('choir', 'a'), mix=(1., .5, .42, .3))
    L1 = '@bright c5/2 g4/2 c5/2 eb5/4 d5/2 c5/4 | eb5/4 c5/4 ab4/4 c5/4 | d5/2 bb4/2 d5/2 f5/4 eb5/2 d5/4 | d5/4 b4/4 g4/4 b4/4 |'; L2 = '@hero ab5/6 g5/2 f5/4 c5/4 | g5/6 eb5/2 c5/8 | c5/4 eb5/4 ab5/4 c6/4 | b5/8 g5/4 d5/4 |'; L3 = T1.replace('@hero', '@hero'); L4 = T4.replace('c6/6 a5/2 f5/4 c5/4', 'd6/6 bb5/2 f5/4 d5/4').replace('d5/4 f5/4 bb5/4 d6/4', 'g5/4 bb5/4 d6/4 g5/4')
    s.sec(a, './16 | ./16 | ./16 | ./16 |', arp(ch, '0123123023013012', 'pluck', 24), HB); s.sec(a, L1, stabs(ch, 'x-.x-.x-x-.x-.x-'), HB); s.sec(b, L2, arp(c2, '0123012301230123', 'pluck', 24), HB); s.sec(c, L3, echo(L3, 3), HB); s.sec(c, L4, arp(c3, '0123012301230123', 'pluck', 24), HB)
    S.append(s.play(0, 1, 1, 2, 2, 3, 4, 1, 2, loop=1))
    # ---- between fights
    s = Song('rest', 32); ch = ['a2:7', 'f2:M7', 'c3:M7', 'g2:M']
    a = s.stem(4, ch, ['k.....k.........', '....C.......C...'], ('sub', 'r--.r-..r-.of-..'), None, ('pad', ''), mix=(.8, .6, .5, .5)); s.sec(a, '@soft e5/6 d5/2 c5/4 a4/4 | ./2 a4/2 c5/4 f5/4 e5/4 | e5/6 d5/2 e5/4 g5/4 | d5/8 b4/4 ./4 |', arp(ch, '0-2-1-3-2-1-0-1-', 'tick', 24), 'r...r.r.r...r.r.'); s.sec(a, '@soft c5/3 b4/3 a4/4 e4/2 a4/2 c5/2 | a4/4 f4/4 c5/4 a4/4 | g4/3 c5/3 e5/4 d5/2 c5/2 g4/2 | b4/4 d5/4 g4/8 |', arp(ch, '0-1-2-3-4-3-2-1-', 'bell', 24), 'r...r.r.r...r.r.')
    S.append(s.play(0, 1))
    # ---- short ones
    s = Song('over', 34); a = s.stem(3, ['d3', 'bb2:M', 'd3'], ['b.......v.......', 'b.......v.......', 'b...............'], ('sub', 'r---------------'), None, ('choir', 'o'), mix=(.8, .5, .5, .7)); s.sec(a, '@siren a4/6 f4/2 d4/8 | f4/4 e4/4 d4/4 c#4/4 | d4/16 |', '@bell d5/8 a4/8 | bb4/8 g4/8 | d4/16 |'); S.append(s.play(0, loop=255))
    s = Song('clear', 24); a = s.stem(2, ['g2:M', 'b2:M'], ['x.k.k.k.s.s.k.k.', 'x...............'], ('dirt', ['r.r.r.r.T.T.r.r.', 'r---------------']), ['x-x-x-x-x-x-x-x-', 'x---------------'], None); s.sec(a, '@hero d5/2 b4/2 d5/2 e5/2 c#5/2 e5/2 f#5/4 | b5/16 |', '@bright b4/2 g4/2 b4/2 c#5/2 a4/2 c#5/2 d#5/4 | f#5/16 |', 'h.h.h.h.h.h.h.h.'); S.append(s.play(0, loop=255))
    # ---- endings
    s = Song('rain', 32); ch = ['g2:M', 'd3:M', 'e3', 'c3:M']; c2 = ['c3:M', 'd3:M', 'e3', 'd3:M']
    a = s.stem(4, ch, ['k.......s.......', 'k.....k.s.......'], ('sub', 'r-----r-f-------'), None, ('choir', 'a'), mix=(.8, .55, .5, .55)); b = s.stem(4, c2, ['k..k..k.s..k....', 'k..k..k.s..k.ss.'], ('saw', 'r.r.r.r.r.r.r.o.'), None, ('choir', 'a'), mix=(1., .55, .5, .45))
    L1 = '@hero g4/4 b4/4 d5/6 b4/2 | a4/4 f#4/4 d4/8 | g4/4 b4/4 e5/6 d5/2 | c5/4 e5/4 g5/4 f#5/4 |'; L2 = '@hero g5/6 f#5/2 e5/4 g5/4 | a5/6 g5/2 f#5/4 d5/4 | b5/6 a5/2 g5/4 e5/4 | f#5/12 d5/4 |'
    s.sec(a, L1, arp(ch, '0-1-2-3-2-1-2-3-', 'bell', 24), 'r...r...r...r...'); s.sec(b, L2, arp(c2, '0123210301232103', 'pluck', 24), H8); S.append(s.play(0, 0, 1, 1))
    s = Song('signal', 30); ch = ['d3:M', 'bb2:M', 'g2:M', 'a2:M']
    a = s.stem(4, ch, ['x..k..k.s..k....', 'k..k..k.s..k..k.'], ('dirt', 'r.rrr.r.r.rrr.of'), 'x-------x-----x-', ('choir', 'a'), mix=(1., .5, .35, .42)); s.sec(a, '@hero d5/6 a4/2 f#4/4 d5/4 | f5/2 g5/10 d5/4 | g5/6 b5/2 a5/4 g5/4 | e5/8 c#5/4 a5/4 |', arp(ch, '0123210301232103', 'pluck', 24), H8); s.sec(a, '@hero a5/6 f#5/2 d5/4 a5/4 | bb5/6 a5/2 g5/4 f5/4 | d6/6 b5/2 g5/4 b5/4 | c#6/8 a5/4 e5/4 |', arp(ch, '0213021302130213', 'pluck', 24), H8); S.append(s.play(0, 1))
    return S
def render(R, bars, a, k): return stem(R, bars, *a, **k)
if __name__ == '__main__':
    t = 0
    for s in make(): n = sum(b*16*s.R*16 for b, _, _ in s.stems); t += n; print(s.name, len(s.stems), 'stems', n//1024, 'KB', len(s.secs), 'parts', round(sum(s.stems[s.secs[i][0]][0]*16*s.R/256 for i in s.order)), 's')
    print(t//1024, 'KB')
