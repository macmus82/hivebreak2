"""Puts pictures and sound into ROM banks and tells the C code where they are. Also joins them to the linked program."""
import hashlib, os, pickle, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GEN = os.path.join(ROOT, 'build', 'gen'); CACHE = os.path.join(ROOT, 'build', 'cache')
os.makedirs(GEN, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
FIRST = 32          # code lives below


def cached(name, files, fn, *a, key=''):
    """fn(*a), remembered until one of the files (in tools/) or the arguments change"""
    h = hashlib.sha1((repr(a)+key).encode())
    for f in files: h.update(open(os.path.join(ROOT, 'tools', f), 'rb').read())
    p = os.path.join(CACHE, f'{name}-{h.hexdigest()[:16]}.pkl')
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    v = fn(*a); t = f'{p}.{os.getpid()}'; pickle.dump(v, open(t, 'wb')); os.replace(t, p); return v


class Pack:
    def __init__(s): s.banks = [bytearray()]; s.head = []; s.tabs = []; s.use = {}; s.tail = 0
    def _room(s, n, align):
        """first bank with space"""
        for i, b in enumerate(s.banks):
            o = -(-len(b)//align)*align
            if o+n <= 0x4000: return i, o
        s.banks.append(bytearray()); return len(s.banks)-1, 0
    def add(s, name, data, align=16):
        """one piece that fits in a bank. -> (bank, address)"""
        assert len(data) <= 0x4000, (name, len(data)); i, o = s._room(len(data), align); b = s.banks[i]; b.extend(b'\0'*(o-len(b))); b.extend(data)
        r = (FIRST+i, 0x4000+o); s.use[name.split('_')[0]] = s.use.get(name.split('_')[0], 0)+len(data)
        if name[0] != '_': s.head.append(f'#define B_{name} {r[0]}\n#define A_{name} 0x{r[1]:04X}')
        return r
    def run(s, name, items, size):
        """many equal slots over whole banks in a row: slot n is in bank B+n/per at 0x4000+size*(n%per)"""
        per = 0x4000//size; n = -(-len(items)//per)
        while len(s.banks[-1]) == 0 and len(s.banks) > 1: s.banks.pop()
        b0 = len(s.banks) if len(s.banks[-1]) else len(s.banks)-1
        if b0 < len(s.banks): s.banks.pop()
        for k in range(n):
            d = bytearray()
            for it in items[k*per:(k+1)*per]: assert len(it) <= size, (name, len(it)); d += bytes(it)+b'\0'*(size-len(it))
            s.banks.append(d)
        s.head.append(f'#define B_{name} {FIRST+b0}'); s.use[name] = s.use.get(name, 0)+size*len(items); return FIRST+b0
    def long(s, name, data):
        """a long stretch over banks in a row, starting anywhere (16-byte steps). -> (bank, address)"""
        n = len(data); s.use[name] = s.use.get(name, 0)+n; b = s.banks[-1]; o = -(-len(b)//16)*16
        if o >= 0x3000 or s.tail != len(s.banks): s.banks.append(bytearray()); o = 0
        b = s.banks[-1]; b.extend(b'\0'*(o-len(b))); r = (FIRST+len(s.banks)-1, 0x4000+o)
        while data:
            b = s.banks[-1]; k = 0x4000-len(b); b.extend(data[:k]); data = data[k:]
            if data: s.banks.append(bytearray())
        s.tail = len(s.banks); return r
    def table(s, name, rows):
        """banks and addresses the program looks things up by"""
        s.head.append(f'extern const far_t {name}[{len(rows)}];'); s.tabs.append(f'const far_t {name}[{len(rows)}] = {{'+','.join(f'{{{b},(const u8*)0x{a:04X}}}' for b, a in rows)+'};')
    def define(s, k, v): s.head.append(f'#define {k} {v}')
    def write(s):
        open(os.path.join(GEN, 'assets.h'), 'w').write('#pragma once\n'+'\n'.join(s.head)+'\n')
        open(os.path.join(GEN, 'assets.c'), 'w').write('#include "hb.h"\n'+'\n'.join(s.tabs)+'\n')
        open(os.path.join(GEN, 'banks.bin'), 'wb').write(b''.join(bytes(b)+b'\xff'*(0x4000-len(b)) for b in s.banks))
        print(f'assets: {len(s.banks)} banks, {sum(map(len, s.banks))/1024:.0f} KB:', ', '.join(f'{k} {v/1024:.0f}' for k, v in sorted(s.use.items(), key=lambda x: -x[1])))


def join(rom, out):
    """linked program + banks -> cartridge of 2^n banks with a right header"""
    d = bytearray(open(rom, 'rb').read()); assert len(d) <= FIRST*0x4000, 'code too big'; d += b'\xff'*(FIRST*0x4000-len(d)); d += open(os.path.join(GEN, 'banks.bin'), 'rb').read()
    n = 64
    while n*0x4000 < len(d): n *= 2
    d += b'\xff'*(n*0x4000-len(d)); assert n <= 256; d[0x148] = n.bit_length()-2
    c = 0
    for b in d[0x134:0x14D]: c = (c-b-1) & 255
    d[0x14D] = c; d[0x14E:0x150] = b'\0\0'; t = sum(d) & 0xFFFF; d[0x14E:0x150] = bytes((t >> 8, t & 255)); open(out, 'wb').write(d); print(f'{out}: {len(d)//1024} KB')


if __name__ == '__main__': join(sys.argv[1], sys.argv[2])
