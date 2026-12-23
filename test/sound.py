"""Measures the sound: every song (loudness, clipping, tuning), every sound effect (loudness, length), and a fight with everything at once.
Songs are put in the title song's place in a copy of the ROM. usage: sound.py"""
import glob, re, sys, time
from multiprocessing import Pool
from snd import *
from bot import Bot
S = [x.strip()[2:] for x in re.search(r'enum \{(.*?)\}', open(os.path.join(ROOT, 'src/snd.h')).read(), re.S).group(1).split(',') if x.strip() and 'N_SFX' not in x]
H = open(os.path.join(ROOT, 'build/gen/assets.h')).read(); SONGS = sorted((int(v), n) for n, v in re.findall(r'#define M_(\w+) (\d+)', H))
db = lambda v: 20*np.log10(v+1e-9)
def tune(x):
    """how far the strongest partials are from the notes of the scale, in hundredths of a half tone"""
    m = x.mean(1); n = 16384; dev = []; wt = []
    for i in range(0, len(m)-n, n//2):
        F = np.abs(np.fft.rfft(m[i:i+n]*np.hanning(n))); k = np.arange(int(100*n/RATE), int(1400*n/RATE)); pk = k[(F[k] > F[k-1]) & (F[k] > F[k+1]) & (F[k] > F.max()*.12)]
        for j in pk: a, b, c = np.log(F[j-1:j+2]+1e-9); q = j+.5*(a-c)/(a-2*b+c); s = 69+12*np.log2(q*RATE/n/440); dev.append((s-round(s))*100); wt.append(F[j])
    dev, wt = np.array(dev), np.array(wt); o = np.argsort(np.abs(dev)); c = np.cumsum(wt[o]); return np.average(dev, weights=wt), np.abs(dev)[o][np.searchsorted(c, c[-1]/2)]
def one(job):
    n, name = job; r = bytearray(open(ROM, 'rb').read()); a = GB(ROM).sym['_song_t'] & 0xFFFF; assert a < 0x4000; r[a:a+3] = r[a+3*(n-1):a+3*n]; f = os.path.join(ROOT, f'build/song{n}.gbc'); open(f, 'wb').write(r)
    g = GB(f, rate=RATE); g.run(130); x = record(g, 1300); os.remove(f); d, w = tune(x[RATE:]); k = RATE//5; q = (x[:len(x)//k*k]**2).mean(1).reshape(-1, k).mean(1); return name, np.abs(x).max(), np.sqrt(q.max()), d, w
def effect(n):
    g = GB(rate=RATE); g.run(5); g.set('mus_on', 0)
    for _ in range(150): g.set('mus_on', 0); g.run(1)
    q = g.get('sq_w'); g.run(1); g.set('sq_', n, q); g.set('sq_w', (q+1) % 6); x = record(g, 130); m = np.abs(x).max(1); on = np.where(m > .02)[0]; return S[n], np.abs(x).max(), (on[-1]-on[0])/RATE if len(on) else 0
def fight(seed):
    g = GB(rate=RATE); a = g.sym['_dbg_area'] & 0xFFFF
    for _ in range(40): g.ram[a-0xC000] = seed; g.run(1)
    b = Bot(g, seed); b.play(200); x = record(g, 900, lambda i: (g.set('pl', 5, g.get('cur'), 'hp'), b.think())[1]); return seed, np.abs(x).max(), np.sqrt((x**2).mean()), np.mean(np.abs(x) > .98)
if __name__ == '__main__':
    t0 = time.time(); bad = []
    with Pool(6) as p:
        out = p.map(one, SONGS, 1); R = [o[2] for o in out]; mid = np.median(R)
        for name, pk, rms, d, w in out:
            print(f'{name:9s} peak {pk:.2f} loudness {db(rms):6.1f} dB  off the scale: half of the sound within {w:.0f} cents, leaning {d:+.0f}')
            if pk > .98: bad.append(name+' clips')
            if abs(db(rms/mid)) > 6: bad.append(name+f' {db(rms/mid):+.0f} dB from the others')
            if abs(d) > 8: bad.append(name+' out of tune')
        F = [int(v) for v in re.search(r'note_f\[84\] = \{(.*?)\}', ''.join(open(q).read() for q in glob.glob(os.path.join(ROOT, 'build/gen/*.c')))).group(1).split(',')]; e = [abs(1200*np.log2(131072/(2048-F[n-1])/(440*2**((n+23-69)/12)))) for n in range(13, 73)]; print(f'notes of the tone channels, c2 to b6: at most {max(e):.0f} cents off, {np.mean(e):.1f} on average')
        fx = p.map(effect, range(1, len(S)), 4); print('effects:', ', '.join(f'{n} {pk:.2f}/{t:.1f}s' for n, pk, t in fx)); bad += [n+' silent' for n, pk, t in fx if pk < .03]; bad += [n+' clips' for n, pk, t in fx if pk > .98]
        for s, pk, rms, c in p.map(fight, range(1, 7), 1): print(f'fight in area {s}: peak {pk:.2f} loudness {db(rms):.1f} dB, at the limit {c*100:.2f}% of the time'); bad += [f'fight {s} clips'] if pk > .98 else []
    print('BAD: '+', '.join(bad) if bad else 'all good', round(time.time()-t0, 1), 's')
