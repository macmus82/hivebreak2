"""Chooses the 33 bytes the cable uses (src/link.c): no single fault may turn one into another that would be believed.
usage: link_codes.py seed   (prints the table in use, then a better one if it finds it)"""
import numpy as np, random, sys, re, time
cur=[int(x,16) for x in re.search(r'code\[33\] = \{([^}]*)\}',open('src/link.c').read()).group(1).split(',')]
lab=lambda i: 9 if i==32 else i>>3
# what one fault can turn word x into: a flipped bit; a clock that did not arrive (the receiver of the other side sees a bit twice; this side is one bit behind)
def flips(x): return [x^(1<<k) for k in range(8)]
def twice(x):                      # the sender missed clock k: it shows the same bit again
    b=[x>>7-i&1 for i in range(8)]; return [int(''.join(map(str,(b[:k]+[b[k-1] if k else b[0]]+b[k:])[:8])),2) for k in range(1,8)]
def behind(x,y):                   # the receiver missed clock k of x: seven bits, then the first of the next byte
    b=[x>>7-i&1 for i in range(8)]; f=y>>7&1; return [int(''.join(map(str,b[:k]+b[k+1:]+[f])),2) for k in range(8)]
OK=[v for v in range(256) if v not in (0,255,0x7F,0x80,0xB4,0x4B)]
def cost(C,show=0):
    inv={c:i for i,c in enumerate(C)}; t=[0,0,0]
    for i,x in enumerate(C):
        L=lab(i)
        def bad(y):
            j=inv.get(y); 
            if j is None or j==i or j==32: return 0
            return 1 if (L==9 or lab(j)==L or lab(j)==(L+1)&3) else .1
        t[0]+=sum(bad(y) for y in flips(x)); t[1]+=sum(bad(y) for y in twice(x))
        t[2]+=sum(bad(y) for y in ((x>>1),(x>>1)|128))
        t[1]+=.02*sum(bad(z) for y in flips(x) for z in flips(y) if z!=x)
        for f in (0,128): t[2]+=.5*sum(bad(y) for y in behind(x,f))
    return t if show else 20*t[0]+2*t[1]+2*t[2]
print('now',cost(cur,1))
def run(seed,T=40):
    r=random.Random(seed); C=r.sample(OK,33); c=cost(C); best=(c,C[:]); t0=time.time(); n=0
    while time.time()-t0<T:
        temp=6*(1-(time.time()-t0)/T)**2+.05; D=C[:]
        if r.random()<.6: D[r.randrange(33)]=r.choice([v for v in OK if v not in C])
        else: a,b=r.sample(range(33),2); D[a],D[b]=D[b],D[a]
        d=cost(D); n+=1
        if d<=c or r.random()<np.exp((c-d)/temp): C,c=D,d
        if c<best[0]: best=(c,C[:])
    return best
b=run(int(sys.argv[1])); print(b[0],cost(b[1],1),','.join('0x%02X'%x for x in b[1]))
