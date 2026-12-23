from multiprocessing import Pool
import aliens as A, spr
from pack import cached
SRC = ['rt.py', 'aliens.py', 'spr.py', 'gen_aliens.py']
SIZE = {'S': (1, 1, 32), 'M': (2, 1, 64), 'T': (2, 2, 128), 'L': (3, 2, 256), 'X': (4, 2, 256)}          # pieces across, down; bytes a picture
def one(a): k, d, ph, act = a; c, r, _ = SIZE[A.KINDS[k][1]]; return spr.grid(A.shot(k, d, ph, act), c, r)
def make(k):
    with Pool(6) as p: return p.map(one, [(k, d, *q) for d in range(8) for q in A.poses(k)], 4)
def build(pk):
    rows = []
    for i, k in enumerate(A.KINDS):
        fr = cached('alien-'+k, SRC, make, k); sz = SIZE[A.KINDS[k][1]][2]; pk.define('K_'+k.upper(), i+1); pk.define('ST_'+k.upper(), A.KINDS[k][6])
        if sz*len(fr) <= 0x4000: rows.append(pk.add('alien_'+k, b''.join(f+b'\0'*(sz-len(f)) for f in fr)))
        else: rows.append((pk.run('ALIEN_'+k.upper(), fr, sz), 0x4000))
    pk.define('N_KINDS', len(rows)); pk.table('alien_art', rows)
