"""A small synthesiser: drums, basses, guitars, choirs, roars and a speaking suit, all worked out here, nothing recorded.
The console plays the result through its wave channel: 8192 samples a second, 16 loudness steps."""
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly
SR = 32768; OUT = 8192
RNG = np.random.default_rng(7)
def T(sec): return np.arange(int(sec*SR))/SR
def hz(m): return 440*2**((m-69)/12)
def _sos(kind, f, order=2): return butter(order, np.clip(np.asarray(f, float)/(SR/2), 1e-4, .999), kind, output='sos')
def lp(x, f, o=2): return sosfilt(_sos('low', f, o), x)
def hp(x, f, o=2): return sosfilt(_sos('high', f, o), x)
def bp(x, a, b, o=2): return sosfilt(_sos('band', (a, b), o), x)
def decay(t, k): return np.exp(-t*k)
def sweep(x, f0, f1, k, parts=24):
    """a low-pass whose edge falls from f0 to f1"""
    n = len(x); o = np.zeros(n); w = n//parts+1; h = w//2 or 1; z = None
    for i in range(0, n, w):
        f = f1+(f0-f1)*np.exp(-k*i/SR); s = _sos('low', max(60, min(f, SR*.45)))
        if z is None: z = np.zeros((len(s), 2))
        o[i:i+w], z = sosfilt(s, x[i:i+w], zi=z)
    return o
def ph(f, n): return np.cumsum(np.broadcast_to(f, (n,)))/SR
def saw(f, n, p=0.): q = (ph(f, n)+p) % 1; return 2*q-1
def sq(f, n, w=.5, p=0.): return np.where((ph(f, n)+p) % 1 < w, 1., -1.)
def sin(f, n, p=0.): return np.sin(2*np.pi*(ph(f, n)+p))
def noise(n): return RNG.uniform(-1, 1, n)
def fade(x, a=.002, r=.006):
    x = x.copy(); a = max(1, int(a*SR)); r = max(1, int(r*SR)); x[:a] *= np.linspace(0, 1, len(x[:a])); x[-r:] *= np.linspace(1, 0, len(x[-r:])); return x

# ------------------------------------------------------------ drums
def kick(k=1.): t = T(.17); f = 46+150*decay(t, 38)+300*decay(t, 210); return fade(np.tanh(2.6*sin(f, len(t))*decay(t, 13*k))+.35*hp(noise(len(t)), 1500)*decay(t, 260), .0005)
def snare(): t = T(.2); return fade(.75*sin(176+90*decay(t, 60), len(t))*decay(t, 24)+.95*bp(noise(len(t)), 900, 3900)*decay(t, 19), .0005)
def clap(): t = T(.2); e = sum(np.where(t > d, decay(t-d, 120 if d < .03 else 22), 0) for d in (0, .011, .022, .033)); return fade(1.1*bp(noise(len(t)), 700, 2600)*e, .0005)
def tom(f): t = T(.24); return fade(np.tanh(2*sin(f*(1+.9*decay(t, 26)), len(t))*decay(t, 13))+.2*noise(len(t))*decay(t, 90), .0005)
def hat(): t = T(.05); return fade(.4*hp(noise(len(t)), 2600)*decay(t, 80), .0005)
def crash(): t = T(1.1); n = noise(len(t)); m = sum(sq(f, len(t)) for f in (317, 463, 811, 1277, 1931))/5; return fade((.8*hp(n, 1500)+.4*hp(m, 1200))*decay(t, 4.2), .0005, .2)
def anvil(): t = T(.3); return fade(sum(a*sin(f, len(t))*decay(t, k) for f, a, k in ((431, .5, 12), (1123, .6, 16), (1789, .4, 22), (2741, .3, 30)))+.4*noise(len(t))*decay(t, 200), .0005)
def boomer(): t = T(.7); f = 34+90*decay(t, 9); return fade(np.tanh(3*sin(f, len(t))*decay(t, 4.5))+.3*lp(noise(len(t)), 700)*decay(t, 8), .0005, .1)
DRUM = {'k': (kick, 1.), 's': (snare, .95), 'c': (clap, .8), 't': (lambda: tom(150), .9), 'u': (lambda: tom(108), .95), 'v': (lambda: tom(76), 1.), 'h': (hat, .6), 'x': (crash, .55), 'a': (anvil, .7), 'b': (boomer, 1.)}
_d = {}
def drum(c):
    if c not in _d: f, v = DRUM[c]; _d[c] = f()*v
    return _d[c]

