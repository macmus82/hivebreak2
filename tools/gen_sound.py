"""Songs, sound effects, voices -> banks. The driver is src/sound.c."""
import os, re
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from pack import cached, ROOT
import songs, voice
from synth import ready, four, down, squeeze
def reg(f): return max(0, min(2047, round(2048-131072/f)))
FREQ = [reg(440*2**((n+23-69)/12)) for n in range(1, 85)]          # note 1 = c1
def tone(fs, vs, duty=2):
    """a picture-by-picture sound for the second tone channel: pitches (Hz), loudness 0-15"""
    o = bytearray(); last = None; n = max(len(fs), len(vs)); D = duty if isinstance(duty, (list, tuple)) else [duty]
    for i in range(n):
        f = reg(fs[min(i, len(fs)-1)]); v = vs[min(i, len(vs)-1)]; d = D[min(i, len(D)-1)]; new = v != last; last = v; o += bytes((1, d << 6, v << 4 | (0 if v else 8), f & 255, f >> 8 | (0x80 if new else 0)))
    return bytes(o)+b'\0'
def nois(ps, vs):
    o = bytearray(); last = None
    for i in range(max(len(ps), len(vs))): v = round(vs[min(i, len(vs)-1)]*.8); o += bytes((1, v << 4 | (0 if v else 8), ps[min(i, len(ps)-1)], 0x80 if v != last else 0)); last = v
    return bytes(o)+b'\0'
