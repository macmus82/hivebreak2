"""The suit's voice, and everything that roars: formant synthesis, no recordings.
A phrase is a string of sounds (ARPABET); 1 after a vowel stresses it."""
import numpy as np
from scipy.signal import lfilter
from synth import SR, bp, hp, lp, fade, noise, sin, saw, T, decay, sweep
V = {'IY': (270, 2290, 3010), 'IH': (390, 1990, 2550), 'EH': (530, 1840, 2480), 'AE': (660, 1720, 2410), 'AA': (730, 1090, 2440), 'AO': (570, 840, 2410), 'UH': (440, 1020, 2240), 'UW': (300, 870, 2240), 'AH': (620, 1190, 2390), 'ER': (470, 1350, 1690)}
D = {'EY': ((490, 1950, 2500), (330, 2250, 2900)), 'AY': ((730, 1120, 2440), (380, 1950, 2600)), 'OW': ((540, 930, 2400), (380, 800, 2250)), 'AW': ((730, 1250, 2400), (430, 880, 2250)), 'OY': ((550, 850, 2400), (380, 1950, 2600))}
G = {'W': (290, 640, 2150), 'Y': (260, 2070, 3020), 'R': (320, 1080, 1420), 'L': (330, 1080, 2800)}; NAS = {'M': (260, 1050, 2200), 'N': (260, 1500, 2500), 'NG': (260, 2000, 2550)}
FR = {'S': (2700, 4050, .55), 'SH': (1700, 3300, .6), 'F': (900, 3900, .16), 'TH': (1300, 3900, .14), 'HH': (400, 2600, .22)}; VFR = {'Z': (2700, 4050, .32), 'V': (900, 3600, .1), 'DH': (1200, 3600, .1), 'ZH': (1700, 3300, .35)}
ST = {'P': (500, 1600), 'T': (2300, 4000), 'K': (1300, 2600)}; VST = {'B': (400, 1300), 'D': (2000, 3600), 'G': (1100, 2300)}
LOC = {'B': (250, 850, 2200), 'P': (250, 850, 2200), 'D': (250, 1700, 2600), 'T': (250, 1700, 2600), 'K': (250, 1900, 2300), 'G': (250, 1900, 2300)}
def plan(txt, speed):
    """-> list of (seconds, formants at the start, at the end, voice, breath, noise band, noise loudness)"""
    o = []
    for p in txt.split():
        st = p[-1] == '1'; p = p.rstrip('1'); k = 1.25 if st else .85
        if p in V: o.append([.115*k, V[p], V[p], 1., .03, None, 0])
        elif p in D: o.append([.19*k, *D[p], 1., .03, None, 0])
        elif p in G: o.append([.065, G[p], G[p], .75, .02, None, 0])
        elif p in NAS: o.append([.075, NAS[p], NAS[p], .5, .0, None, 0])
        elif p in FR: o.append([.1 if p != 'HH' else .06, None, None, 0., 0., FR[p][:2], FR[p][2]])
        elif p in VFR: o.append([.075, (280, 1500, 2500), (280, 1500, 2500), .45, 0., VFR[p][:2], VFR[p][2]])
        elif p in ST: o += [[.055, LOC[p], LOC[p], 0., 0., None, 0], [.022, LOC[p], LOC[p], 0., 0., ST[p], .8], [.02, LOC[p], LOC[p], 0., .25, None, 0]]
        elif p in VST: o += [[.045, LOC[p], LOC[p], .22, 0., None, 0], [.012, LOC[p], LOC[p], .5, 0., VST[p], .45]]
        elif p == 'CH': o += [[.05, None, None, 0., 0., None, 0], [.085, None, None, 0., 0., FR['SH'][:2], .6]]
        elif p == 'JH': o += [[.04, LOC['D'], LOC['D'], .2, 0., None, 0], [.06, LOC['D'], LOC['D'], .4, 0., FR['SH'][:2], .4]]
        elif p == '_': o.append([.07, None, None, 0., 0., None, 0])
        else: raise KeyError(p)
    for x in o: x[0] /= speed
    for i, x in enumerate(o):                                    # sounds without a mouth shape borrow the next one's
        if x[1] is None: j = next((y for y in o[i:]+o[i::-1] if y[1] is not None)); x[1] = x[2] = j[1]
    return o
