"""Packs the title, the story pictures, the armoury's pictures and the letters; wraps the texts."""
import os, sys, textwrap
from multiprocessing import Pool
import numpy as np
import quant, story, arms, faces, logs
from gen_ui import F57
from pack import cached, GEN
SRC = ['story.py', 'scenes.py', 'logs.py', 'arms.py', 'faces.py', 'quant.py', 'rt.py', 'gen_story.py']
F57 = dict(F57); F57.update(dict(a='2054545478', b='7F48444438', c='3844444420', d='384444487F', e='3854545418', f='087E090102', g='0C5252523E', h='7F08040478', i='00447D4000', j='2040443D00', k='7F10284400', l='00417F4000', m='7C04180478', n='7C08040478', o='3844444438', p='7C14141408', q='081414187C', r='7C08040408', s='4854545420', t='043F444020', u='3C4040207C', v='1C2040201C', w='3C4030403C', x='4428102844', y='0C5050503C', z='4464544C44'))
F57[';'] = '0056360000'; F57['&'] = '3649552250'; F57['#'] = '147F147F14'
PICT = {'{': ['........', '....22..', '...222..', '..2222..', '.22222..', '..2222..', '...222..', '....22..'], '}': ['........', '..22....', '..222...', '..2222..', '..22222.', '..2222..', '..222...', '..22....'], '|': ['........', '.222222.', '.233332.', '.233322.', '.233222.', '.222222.', '........', '........'], '~': ['........', '.222222.', '.2....2.', '.2....2.', '.2....2.', '.222222.', '........', '........'],
    '`': ['........', '...22...', '..2332..', '.233332.', '.222222.', '..2222..', '...22...', '........'], '\x7f': ['........', '........', '.222222.', '..2222..', '...22...', '........', '........', '........'], '_': ['........']*3+['22222222']+['........']*4, '^': ['........', '...22...', '..2222..', '.222222.', '........', '........', '........', '........']}


def letters():
    T = []
    for n in range(32, 128):
        c = chr(n); a = np.zeros((8, 8), np.uint8)
        if c in PICT: a = np.array([[0 if q == '.' else int(q) for q in r] for r in PICT[c]], np.uint8)
        elif c in F57:
            g = np.zeros((9, 9), bool)
            for i in range(5):
                v = int(F57[c][i*2:i*2+2], 16)
                for y in range(8):
                    if v >> y & 1: g[y, i+1] = True
            s = np.zeros((9, 9), bool); s[1:, 1:] = g[:-1, :-1]; a = np.where(g, 3, np.where(s, 1, 0)).astype(np.uint8)[:8, :8]
        T.append(a)
    return quant.enc(np.array(T).reshape(-1, 64))


def best(a, np_, lim, dit, w=None, seeds=3):
    return min((quant.picture(a, np_, lim, sd, dit, 16, w) for sd in range(seeds)), key=lambda q: (((q['rgb']-a)@quant.W)**2).sum())
def pic(n):
    """palettes (56), map 18 x 32, colours 18 x 32, tiles"""
    a, w = (story.PICS | logs.PICS)[n](); h = a.shape[0]//8; q = best(a, 7 if n == 'title' else 6, 328 if h == 18 else 240, .3, w, 6 if n == 'title' else 3); M = np.zeros((18, 32), np.uint8); A = np.full((18, 32), 0x0F, np.uint8); k = q['map'].reshape(h, 20)
    M[:h, :20] = (128+k) & 255; A[:h, :20] = q['own'].reshape(h, 20) | (k > 255) << 3 | q['fx'].reshape(h, 20) << 5 | q['fy'].reshape(h, 20) << 6; P = np.zeros((7, 4, 3)); P[:len(q['pal'])] = q['pal']
    return bytes([len(q['tiles']) & 255, len(q['tiles']) >> 8])+bytes(6)+quant.word(P).astype('<u2').tobytes()+M.tobytes()+A.tobytes()+quant.enc(q['tiles']), q['rgb']