def ramp(a, b, n): return [a*(b/a)**(i/max(1, n-1)) for i in range(n)]
def lin(a, b, n): return [round(a+(b-a)*i/max(1, n-1)) for i in range(n)]
def rep(x, n): return [v for v in x for _ in range(n)]
# name: (importance, tone, noise, sample)
def table():
    w = lambda f, k, n: [f*(1+k*np.sin(i*1.3)) for i in range(n)]
    return {'NONE': (0, None, None, None),
    'LOADED': (7, tone([330, 330, 660, 660, 660], [11, 8, 11, 7, 3], 2), nois([0x33, 0x22, 0x11], [13, 9, 0, 11, 6, 2]), None),
    'PERFECT': (8, tone([523, 523, 784, 784, 1047, 1047, 1568, 1568, 1568, 1568], [12, 9, 12, 9, 13, 10, 13, 9, 6, 3], 2), nois([0x33, 0x22, 0x11], [14, 9, 0, 12, 7, 3]), None),
    'FUMBLE': (7, tone([140, 140, 105, 105, 105, 80, 80, 80], [12, 9, 11, 9, 6, 9, 6, 2], 2), nois([0x55, 0x54, 0x65], [13, 9, 5, 11, 7, 3]), None),
    'GRAZE': (4, tone([2350, 3136, 3520, 3520], [7, 8, 5, 2], 0), None, None), 'GOLD': (3, tone([1568, 2093, 2637, 2637], [7, 7, 5, 2], 1), None, None),
    'CUT': (8, tone(w(128, .25, 24), [12]*20+[9, 6, 4, 2], 0), nois([0x43, 0x34, 0x44, 0x35], [12]*20+[9, 6, 4, 2]), None), 'DUCK': (3, tone([220, 165], [6, 3], 2), nois([0x34, 0x35], [7, 4, 2]), None),
    'SKY': (12, tone(ramp(120, 2600, 26)+ramp(2600, 60, 22), lin(5, 13, 26)+lin(14, 1, 22), 1), nois([0x11]*13+[0x22]*13+[0x44, 0x55, 0x65, 0x66, 0x67], lin(3, 9, 26)+lin(15, 1, 34)), None), 'BEAM': (8, tone(w(180, .5, 9), lin(12, 5, 9), 0), nois([0x44, 0x54, 0x45], lin(13, 5, 9)), None),
    'FULL': (9, tone([784]*3+[1047]*3+[1568]*3+[2093]*9, [11, 9, 7]*3+lin(12, 1, 9), 1), None, None),
    'RIFLE': (2, None, nois([0x21, 0x31, 0x42, 0x43, 0x53], [13, 10, 7, 4, 2]), None), 'RIFLE2': (3, tone(ramp(620, 140, 5), [9, 8, 6, 4, 2], 0), nois([0x20, 0x31, 0x32, 0x43, 0x53, 0x54], [15, 13, 10, 7, 4, 2]), None),
    'BREACH': (5, None, nois([0x32, 0x43, 0x53, 0x54, 0x55, 0x64], lin(15, 1, 14)), 'X_GUN'), 'FLAME': (2, None, nois([0x35, 0x44, 0x45, 0x54], [5, 8, 9, 8, 7, 6, 4, 2]), None), 'FROST': (2, None, nois([0x11, 0x02, 0x12, 0x01], [6, 8, 7, 6, 5, 4, 3, 1]), None),
    'ZAP': (3, tone([1900, 300, 1500, 240, 1700, 260, 1200, 200], [9, 8, 9, 7, 7, 5, 4, 2], 0), nois([0x1A, 0x0B, 0x1A, 0x2B], [8, 7, 8, 5, 4, 2]), None), 'SAW': (3, tone(ramp(300, 900, 10), lin(9, 3, 10), 1), nois([0x10, 0x11], lin(9, 2, 8)), None), 'CATCH': (4, tone([880, 1320, 1320, 1760], [10, 9, 6, 3], 1), nois([0x11], [8, 3]), None),
    'BALL': (5, tone(ramp(110, 330, 22), lin(11, 2, 22), 2), nois([0x66, 0x65], lin(8, 1, 20)), None), 'THRESH': (2, None, nois([0x30, 0x41, 0x52], [11, 8, 4]), None), 'LOB': (3, tone(ramp(240, 520, 7), [8, 8, 7, 6, 5, 3, 1], 2), None, None), 'EDGE': (4, tone(ramp(2400, 700, 8), [6, 8, 9, 7, 5, 3, 2, 1], 0), nois([0x10, 0x21, 0x22, 0x32], [6, 12, 11, 8, 5, 3, 1]), None),
    'JAM': (6, tone(rep([190, 150, 190, 150, 190, 150], 4), rep([10, 0], 4)*3, 2), nois([0x44, 0x33, 0x22], lin(11, 1, 26)), 'V_HEAT'), 'READY': (4, tone([990, 990, 1480, 1480, 1480], [8, 8, 9, 6, 3], 1), None, None), 'RAIL': (6, tone(ramp(2600, 90, 18), lin(13, 1, 18), 1), nois([0x10, 0x21, 0x32, 0x43, 0x54], lin(15, 1, 20)), 'X_RAIL'),
    'ROCKET': (4, None, nois([0x55, 0x45, 0x44, 0x43, 0x44, 0x45], [15, 14, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]), None), 'LOCK': (3, tone([1760, 1760, 2350], [7, 6, 5], 1), None, None), 'NO': (3, tone([150, 150, 150, 120, 120, 120], [9, 8, 0, 9, 7, 3], 2), None, None),
    'PLANT': (5, tone([330, 220, 440, 440, 660, 660], [10, 9, 9, 7, 6, 3], 2), nois([0x43, 0x54], [12, 9, 6, 3]), None), 'CHARGE': (5, tone(ramp(110, 260, 9), lin(12, 3, 9), 2), nois([0x54, 0x44, 0x34, 0x33], lin(12, 1, 11)), None), 'PHASE': (5, tone(ramp(520, 1900, 11), lin(9, 1, 11), 0), nois([0x22, 0x21, 0x11, 0x10], lin(9, 1, 10)), None),
    'SLOW': (8, tone(ramp(900, 80, 34), lin(12, 1, 34), 1), nois([0x31, 0x42, 0x53, 0x64], lin(9, 0, 30)), None), 'TAG': (7, tone([392, 392, 587, 587, 784, 784, 784, 1175, 1175, 1175], [11, 9, 11, 9, 12, 10, 8, 10, 6, 3], 2), None, None), 'SLAM': (7, None, nois([0x55, 0x65, 0x66], lin(15, 1, 20)), 'X_SLAM'),
    'HURT': (9, tone(ramp(640, 110, 14), lin(15, 2, 14), 2), nois([0x32, 0x43, 0x54], lin(14, 1, 12)), 'X_HURT'), 'DOWN': (10, tone(ramp(520, 60, 40), lin(14, 1, 40), 2), None, 'V_DOWN'), 'CLINK': (3, tone([2090, 2090, 1660, 1660, 1660, 1660], [9, 7, 6, 5, 3, 1], 0), nois([0x00], [8, 3]), None), 'BOOM': (7, None, nois([0x43, 0x54, 0x55, 0x65, 0x66, 0x67], lin(15, 1, 30)), 'X_BLAST'),
    'HIT': (1, tone([420, 300, 210], [7, 5, 2], 2), None, None), 'GORE': (4, tone(ramp(340, 90, 7), [10, 9, 8, 6, 4, 2, 1], 1), nois([0x52, 0x63, 0x55, 0x64], [11, 12, 9, 7, 5, 3, 1]), None), 'BIGGORE': (7, tone(ramp(260, 50, 16), lin(13, 1, 16), 1), nois([0x63, 0x64, 0x65, 0x56], lin(14, 1, 20)), 'X_SQUELCH'),
    'FREEZE': (5, tone([1320, 1980, 2640, 1980, 2640, 3300], [8, 8, 7, 6, 4, 2], 0), nois([0x01, 0x00], [7, 5, 3, 1]), 'X_ICE'), 'SHATTER': (6, tone([2637, 2093, 3136, 2489, 1760, 2093], [10, 9, 8, 6, 4, 2], 0), nois([0x10, 0x01, 0x11, 0x00], lin(13, 1, 14)), 'X_SHATTER'), 'SPIT': (4, tone(ramp(260, 720, 7), [10, 10, 9, 7, 5, 3, 1], 1), nois([0x52, 0x43], [9, 7, 4, 2]), None),
    'POUNCE': (4, tone(w(330, .3, 10), lin(9, 1, 10), 1), None, 'X_GROWL'), 'ROAR': (7, None, nois([0x67, 0x66, 0x67, 0x57], lin(12, 1, 40)), 'X_ROAR'), 'STOMP': (6, None, nois([0x66, 0x67, 0x77], lin(15, 1, 18)), 'X_SLAM'), 'CRATE': (4, tone([190, 130, 160, 100], [9, 7, 5, 2], 2), nois([0x34, 0x45, 0x35, 0x54], lin(13, 1, 11)), None), 'SPAWN': (3, tone(ramp(70, 190, 14), lin(3, 8, 14), 1), nois([0x65, 0x64, 0x63], lin(3, 7, 12)), None),
    'GATE': (6, tone(ramp(160, 70, 16), lin(11, 1, 16), 2), nois([0x45, 0x55, 0x65], lin(13, 1, 18)), 'X_SLAM'), 'OPEN': (6, tone([196]*3+[294]*3+[392]*3+[587]*8, [9, 8, 7]*3+lin(10, 1, 8), 2), nois([0x33, 0x34], lin(7, 1, 14)), None), 'PICK': (5, tone([660, 660, 990, 990, 1320, 1320, 1320], [10, 8, 10, 8, 9, 5, 2], 2), None, None), 'CORE': (4, tone([1175, 1175, 1568, 1568, 2350, 2350], [8, 6, 8, 6, 7, 3], 1), None, None),
    'MOVE': (3, tone([1046, 1046, 1046], [8, 5, 2], 1), None, None), 'OK': (5, tone([784]*3+[1175]*8, [10, 9, 8]+lin(11, 1, 8), 2), None, None), 'BACK': (5, tone([392]*3+[262]*6, [9, 8, 7]+lin(9, 1, 6), 2), None, None), 'TYPE': (1, tone([1568, 1568], [4, 1], 0), None, None), 'THUNDER': (3, None, nois([0x67, 0x66, 0x77, 0x67], lin(9, 1, 60)), 'X_THUNDER'), 'ALARM': (6, tone(rep([440, 740]*3, 12), rep([10], 72)+[0], 1), None, None), 'WARN': (8, tone(rep([330, 0x7F]*4, 9), rep([12, 0]*4, 9), 1), None, 'V_WARN'),
    'TITLE': (12, None, None, 'V_TITLE'), 'CONTACT': (12, None, None, 'V_CONTACT'), 'CLEAR': (11, None, None, 'V_CLEAR'), 'WEAPON': (11, tone([392]*4+[523]*4+[659]*4+[784]*14, [11, 9, 7, 5]*3+lin(12, 1, 14), 2), None, 'V_WEAPON'), 'VITALS': (9, tone(rep([880, 880], 5), [9]*5+[0]*3+[9]*5+[0], 1), None, 'V_VITALS'), 'EVID': (11, tone([587]*4+[740]*4+[880]*4+[1175]*14, [10, 8, 6, 4]*3+lin(11, 1, 14), 1), None, 'V_EVID'),
    'GO': (9, None, None, 'V_GO'), 'WIN': (12, None, None, 'V_WIN'), 'SHRIEK': (6, tone(ramp(1500, 400, 20), lin(10, 1, 20), 1), None, 'X_SHRIEK'), 'HUGE': (11, None, nois([0x77, 0x67, 0x76], lin(14, 1, 70)), 'X_HUGE'), 'BIGBOOM': (10, tone(ramp(200, 40, 34), lin(12, 1, 34), 2), nois([0x44, 0x55, 0x65, 0x66, 0x76, 0x77], lin(15, 1, 56)), 'X_BIG'), 'CORE2': (8, tone([523]*3+[659]*3+[784]*3+[1046]*3+[1318]*12, [10, 8, 6]*4+lin(11, 1, 12), 2), None, 'V_CORE')}
