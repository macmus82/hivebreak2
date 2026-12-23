"""How long does each weapon need for each giant? Both marines carry the same one, twice upgraded, and can't be hurt to death; the bot fights as well as it can.
usage: ttk.py giants(0-8) seeds easy|hard [weapons]     prints seconds until the giant is dead, storms
included, and how much health the fight costs"""
import sys, time
from start import *
t0 = time.time(); G = [int(c) for c in sys.argv[1].split(',')]; S = [int(c) for c in sys.argv[2].split(',')]; hard = sys.argv[3] == 'hard'; WP = [int(c) for c in sys.argv[4].split(',')] if len(sys.argv) > 4 else range(12)
N = 'rifle breacher dragon arc longbolt ripsaw swarm frost singularity thresher stickies edge'.split()
for w in WP:
    for who in G:
        r = []; H = {}; Z = 0
        for s in S:
            g = start(who+1, 6, hard=hard, seed=s*7+who, w=(w, w), marks=2, watch=False); b = Bot(g, s, 'good'); k = 0; n = 0
            while not g.get('bo_on') or g.get('b_st') == 0: step(g); k += 1; assert k < 900, 'no giant'
            while g.get('bo_on') and g.get('who') == who and (g.get('bo_hp') or g.get('bo_hp', 1)) and n < 14400:
                for i in (0, 1): g.set('pl', max(6, g.get('pl', i, 'hp')), i, 'hp')
                h = [g.get('pl', i, 'hp') for i in (0, 1)]; g.run(1, b.think()); n += 1; d = sum(max(0, h[i]-g.get('pl', i, 'hp')) for i in (0, 1))
                if d: q = 'storm' if g.rd(0xC460) else g.get('b_st'); H[q] = H.get(q, 0)+d
                Z += 1
            r.append(n/60)
        print(f'{N[w]:12s} giant {who}: '+' '.join(f'{v:4.0f}' for v in r)+f'   mean {sum(r)/len(r):4.0f} s   health lost in a minute {sum(H.values())*3600/Z:4.1f}  in which move {H}', flush=True)
print(round(time.time()-t0), 's')