TXT0 = np.array([0x0C41 & 31, 0x0C41 >> 5 & 31, 0x0C41 >> 10])/31      # the ground of the screens with words (txt_pal in src/ui.c)
def small(i):
    """weapons 0-11 (8 x 3 tiles, two palettes), then the faces (5 x 5; Cole's second palette is Mara's first): palettes, a colour for each tile, tiles"""
    if i > 11:
        w = ('cole', 'mara')[i-12]; P, own, idx, _ = faces.face(w); P = np.concatenate([np.repeat(TXT0[None, None], 2, 0), P], 1); return quant.word(P).astype('<u2').tobytes()+bytes(own.astype(np.uint8).tolist())+bytes(-(16+len(own)) % 16)+quant.enc(idx), faces.shown(w, TXT0)
    a = arms.arm(i); n = 2; bg = arms.c255(arms.BG); PAL = best(a, n, 99, 0)['pal'].copy(); T = quant.split(a)
    for p in range(n): PAL[p][0] = TXT0                       # the ground is the same everywhere
    own = np.stack([(((T@quant.W)[:, :, None]-PAL[p]@quant.W)**2).sum(-1).min(-1).sum(-1) for p in range(n)], 1).argmin(1); idx = quant.indices(T, PAL, own, 0.); P = np.zeros((2, 4, 3)); P[:n] = PAL
    return quant.word(P).astype('<u2').tobytes()+bytes(own.astype(np.uint8).tolist())+bytes(-(16+len(own)) % 16)+quant.enc(idx), quant.join(np.take_along_axis(PAL[own], idx[..., None], 1), a.shape[1]//8)


# ---------------------------------------------------------------- the words
STORY = [('base', ['Deepwell 9 burned. Two marines walked out of it: Cole Brandt and Mara Quill.', 'They carried the drill logs. By morning every world had read them.']),
    ('news', ['The company Halden Deep had woken the hive on purpose. Thirty worlds took to the streets.']),
    ('morrow', ['So Halden shot down the ship that was taking the survivors home.', 'It fell on Port Meridian. Halden owns the city, the police and the news.']),
    ('crash', ['There was a piece of the hive in the hold. Now it is loose in the ash.', 'Mara: We go through.|Cole: Through what?|Mara: All of it.']),
    ('docks', ['The harbour has drowned. The last train leaves from the far side of the water.', 'Cole: Can you swim in that?|Mara: Nobody can swim in that.']),
    ('train', ['One line still runs, straight to Halden\'s own gate. We ride on the roof.', 'So does something else.']),
    ('ward', ['Saint Orla\'s, end of the line. The sign says quarantine.', 'The doors only lock from the outside.|Mara: These were never patients.']),
    ('glass', ['Behind the wards are gardens under glass.', 'Halden was not curing anyone. It was growing something.']),
    ('foundry', ['The foundry never stopped. It casts links for a cable that goes straight up.', 'Cole: How far up?|Mara: All the way.']),
    ('tower', ['Director Hale gave the order for Deepwell and the order for the Morrow.', 'Cole: I want to ask him why.|Mara: I don\'t.']),
    ('cable', ['Hale only served it. The hive takes its orders from above.', 'And the lift is still running.']),
    ('cradle', ['They built a cradle in orbit and sang into the dark until something answered.', 'It is still singing.']),
    ('fall', ['The Cradle came down over the sea. It burned for three nights, and then the sky was quiet.', 'But other hives had heard the song. They are awake, and they wait for the next one.', 'Nine logs lay in the city. One of them says how to answer.||      THE END']),
    ('quiet', ['With all nine logs they had every note of the song. Mara played it backwards.', 'On every world where the hive had stirred, it lay down and did not get up again.']),
    ('dawn', ['In Port Meridian the ash stopped falling. Doors opened.', 'Cole: What do we do now?|Mara: We sleep in.', '||      THE END'])]
LOGS = ['Day 1. We lowered a speaker down the shaft and played it a tone. Something played it back.', 'Day 12. It learns. We send four notes, it sends five. The board is delighted.', 'Day 30. The night train brings more sleepers. Nobody asks where they come from.', 'Day 41. Those who hear the song stop eating. Then they stop being ours.', 'Day 58. It grows faster under glass. It likes the warmth, and the company.', 'Day 77. Links cast for the cable: forty thousand. Men lost: not recorded.', 'Day 90. Hale calls the hive a work force. It never sleeps and never asks.', 'Day 102. The Caller is in place. It sings to every hive there is. All of them answered.', 'Day 103. Played backwards, the song puts them to sleep. Nobody must ever know.']
ARMT = [('RIFLE', 'Short bursts. The first shots of each are the best ones.'), ('BREACHER', 'The kick throws you back. Shoot to dodge!'), ('DRAGON', 'Sets the floor on fire. Draw walls while you run.'), ('ARC ROD', 'Press to plant the rod. Lightning runs from it to you.'), ('LONGBOLT', 'Hold to charge, let go. It goes through everything.'), ('RIPSAW', 'It comes back. Catch it and it flies faster.'), ('SWARM', 'Hold to mark them, let go: a rocket for each.'), ('FROST', 'Freeze them, then dodge through them: they shatter.'), ('GRAVITY', 'Pulls them all together. Press again and it bursts.'), ('THRESHER', 'Faster the longer you hold, but it slows your legs.'), ('STICKIES', 'They stick to everything. Let go and they blow up.'), ('EDGE', 'A blade. Every cut is a leap, and shots can\'t stop it.')]
def wrap(t, rows, w=20):
    L = [];
    for part in t.split('|'): L += textwrap.wrap(part, w) if part.strip() and not part.startswith(' ') else [part]
    assert len(L) <= rows and max(map(len, L)) <= w, (t, L); return '\\n'.join(L).replace('"', '\\"')
def texts():
    o = ['/* made by tools/gen_story.py */']; pages = []; first = []
    for n, P in STORY: first.append(len(pages)); pages += [wrap(p, 5) for p in P]
    o.append('static const u8 st_first[] = { '+','.join(map(str, first+[len(pages)]))+' };'); o.append('static const char *const st_page[] = {\n'+',\n'.join(f'"{p}"' for p in pages)+' };')
    o.append('static const char *const log_t[9] = {\n'+',\n'.join(f'"{wrap(p, 5)}"' for p in LOGS)+' };'); o.append('static const char *const arm_n[12] = { '+','.join(f'"{n}"' for n, _ in ARMT)+' };'); o.append('static const char *const arm_t[12] = {\n'+',\n'.join(f'"{wrap(t, 3)}"' for _, t in ARMT)+' };')
    t = '\n'.join(o)+'\n'; p = os.path.join(GEN, 'texts.h')
    if not os.path.exists(p) or open(p).read() != t: open(p, 'w').write(t)
def one(n): return cached('pic-'+n, SRC, pic, n) if isinstance(n, str) else cached(f'small-{n}', SRC, small, n)
def build(pk):
    N = list(story.PICS); assert [n for n, _ in STORY] == [n for n in N if n not in ('title', 'over')], N; N += list(logs.PICS)
    with Pool(6) as p: out = p.map(one, N+list(range(14)), 1)
    for i, n in enumerate(N): pk.define('PIC_'+n.upper(), i)
    pk.table('pics', [pk.add('_pic_'+n, o[0]) for n, o in zip(N, out)]); pk.table('smalls', [pk.add(f'_small_{i}', o[0]) for i, o in enumerate(out[len(N):])]); pk.add('LETTERS', letters()); texts(); return out
if __name__ == '__main__':
    from pack import Pack
    from PIL import Image
    out = build(Pack()); im = Image.fromarray((out[0][1]*255).astype(np.uint8)); im.resize((640, 576), 0).save(sys.argv[1])