def smp(n): return ready(voice.FX[n](), 1.25) if n in voice.FX else ready(voice.say(*voice.SAY[n][:1], f0=voice.SAY[n][1], speed=voice.SAY[n][2]), 1.35)
def samples(): return {n: smp(n) for n in list(voice.FX)+list(voice.SAY)}
def stems(jobs):
    with ProcessPoolExecutor(6) as ex: return list(ex.map(songs.render, *zip(*jobs)))
def data(): 
    S = songs.make(); jobs = [(s.R, *t) for s in S for t in s.stems]; return stems([(R, b, a, k) for R, b, a, k in jobs])
def build(pk):
    names = [x.strip()[2:] for x in re.search(r'enum \{(.*?)\}', open(os.path.join(ROOT, 'src', 'snd.h')).read(), re.S).group(1).split(',') if x.strip() and x.strip() != 'N_SFX']
    T = table(); assert not [n for n in names if n not in T], [n for n in names if n not in T]; SM = cached('samples', ['synth.py', 'voice.py'], samples); order = list(SM); rows = []
    for n in order: b, a = pk.add('_smp', SM[n]); rows.append((b, a, len(SM[n])//16))
    blob = bytearray(); pos = {}
    def put(d):
        if d is None: return 0
        if d not in pos: pos[d] = len(blob); blob.extend(d)
        return pos[d]+1
    ent = [(T[n][0], put(T[n][1]), put(T[n][2]), order.index(T[n][3])+1 if T[n][3] else 0) for n in names]; hd = bytearray(); base = len(ent)*6+len(rows)*5; adr = pk.add('SFX', bytes(base+len(blob)))
    for p, t, z, s in ent: f = lambda q: (adr[1]+base+q-1) if q else 0; hd += bytes((p, s, f(t) & 255, f(t) >> 8, f(z) & 255, f(z) >> 8))
    for b, a, n in rows: hd += bytes((b, a & 255, a >> 8, n & 255, n >> 8))
    i, o = adr[0]-32, adr[1]-0x4000; pk.banks[i][o:o+base+len(blob)] = bytes(hd)+bytes(blob); pk.define('N_SND', len(ent))
    S = songs.make(); st = cached('stems', ['synth.py', 'songs.py'], data); k = 0; tab = []
    for s in S:
        loc = []
        for bars, a, q in s.stems:
            d = st[k]; k += 1; n = bars*16*s.R; assert len(d) == n*16, (s.name, len(d), n*16); loc.append((*pk.long('stems', d), n))
        head = 4+len(s.order)+len(s.secs)*11; body = bytearray(); sec = bytearray(); where = {}
        def ptr(d):
            if d not in where: where[d] = head+len(body); body.extend(d)
            return where[d]
        for q, L, H, C in s.secs: b, a, n = loc[q]; p = [ptr(x) for x in (L, H, C)]; sec += bytes((b, a & 255, a >> 8, n & 255, n >> 8))+b''.join(bytes((v & 255, v >> 8)) for v in p)
        tab.append(pk.add('_song', bytes((s.R, len(s.order), s.loop, 0))+bytes(s.order)+bytes(sec)+bytes(body)))
    pk.table('song_t', tab)
    for i, s in enumerate(S): pk.define('M_'+s.name.upper(), i+1)
    pk.define('N_SONGS', len(S)); pk.tabs.append('const u16 note_f[84] = {'+','.join(map(str, FREQ))+'};'); pk.tabs.append(f'const u8 voices[{len(songs.VOICE)}][8] = {{'+','.join('{'+','.join(map(str, (*v, 0)))+'}' for v in songs.VOICE.values())+'};'); pk.tabs.append(f'const u8 arps[{len(songs.ARP)}][4] = {{'+','.join('{'+','.join(map(str, a))+'}' for a in songs.ARP)+'};')
    pk.head.append(f'extern const u16 note_f[84]; extern const u8 voices[{len(songs.VOICE)}][8]; extern const u8 arps[{len(songs.ARP)}][4];')
if __name__ == '__main__':
    import sys, time; t = time.time(); samples(); print('samples', time.time()-t); data(); print('stems', time.time()-t)