# ------------------------------------------------------------ things with a pitch: (midi note, seconds) -> samples
def b_saw(m, s): n = int(s*SR); f = hz(m); x = saw(f, n)*.5+saw(f*1.006, n, .3)*.4+sin(f/1, n)*.7; return fade(np.tanh(1.7*sweep(x, 2600, 420, 9)), .002, .012)
def b_dirt(m, s): n = int(s*SR); f = hz(m); x = saw(f, n)+.8*sq(f*.5, n, .5); return fade(np.tanh(3.4*sweep(x, 3300, 700, 7))*.92, .001, .01)
def b_sub(m, s): n = int(s*SR); f = hz(m); return fade(np.tanh(1.5*sin(f, n)+.45*sin(2*f, n)+.15*sin(3*f, n)), .004, .02)
def b_reese(m, s): n = int(s*SR); f = hz(m); x = saw(f*.992, n)+saw(f*1.008, n, .4)+saw(f*.5, n, .7); return fade(np.tanh(1.2*lp(x, 900)), .004, .02)
def b_fm(m, s): n = int(s*SR); t = np.arange(n)/SR; f = hz(m); return fade(np.tanh(1.5*np.sin(2*np.pi*f*t+(1.2+4.5*decay(t, 11))*np.sin(2*np.pi*2*f*t))), .001, .01)
def b_acid(m, s): n = int(s*SR); f = hz(m); x = saw(f, n); y = sweep(x, 3000, 350, 13); return fade(np.tanh(2.2*(y+.8*(y-sweep(x, 1900, 240, 13)))), .001, .008)
def gtr(m, s, mute=False):
    """two strings a fifth apart through an overdriven amplifier"""
    n = int(s*SR); t = np.arange(n)/SR; x = 0
    for k, a in ((0, 1.), (7, .9), (12, .55)):
        f = hz(m+k); x = x+a*(saw(f*1.003, n, .2*k)+saw(f*.997, n, .37))*.5
    if mute: x = lp(x, 1100)*decay(t, 15)*1.6
    y = np.tanh(6*hp(x, 90)); y = lp(hp(y, 110), 3000, 3); return fade(y*.8, .001, .012)
def pad(ms, s, a=.25):
    n = int(s*SR); x = sum(saw(hz(m)*d, n, RNG.random()) for m in ms for d in (.995, 1.004))/(2*len(ms)); e = np.minimum(1, np.arange(n)/(a*SR)); return fade(lp(x, 1500)*e, .01, .06)
FORM = {'a': ((730, 90, 1.), (1090, 110, .6), (2440, 170, .3)), 'o': ((500, 80, 1.), (840, 90, .5), (2400, 170, .15)), 'u': ((320, 70, 1.), (800, 90, .3), (2240, 170, .1))}
def res(x, f, bw):
    r = np.exp(-np.pi*bw/SR); c = 2*r*np.cos(2*np.pi*f/SR); from scipy.signal import lfilter
    return lfilter([1-c+r*r], [1, -c, r*r], x)
def choir(ms, s, v='a', a=.18):
    n = int(s*SR); t = np.arange(n)/SR; x = 0
    for m in ms:
        for d in (.994, 1., 1.007): f = hz(m)*d*(1+.006*np.sin(2*np.pi*(4.7+d)*t+m)); x = x+saw(f, n, RNG.random())
    y = sum(g*res(x, f, b) for f, b, g in FORM[v]); y /= np.abs(y).max()+1e-9; return fade(y*np.minimum(1, t/a), .01, .07)
def bell(m, s): n = int(s*SR); t = np.arange(n)/SR; f = hz(m); return fade(np.sin(2*np.pi*f*t+2.6*decay(t, 6)*np.sin(2*np.pi*3.5*f*t))*decay(t, 4.5), .001, .02)
def drone(m, s): n = int(s*SR); t = np.arange(n)/SR; x = saw(hz(m), n)+saw(hz(m)*1.004, n, .5)+saw(hz(m+7)*.998, n, .2); w = .5+.5*np.sin(2*np.pi*t/s); return lp(x, 260)*.7+lp(x, 1300)*.35*w
def riser(s): n = int(s*SR); t = np.arange(n)/SR; k = t/s; return fade(np.tanh(1.5*(bp(noise(n), 500, 3500)*k**2+.4*saw(80*2**(3*k), n)*k**2)), .01, .01)

# ------------------------------------------------------------ to 16 steps
def squeeze(x, loud=1.):
    """brings a mix close to full scale; peaks are bent, not cut"""
    x = x-x.mean(); k = np.sqrt(np.mean(x**2))+1e-9; y = np.tanh(x/k*.64*loud); return y/np.abs(y).max()
def down(x): return resample_poly(x, OUT, SR, window=('kaiser', 6.))
GAP = .39          # the channel is silent for this part of a sample while its 32 samples are changed
def slots(x):
    """what each of the 32 places has to hold so that the ear gets x in spite of the gap. The first sample of a load is never
    heard; the last one is held twice as long, with the gap in the middle, so it is made that much louder"""
    n = len(x)//32; q = x.reshape(n, 32).copy(); nx = np.append(q[1:, 0], q[0, 0]); q[:, 31] = np.clip((q[:, 31]+nx)/(2-GAP), -1, 1); q[:, 0] = q[:, 31]; return q.ravel()
def four(x, shape=.55):
    """to 0-15, the rounding error pushed up to where it hisses least; -> packed bytes, two samples each"""
    x = np.asarray(x, float); n = -(-len(x)//32)*32; x = slots(np.concatenate([x, np.zeros(n-len(x))])*.93); o = np.empty(n, np.uint8); e = 0.
    for i in range(n):
        if i & 31 == 0: o[i] = min(15, max(0, int(x[i]*7.5+8))); continue
        v = x[i]*7.5+7.5-e*shape; q = min(15, max(0, int(v+.5))); e = (q-v) if abs(q-v) < 1 else 0.; o[i] = q
    return bytes((o[0::2] << 4) | o[1::2])
def back(b): a = np.frombuffer(b, np.uint8); o = np.empty(len(a)*2); o[0::2] = a >> 4; o[1::2] = a & 15; return (o-7.5)/7.5
def ready(x, loud=1.): return four(np.clip(down(squeeze(x, loud)), -1, 1))