def say(txt, f0=118, speed=1., robot=.35):
    P = plan(txt, speed); fr = int(.004*SR); F = []; vo = []; br = []; nz = []
    for d, a, b, v, h, band, nl in P:
        n = max(1, round(d*SR/fr))
        for i in range(n): k = i/max(1, n-1); F.append([a[j]+(b[j]-a[j])*k for j in range(3)]); vo.append(v); br.append(h); nz.append((band, nl))
    F = np.array(F); vo = np.array(vo); br = np.array(br); w = np.hanning(13); w /= w.sum()
    for j in range(3): F[:, j] = np.convolve(np.pad(F[:, j], 6, 'edge'), w, 'valid')
    w = np.hanning(7); w /= w.sum(); vo = np.convolve(np.pad(vo, 3), w, 'valid'); m = len(F); n = m*fr; t = np.arange(n)/SR
    f = f0*(1.08-.16*np.arange(n)/n)*(1+.012*np.sin(2*np.pi*5*t)); p = np.cumsum(f)/SR % 1
    g = np.where(p < .6, np.sin(np.pi*p/.6)**2, 0.); g = np.diff(g, prepend=0)*SR/900; x = g*np.repeat(vo, fr)+noise(n)*np.repeat(br, fr)*.8
    y = x
    for j, bw in ((0, 70), (1, 95), (2, 150)):
        o = np.empty(n); z = np.zeros(2)
        for i in range(m): r = np.exp(-np.pi*bw/SR); c = 2*r*np.cos(2*np.pi*F[i, j]/SR); o[i*fr:(i+1)*fr], z = lfilter([1-c+r*r], [1, -c, r*r], y[i*fr:(i+1)*fr], zi=z)
        y = o
    y = y+.35*hp(y, 1400); y /= np.abs(y).max()+1e-9; q = np.zeros(n); wn = noise(n)
    for band in {b for b, l in nz if b}: e = np.convolve(np.array([l if b == band else 0. for b, l in nz]), np.ones(3)/3, 'same'); q += bp(wn, *band)*np.repeat(e, fr)*1.6
    y = y+q; y = y*(1-robot)+robot*y*np.sign(np.sin(2*np.pi*f0/2*t))*1.1; e = np.concatenate([np.zeros(int(.0*SR)), y]); d = int(.011*SR); e[d:] += .35*e[:-d]; return fade(np.tanh(1.8*e/np.abs(e).max()), .004, .03)
SAY = {'V_TITLE': ('HH AY1 V B R EY1 K', 96, .82), 'V_CONTACT': ('L AA1 R JH _ K AA1 N T AE K T', 112, 1.05), 'V_CLEAR': ('S EH1 K T ER _ K L IH1 R', 118, 1.05), 'V_WEAPON': ('N UW1 _ W EH1 P AH N', 118, 1.), 'V_VITALS': ('V AY1 T AH L Z _ L OW1', 118, 1.),
       'V_DOWN': ('M ER IY1 N _ D AW1 N', 112, 1.), 'V_EVID': ('EH1 V IH D EH N S _ S EH K Y UH1 R D', 118, 1.15), 'V_HEAT': ('OW1 V ER HH IY1 T', 124, 1.15), 'V_CORE': ('K AO1 R _ AE K T IH V', 118, 1.1), 'V_WARN': ('W AO1 R N IH NG', 112, 1.), 'V_GO': ('G OW1 _ G OW1', 124, 1.1), 'V_WIN': ('T AA1 R G EH T _ D EH1 D', 108, 1.)}

# ------------------------------------------------------------ beasts and blasts
def roar(s, f0, f1, rough=30, form=(430, 900, 1900), k=2.2):
    t = T(s); n = len(t); u = t/s; f = f0+(f1-f0)*u+18*np.sin(2*np.pi*rough*t)*(1-u*.5)+6*np.sin(2*np.pi*rough*1.7*t); x = saw(f, n)*.7+.6*saw(f*.503, n)+noise(n)*.5; x *= 1+.7*np.sin(2*np.pi*rough*t+2*np.sin(2*np.pi*7*t)); y = 0
    for j, F in enumerate(form): r = np.exp(-np.pi*(110+60*j)/SR); c = 2*r*np.cos(2*np.pi*F/SR); y = y+lfilter([1-c+r*r], [1, -c, r*r], x)/(1+.5*j)
    y /= np.abs(y).max(); e = np.minimum(1, t/.04)*np.minimum(1, (s-t)/(s*.45)); return fade(np.tanh(k*y)*e)
