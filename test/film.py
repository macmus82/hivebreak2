"""Films real play, picture and sound: film.py <out.mp4> <clip>...   clip = room:seed:skip:seconds[:weapon]   (room: 0 = the first, or its number)"""
import subprocess, sys, tempfile, wave
from bot import *
R = 48000; FPS = 8388608/2/70224
def film(c, path):
    q = [int(float(v)) for v in c.split(':')]; g = GB(rate=R); a = g.sym['_dbg_room'] & 0xFFFF
    for _ in range(40):
        if q[0]: g.ram[a-0xC000] = 0xA5
        g.run(1)
    b = Bot(g, q[1]); b.play(100)
    if len(q) > 4: g.set('pl', q[4], 0, 'wpn'); g.set('hud_new', 1)
    b.play(int(q[2]*60)); n = int(q[3]*FPS); buf = np.zeros((int(R*(q[3]+2)), 2), np.int16)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '160x144', '-r', f'{FPS}', '-i', '-', '-vf', 'scale=960:864:flags=neighbor', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', path+'.v.mp4'], stdin=subprocess.PIPE)
    L.m_aud(g.m, buf.ctypes.data, len(buf))
    for _ in range(n): g.set('pl', max(3, g.get('pl', 0, 'hp')), 0, 'hp'); g.run(1, b.think()); p.stdin.write(g.shot().tobytes())
    k = L.m_an(g.m); L.m_aud(g.m, None, 0); p.stdin.close(); p.wait(); x = buf[:k]; f = np.minimum(1, np.minimum(np.arange(k), np.arange(k)[::-1])/2400)[:, None]
    w = wave.open(path+'.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*f).astype(np.int16).tobytes()); w.close()
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', path+'.v.mp4', '-i', path+'.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', path+'.mp4']); return path+'.mp4'
if __name__ == '__main__':
    from multiprocessing import Pool
    with tempfile.TemporaryDirectory() as T, Pool(4) as p:
        L_ = p.starmap(film, [(c, f'{T}/c{i}') for i, c in enumerate(sys.argv[2:])], 1); open(T+'/l.txt', 'w').write(''.join(f"file '{q}'\n" for q in L_))
        subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', T+'/l.txt', '-c', 'copy', '-movflags', '+faststart', sys.argv[1]])
