import sys
from multiprocessing import Pool
import numpy as np
import marines as M, spr
from pack import cached
SRC = ['rt.py', 'marines.py', 'spr.py', 'gen_marines.py']
# picture number: standing 0-15 (gun direction); running 16+(run*6+step)*16+gun; going down 784-787; ducked 788-803
def one(a):
    who, run, step, aim, moving = a
    if run == -2: return spr.figure(M.frame(who, 0, 0, aim*22.5, False, duck=4.), M.AX, M.AY, 0 if who == 'cole' else 1, 2)
    if run < 0: return spr.figure(M.frame(who, down=step), M.AX, M.AY, 0 if who == 'cole' else 1, 2)
    return spr.figure(M.frame(who, run*45, step/6, aim*22.5, moving), M.AX, M.AY, 0 if who == 'cole' else 1, 2)
def jobs(who): return [(who, 0, 0, a, False) for a in range(16)]+[(who, r, s, a, True) for r in range(8) for s in range(6) for a in range(16)]+[(who, -1, k, 0, False) for k in range(4)]+[(who, -2, 0, a, False) for a in range(16)]
def make(who):
    with Pool(6) as p: return p.map(one, jobs(who), 16)
def build(pk):
    for who in ('cole', 'mara'):
        fr = cached('marine-'+who, SRC, make, who); n = [f[0] for f in fr]; print(who, len(fr), 'pictures, pieces', np.mean(n).round(2), max(n)); pk.run('MAR_'+who.upper(), fr, 256)
if __name__ == '__main__':
    from pack import Pack
    build(Pack())
