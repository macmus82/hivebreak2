"""Listens to the game: records what the sound chip puts out. snd.record(g, frames) -> float samples, mono + stereo peak"""
import ctypes as C, wave
import numpy as np
from gb import *
RATE = 48000
def record(g, n, keys=None, step=1):
    buf = np.zeros(int(n/59.7*RATE*2.2)+20000, np.int16); L.m_aud(g.m, buf.ctypes.data, len(buf)//2)
    for i in range(0, n, step): g.run(step, keys(i) if keys else None)
    k = L.m_an(g.m); return buf[:k*2].reshape(-1, 2).astype(float)/32768
def save(x, path): d = (np.clip(x, -1, 1)*32767).astype(np.int16); w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(d.tobytes()); w.close()
def spec(x, path, top=5000, w=1200):
    """picture of the sound: time across, pitch up"""
    m = x.mean(1); n = 4096; hop = max(1, (len(m)-n)//w); F = np.array([np.abs(np.fft.rfft(m[i*hop:i*hop+n]*np.hanning(n)))[:int(top*n/RATE)] for i in range(w)]); d = 20*np.log10(F.T[::-1]+1e-3); d = np.clip((d+20)/70, 0, 1)*255; Image.fromarray(d.astype(np.uint8)).save(path)
if __name__ == '__main__':
    g = GB(rate=RATE); g.watch(at='_frame'); g.run(60); x = record(g, 900); save(x, os.path.join(ROOT, 'build', 'snd.wav')); spec(x, os.path.join(ROOT, 'build', 'snd.png')); print('peak', np.abs(x).max(), 'rms', np.sqrt((x**2).mean()), g.busy(), g.seen())