def screech(s, f0, f1): t = T(s); n = len(t); u = t/s; f = f0+(f1-f0)*u+60*np.sin(2*np.pi*41*t); x = .6*np.sign(sin(f, n))+.5*sin(f*1.51, n)+.5*noise(n)*decay(t, 3); return fade(np.tanh(1.7*bp(x, 500, 3700))*np.minimum(1, (s-t)/(s*.6)))
def blast(s, deep, bright, k=5.): t = T(s); n = len(t); x = sweep(noise(n), bright, 160, 5/s*1.1); return fade(np.tanh(2.8*(x*1.5*decay(t, k/s*.55)+.9*sin(deep*(.5+1.4*decay(t, 9/s)), n)*decay(t, k/s*.7))), .0005, s*.3)
def crackle(s): t = T(s); n = len(t); g = (np.random.default_rng(3).random(n) < .004*decay(t, 3/s)).astype(float)*np.random.default_rng(4).uniform(-1, 1, n); return lfilter([1], [1, -.93], g)*1.6
def thunder(): t = T(1.5); n = len(t); return fade(np.tanh(3*(sweep(noise(n), 3500, 120, 3)*decay(t, 1.7)*(1+.6*np.sin(2*np.pi*3.1*t+1))+crackle(1.5)*.6)), .001, .5)
def shatter(): t = T(.5); n = len(t); return fade(sum(np.where(t > d, np.sin(2*np.pi*f*(t-d))*decay(np.maximum(0, t-d), 17), 0)*a for f, d, a in ((2100, 0, .5), (2830, .01, .5), (3470, .03, .45), (1760, .06, .4), (3130, .09, .35), (2450, .13, .3), (3700, .17, .25)))+hp(noise(n), 2200)*decay(t, 22)*.9)
def squelch(s=.34): t = T(s); n = len(t); return fade(np.tanh(2.4*(bp(noise(n), 300, 1500)*decay(t, 9)*(1+np.sin(2*np.pi*37*t))+.6*sin(190*decay(t, 5)+60, n)*decay(t, 9))))
def zap(s=.32): t = T(s); n = len(t); return fade(np.tanh(2.2*(np.sign(sin(90+40*np.sign(sin(47, n)), n))*.5*noise(n)+.7*hp(noise(n), 1800)*(np.random.default_rng(5).random(n//256+1) < .55).repeat(256)[:n]))*decay(t, 4))
def slam(): t = T(.4); n = len(t); return fade(np.tanh(3*sin(52+70*decay(t, 20), n)*decay(t, 8))+.5*bp(noise(n), 200, 1400)*decay(t, 16)+.35*sin(311, n)*decay(t, 14), .0005)
def rail(): t = T(.55); n = len(t); return fade(np.tanh(2.6*(hp(noise(n), 900)*decay(t, 16)+saw(1500*decay(t, 9)+70, n)*decay(t, 6)*.8)), .0005, .1)
def ice(): t = T(.42); n = len(t); return fade(sum(np.sin(2*np.pi*f*t*(1+.25*t))*decay(t, k) for f, k in ((1320, 7), (1980, 9), (2640, 11)))*.4+hp(noise(n), 2500)*decay(t, 14)*.4)
FX = {'X_BLAST': lambda: blast(.55, 62, 2600), 'X_BIG': lambda: blast(.98, 44, 2300, 4.), 'X_GUN': lambda: blast(.24, 95, 3600, 4.2), 'X_ROAR': lambda: roar(.85, 88, 52), 'X_GROWL': lambda: roar(.4, 150, 95, 38, (600, 1250, 2300)), 'X_SHRIEK': lambda: screech(.5, 1500, 520),
      'X_HUGE': lambda: roar(1.5, 60, 34, 21, (330, 720, 1500), 3.), 'X_THUNDER': thunder, 'X_SHATTER': shatter, 'X_SQUELCH': squelch, 'X_ZAP': zap, 'X_SLAM': slam, 'X_RAIL': rail, 'X_ICE': ice, 'X_HURT': lambda: roar(.22, 210, 120, 24, (700, 1150, 2500), 1.6)}
