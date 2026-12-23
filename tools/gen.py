"""Makes everything that is not code."""
import numpy as np, os, sys
from pack import Pack, GEN
import gen_marines, gen_rooms, gen_aliens, fxsheet, marines, aliens, gen_ui, boom, beam, gen_sound, gen_bosses, gen_story
def w555(c): c = [min(31, max(0, round(v*31/255))) for v in c]; return c[0] | c[1] << 5 | c[2] << 10
def main():
    pk = Pack(); gen_rooms.build(pk); gen_bosses.build(pk); gen_marines.build(pk); gen_aliens.build(pk); fxsheet.build(pk); gen_ui.build(pk); boom.build(pk); beam.build(pk); gen_story.build(pk); gen_sound.build(pk)
    P = [marines.PAL['cole'], marines.PAL['mara'], marines.PAL['over'], fxsheet.OBPAL[3], fxsheet.OBPAL[4]]
    pk.tabs.append('const u16 obj_pal[20] = {'+','.join(str(w555(c)) for p in P for c in [(0, 0, 0)]+list(p))+'};'); pk.head.append('extern const u16 obj_pal[20];')
    pk.tabs.append(f'const u16 alien_pal[{len(aliens.COL)}][4] = {{'+','.join('{'+','.join(str(w555(c)) for c in [(0, 0, 0)]+list(p))+'}' for p in aliens.COL.values())+'};'); pk.head.append(f'extern const u16 alien_pal[{len(aliens.COL)}][4];')
    for i, k in enumerate(aliens.COL): pk.define('AP_'+k.upper(), i)
    pk.write()
if __name__ == '__main__': main()
