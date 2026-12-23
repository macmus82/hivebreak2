"""Films real play, picture and sound: film.py <out.mp4> <clip>...
clip = area:seed:skip:seconds[:weapon,weapon[:boss][:quick][:storm][:charge]]  or  title:seconds  or  story:picture:seconds   (skip: seconds of play before the camera runs;
storm, storm2: the giant is brought to its first or second storm when the camera starts; charge: the Skyfire is ready)"""
import subprocess, sys, tempfile, wave
from bot import *
R = 48000; FPS = 8388608/2/70224
def film(c, path):
    q = c.split(':'); g = GB(rate=R); b = None; sec = float(q[1] if q[0] == 'title' else q[2] if q[0] == 'story' else q[3])
    if q[0] == 'title': g.run(60)
    elif q[0] == 'story': g.run(150); g.tap('s'); g.run(24); g.tap('a'); g.run(12); g.tap('a'); g.run(40); [(g.tap('a'), g.run(300)) for _ in range(int(q[1]))]
    else:
        area, seed = int(q[0]), int(q[1]); A = g.sym['_dbg_area'] & 0xFFFF; B = g.sym['_dbg_room'] & 0xFFFF
        for _ in range(40):
            g.ram[A-0xC000] = area
            if 'boss' in q: g.ram[B-0xC000] = 1
            g.run(1)
        while g.get('wy') != 128: g.run(5)
        if len(q) > 4:
            for i, w in enumerate(q[4].split(',')): g.set('pl', int(w), i, 'wpn'); g.set('pl', 1, i, 'mk')
            g.set('hud_new', 1)
        b = Bot(g, seed, 'quick' if 'quick' in q else 'good')
        for _ in range(int(float(q[2])*60)): care(g); b.play(1)
        if 'charge' in q: g.set('charge', 240)
        if 'storm' in q or 'storm2' in q: two = 'storm2' in q; g.set('storms', int(two)); v = (g.get('bo_max') | g.get('bo_max', 1) << 8)*(36 if two else 68)//100; g.set('bo_hp', v & 255); g.set('bo_hp', v >> 8, 1)
    n = int(sec*FPS); buf = np.zeros((int(R*(sec+2)), 2), np.int16)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '160x144', '-r', f'{FPS}', '-i', '-', '-vf', 'scale=640:576:flags=neighbor', '-c:v', 'libx264', '-crf', os.environ.get('CRF', '30'), '-preset', 'slow', '-pix_fmt', 'yuv420p', path+'.v.mp4'], stdin=subprocess.PIPE)
    L.m_aud(g.m, buf.ctypes.data, len(buf))
    for _ in range(n):
        if b: care(g); g.run(1, b.think() if g.get('wy') == 128 else '')
        else: g.run(1)
        p.stdin.write(g.shot().tobytes())
    k = L.m_an(g.m); L.m_aud(g.m, None, 0); p.stdin.close(); p.wait(); x = buf[:k]; f = np.minimum(1, np.minimum(np.arange(k), np.arange(k)[::-1])/2400)[:, None]
    w = wave.open(path+'.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*f*1.6).clip(-32768, 32767).astype(np.int16).tobytes()); w.close()
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', path+'.v.mp4', '-i', path+'.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', path+'.mp4']); return path+'.mp4'
def care(g):
    for i in (0, 1): g.set('pl', max(3, g.get('pl', i, 'hp')), i, 'hp')
if __name__ == '__main__':
    from multiprocessing import Pool
    with tempfile.TemporaryDirectory() as T, Pool(int(os.environ.get('J', 5))) as p:
        L_ = p.starmap(film, [(c, f'{T}/c{i}') for i, c in enumerate(sys.argv[2:])], 1); open(T+'/l.txt', 'w').write(''.join(f"file '{q}'\n" for q in L_))
        subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', T+'/l.txt', '-c', 'copy', '-movflags', '+faststart', sys.argv[1]])
