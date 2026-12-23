#pragma bank 3
#include "hb.h"
#include "snd.h"
/* The two marines: running, aiming, dodging, tagging, and what each of the twelve weapons does. */
marine pl[2]; u8 cur, lead, combo, combo_t, got_by, sides; helper hp_[2];
static marine M; static u8 mi, k, h, l, d8, x, y, cx, cy;       /* the marine being moved; pads; feet; middle */
static const u8 dpad[16] = { 255,6,2,255, 4,5,3,255, 0,7,1,255, 255,255,255,255 };
static const i16 runx[2][8] = { { 0,-226,-320,-226,0,226,320,226 }, { 0,-272,-384,-272,0,272,384,272 } };
static const i16 runy[2][8] = { { 320,226,0,-226,-320,-226,0,226 }, { 384,272,0,-272,-384,-272,0,272 } };

/*                       rif bre dra arc lon saw swa fro sin thr sti edg */
static const u8 w_gap[N_WPN]  = { 6, 28,  3,  5,  1, 12,  8,  3, 40,  8, 12, 22 };
static const u8 w_heat[N_WPN] = { 9, 44,  6,  5, 60,  8,  0,  6, 40,  5, 26, 40 };
static const u8 w_dmg[N_WPN]  = { 4,  5,  1,  4, 14,  8, 14,  1, 46,  3, 20, 18 };

typedef char mcopy_knows_the_size[sizeof(marine) == 41 ? 1 : -1];      /* src/fast.c */
FN void load(u8 i) { mi = i; mcopy(&M, pl+i); }
FN void store(void) { mcopy(pl+mi, &M); }
#define PXM (((u8 *)&M.x)[1])
#define PYM (((u8 *)&M.y)[1])

/* shots are drawn in 5 pictures and their mirror images */
static const u8 way16[16] = { 0,2,4,6,8,6,4,2,0,2,4,6,8,6,4,2 }, flip16[16] = { 0,0,0,0,0,0x40,0x40,0x40,0x40,0x60,0x60,0x60,0x20,0x20,0x20,0x20 };

FN u8 solid(u8 a, u8 b) {                            /* feet: 10 wide, 5 high */
  u8 t = (b-3) & 0xF0, u = (b+2) & 0xF0, p = (u8)(a-5) >> 4, q = (u8)(a+4) >> 4;
  return (cm[t | p] | cm[t | q] | cm[u | p] | cm[u | q]) & C_WALK;
}
static u8 blk;                                          /* which way was blocked: 1 sideways, 2 up and down */
FN void move(i16 dx, i16 dy) {
  u16 n; u8 a = PXM, b = PYM, c;
  blk = 0;
  if (dx) { n = M.x+dx; c = n >> 8;
    if (!solid(c, b)) M.x = n;
    else { blk = 1; if (!dy) { if (!solid(c, b-7)) M.y -= 200; else if (!solid(c, b+7)) M.y += 200; } } }
  a = PXM;
  if (dy) { n = M.y+dy; c = n >> 8;
    if (!solid(a, c)) M.y = n;
    else { blk |= 2; if (!dx) { if (!solid(a-7, c)) M.x -= 200; else if (!solid(a+7, c)) M.x += 200; } } }
}

static u8 nx;
FN bullet *shoot_b(u8 kind, u8 bx, u8 by, u8 ang, u8 v, u8 t, u8 dmg) {
  u8 i = 0; bullet *b = bu;
  while (i < NB && b->k) { b++; i++; }
  if (i == NB) { if (kind == B_FLAME || kind == B_FROST) return 0; do { nx = (nx+1) & (NB-1); b = bu+nx; } while ((b->k == B_SAW || b->k == B_BALL || b->k == B_ROD) && ++i < 40); }
  b->k = kind; b->x = (u16)bx << 8; b->y = (u16)by << 8; b->vx = mul6(SX(ang), v); b->vy = mul6(SY(ang), v); b->t = t; b->dmg = dmg; b->own = mi; b->hits = 0; b->a = ang & 63; b->last = 255; b->ev = 0; b->tile = 0;
  switch (kind) { case B_TRACE: kind = ((ang+2) >> 2) & 15; b->tile = T_TRACE0+way16[kind]; b->at = 3 | flip16[kind]; break; case B_PELLET: b->tile = T_PELLET; b->at = 3; break; case B_STICK: b->tile = T_BOMB; b->at = 3; break; case B_ROD: b->tile = T_ROD; b->at = 4; break; case B_FLAME: b->tile = T_FLAME0; b->at = 3; break; case B_FROST: b->tile = T_FLAME0; b->at = 4; break; case B_SAW: b->tile = T_SAW; b->at = 4; break; case B_ROCKET: b->tile = T_FLAME0; b->at = 2; break; case B_BALL: b->tile = T_BALL; b->at = 0x14; break; }
  if (b->k > B_FROST) bu_sp = 1;
  if (M.hot && (b->k == B_TRACE || b->k == B_PELLET)) b->at ^= 7;      /* strong shots are blue-white */
  return b;
}

/* ---------------------------------------------------------------- targets */
FN u8 pick(u8 skip) {
  u8 i, b = 255, d, r = 255, vx, vy; alien *e = en;
  if (co) { vx = cx < 80 ? 0 : cx > 176 ? 96 : cx-80; vy = cy < 62 ? 0 : cy > 158 ? 96 : cy-62; } else { vx = camx; vy = camy; }      /* what this marine's player can see: both consoles have to agree */
  for (i = 0; i != NE; i++, e++) {
    if (!er[i] || (e->flags & (F_GHOST | F_HID))) continue;
    if ((u8)(ex[i]-vx) > 164 || (u8)(ey[i]-vy) > 132) continue;
    d = dist8(cx, cy, ex[i], ey[i]); if (e->tag) d = d > 155 ? 254 : d+100; if (i == skip) d = d > 130 ? 254 : d+124;
    if (d < b && see(cx, cy+7, ex[i], ey[i]+4)) { b = d; r = i; }
  }
  return r;
}
FN void turn(u8 want, u8 sp) { u8 d = (want-M.gun) & 63; if (!d) return; if (d < 32) M.gun = (M.gun+(d < sp ? d : sp)) & 63; else { d = 64-d; M.gun = (M.gun-(d < sp ? d : sp)) & 63; } }

/* ---------------------------------------------------------------- lightning and rails: everything on a line */
static u8 wire;                                         /* it is the line between the two marines */
/* is an alien close to the box around the line at all? */
FN u8 close(u8 xa, u8 ya, u8 xb, u8 yb) {
  u8 i, r, v, t; if (xa > xb) { t = xa; xa = xb; xb = t; } if (ya > yb) { t = ya; ya = yb; yb = t; }
  for (i = 0; i != NE; i++) {
    r = er[i]; if (!r) continue;
    v = ex[i]; if (v < xa) { if ((u8)(xa-v) >= r) continue; } else if (v > xb && (u8)(v-xb) >= r) continue;
    v = ey[i]; if (v < ya) { if ((u8)(ya-v) >= r) continue; } else if (v > yb && (u8)(v-yb) >= r) continue;
    return 1;
  }
  return 0;
}
FN u8 line(u8 x0, u8 y0, u8 x1, u8 y1, u8 dmg, u8 how, u8 look) {
  u8 n = dist8(x0, y0, x1, y1), i, c, a = ang_to(x0, y0, x1, y1), hitn = 0, any = close(x0, y0, x1, y1), k = NF; u16 X = (u16)x0 << 8 | 128, Y = (u16)y0 << 8 | 128, seen = 0; i16 dx = (i16)x1-x0, dy = (i16)y1-y0; effect *f = fx, *g = 0;
  if (n > 128) { n = 32; dx <<= 3; dy <<= 3; } else if (n > 64) { n = 16; dx <<= 4; dy <<= 4; } else if (n > 32) { n = 8; dx <<= 5; dy <<= 5; } else { n = 4; dx <<= 6; dy <<= 6; }
  while (n--) {
    X += dx; Y += dy; x0 = X >> 8; y0 = Y >> 8;
    if (any) { i = scan(x0, y0); if (i != 255 && !(seen & (1 << i))) { seen |= 1 << i; alien_hit(i, wire ? dmg : cross(i, mi, dmg), a, how); hitn++; } }
    c = (y0+6) & 0xF0 | x0 >> 4; if ((cm[c] & C_PROP) && dmg > 2) prop_hit(c, dmg);
    if (look && !(n & 1)) {
      while (k && f->k) { f++; k--; }
      if (!k) { fx_new(X_ZAP, x0, y0, look, a); continue; }
      if (g) { f->p = g->p; f->q = g->q; f->m = g->m; f->k = X_ZAP; f->x = x0; f->y = y0; f->t = look; f->a = a; } else { fx_new(X_ZAP, x0, y0, look, a); g = f; }
    }
  }
  return hitn;
}

/* ---------------------------------------------------------------- pulling the trigger */
static u8 gx, gy;                                       /* the muzzle */
FN void muzzle(void) { gx = cx+(SX(M.gun) >> 2)-(SX(M.gun) >> 4); gy = cy+(SY(M.gun) >> 2)-(SY(M.gun) >> 4); }
FN void bang(u8 t) { fx_new(X_MUZ, gx+(SX(M.gun) >> 4), gy+(SY(M.gun) >> 4), t, 0); }
FN u8 mine(u8 kind) { u8 i, n = 0; for (i = 0; i != NB; i++) if (bu[i].k == kind && bu[i].own == mi) n++; return n; }

/* ---------------------------------------------------------------- the reload: the gun ran hot (or its owner wants it now). B on the mark ends it at once */
static u8 tip, tip2;
FN u8 hotter(u8 d) { return M.hot ? d+((u8)(d+1) >> 1) : d; }
FN void jam(void) {
  M.heat = 255; M.jam = RL_JAM; M.rl = M.trig = M.chg = 0; sfx(S_JAM); fx_new(X_STEAM, cx, cy-6, 30, 0);
  if (tip && mi == cur) { tip--; say(Y_RELOAD, 90); }
}
FN void reload(void) {
  u8 i; M.jam--; M.heat = M.jam > 90 ? 255 : (M.jam << 1)+(M.jam >> 1)+(M.jam >> 2); if (!(M.jam & 7)) fx_new(X_STEAM, cx, cy-4, 16, 0);
  if (M.rl & 128) return;
  M.rl++; if (!(h & J_B) || M.rl <= RL_LAG) return;
  i = M.rl-RL_LAG-(rl_at[M.wpn] << 4);                      /* 0 to 15: on the mark; 4 to 11: right in the middle */
  if (i > 15) { M.rl |= 128; M.jam += 40; sfx(S_FUMBLE); return; }
  M.jam = M.heat = M.cool = 0; M.fresh = 6;
  if (i > 3 && i < 12) { M.hot = 180; gain(24); sfx(S_PERFECT); fx_new(X_RING, cx, cy, 14, 0); if (mi == cur) say(Y_PERFECT, 60); } else { gain(8); sfx(S_LOADED); }
}

FN void fire(void) {
  u8 dmg = w_dmg[M.wpn]+(M.wpn == W_LONG ? 0 : (M.mk*w_dmg[M.wpn]+1) >> 2), g = M.gun, i, fr = 0, hand = M.steer == 1; bullet *b;
  if (M.fresh) { M.fresh--; fr = 1; }
  if (hand) dmg += (dmg+1) >> 1; dmg = hotter(dmg);
  muzzle(); M.cool = w_gap[M.wpn];
  switch (M.wpn) {
    case W_RIFLE: b = shoot_b(B_TRACE, gx, gy, g+(M.trig > 40 ? (rnd() & 2)-1 : 0), 96, 34, fr ? dmg+(dmg >> 1)+1 : dmg); b->hits = hand; bang(2); M.kick = 2; sfx(fr ? S_RIFLE2 : S_RIFLE); break;
    case W_BREACH: for (i = 0; i != 6+M.mk; i++) { b = shoot_b(B_PELLET, gx, gy, g+(rnd() & 15)-7, 76+(rnd() & 31), 9+(rnd() & 3), dmg); b->hits = hand; }
      bang(4); M.px = -(SX(g) >> 3); M.py = -(SY(g) >> 3); M.kick = 4; flash(3, 2); quake(3); sfx(S_BREACH); break;
    case W_DRAGON: b = shoot_b(B_FLAME, gx, gy, g+(rnd() & 7)-3, 46, 16+M.mk*2, dmg); if (b) b->hits = 9; if (!(M.trig & 3)) sfx(S_FLAME); break;
    case W_FROST: b = shoot_b(B_FROST, gx, gy, g+(rnd() & 7)-3, 52, 15+M.mk*2, dmg); if (b) b->hits = 9; if (!(M.trig & 3)) sfx(S_FROST); break;
    case W_ARC: for (i = 0, b = bu; i != NB; i++, b++) if (b->k == B_ROD && b->own == mi) { u8 bx = b->x >> 8, by = b->y >> 8; if (dist8(cx, cy, bx, by) > 118) { b->k = 0; fx_new(X_SPARK, bx, by, 6, 0); } else { line(bx, by, cx, cy, dmg+(M.mk), H_ZAP | H_ALL, 4); sfx(S_ZAP); } } break;
    case W_SAW: if (mine(B_SAW) > (M.mk >> 1)) { M.cool = 2; return; } b = shoot_b(B_SAW, gx, gy, g, 60+M.streak*6, 200, dmg+M.streak*2); b->hits = 5; sfx(S_SAW); break;
    case W_SING: for (i = 0, b = bu; i != NB; i++, b++) if (b->k == B_BALL && b->own == mi) { b->t = 1; M.cool = 14; return; }
      b = shoot_b(B_BALL, gx, gy, g, 22, 110, dmg); sfx(S_BALL); bang(3); break;
    case W_THRESH: i = M.trig >> 3; M.cool = i > 6 ? 2 : 8-i; b = shoot_b(B_TRACE, gx, gy, g+(rnd() & 7)-3-(rnd() & 1), 100, 30, dmg); b->hits = hand; bang(1); M.kick = 1; sfx(S_THRESH); break;
    case W_STICK: if (mine(B_STICK) > 5) { M.cool = 2; return; } shoot_b(B_STICK, gx, gy, g, 56, 22, dmg); sfx(S_LOB); break;
    case W_EDGE: M.act = A_DASH; M.t = 0; M.ddir = 128 | g; M.inv = 14; sfx(S_EDGE); break;
  }
  i = w_heat[M.wpn]; if (M.heat > 255-i) jam(); else M.heat += i;
}

FN void rail(void) {                                /* the Longbolt lets go */
  u8 a = M.gun, n = 26, px = 0, py = 0; i16 X, Y; muzzle(); X = (i16)gx << 5; Y = (i16)gy << 5;
  while (n--) { X += SX(a) << 2; Y += SY(a) << 2; px = X >> 5; py = Y >> 5; if (cm[((py+6) & 0xF0) | (px >> 4)] & C_SHOT && !(cm[((py+6) & 0xF0) | (px >> 4)] & C_PROP)) break; }
  line(gx, gy, px, py, hotter(w_dmg[W_LONG]+M.chg+(M.mk*(M.chg >> 2))), M.steer ? H_HAND | H_ALL : H_ALL, 9); fx_new(X_SPARK, px, py, 6, 0);
  M.px = -(SX(a) >> 4); M.py = -(SY(a) >> 4); flash(4, 2); quake(2); sfx(S_RAIL); M.chg = 0; M.cool = 18; M.kick = 5; if (M.heat > 195) jam(); else M.heat += w_heat[W_LONG];
}
FN void swarm(void) { u8 i; for (i = 0; i != NE; i++) if (en[i].tag == mi+1) { bullet *b; en[i].tag = 0; muzzle(); b = shoot_b(B_ROCKET, gx, gy, M.gun+(rnd() & 31)-15, 40, 70, hotter(w_dmg[W_SWARM]+M.mk*3)); if (b) b->last = i; M.cool = 30; } if (M.cool == 30) { sfx(S_ROCKET); bang(3); } }

/* ---------------------------------------------------------------- specials, tagging, being hurt */
FN void special(void) {
  helper *q = hp_+mi;
  if (M.scd) { sfx(S_NO); return; }
  q->on = mi+1; q->own = mi; q->a = 0; muzzle(); q->x = mi == COLE ? cx+(SX(M.gun) >> 2) : x; q->y = mi == COLE ? y+(SY(M.gun) >> 2) : y; q->t = mi == COLE ? 14 : 250; M.scd = 220; sfx(S_PLANT);
}
FN void ring(u8 r, u8 dmg, u8 how) { u8 i; for (i = 0; i != NE; i++) if (er[i] && dist8(cx, cy, ex[i], ey[i]) < r) alien_hit(i, dmg, ang_to(cx, cy, ex[i], ey[i]), how); for (i = 0; i != NS; i++) if (sh[i].k && dist8(cx, cy, sh[i].x >> 8, sh[i].y >> 8) < r) sh[i].k = 0; }
FN void enter(void) { M.act = A_TAG; M.t = 0; M.inv = 60; M.px = M.py = 0; M.a_t = M.steer = M.trig = M.chg = 0; M.jam = 0; M.heat = 0; M.tgt = 255; M.fresh = 8; M.cov = M.still = 0; }
FN void tag(void) {
  marine *o = pl+(mi^1); if (o->hp == 0 || o->act != A_OUT) { sfx(S_NO); return; }
  o->x = M.x; o->y = M.y; o->gun = M.gun; o->in = M.in; M.act = A_OUT; M.t = 0; M.chg = 0; store(); load(mi^1); enter(); if (!co) cur = mi; sfx(S_TAG);
}
void marine_hurt(u8 i, u8 dmg, u8 from) BANKED {
  marine *q = pl+i;
  if (q->inv || q->act == A_DASH || q->act == A_TAG || q->act >= A_DOWN) return;
  q->hp = q->hp > dmg ? q->hp-dmg : 0; q->inv = hard ? 66 : 96; q->px = SX(from) >> 4; q->py = SY(from) >> 4; q->streak = 0; combo = 0; quake(5); flash(6, 5); sfx(S_HURT); stop_t = 4; fx_new(X_GORE, PXH(q), PYH(q)-9, 10, 3); hud_new = 1;
  if (!q->hp) { if (co && i != cur) say(Y_HELP0+i, 250); q->act = A_DOWN; q->t = q->step = 0; q->steer = q->trig = 0; sfx(S_DOWN); }
}

/* ---------------------------------------------------------------- one marine, one step */
FN void dash_start(u8 d) { M.act = A_DASH; M.t = 0; M.ddir = d; M.a_t = 0; M.dcd = 26; M.steer = 0; M.cov = M.still = 0; sfx(mi == COLE ? S_CHARGE : S_PHASE); }
static u8 hand, trig;
FN void aim(void) {
  u8 i;
  hand = M.steer == 1; trig = hand || (k & J_B);

  /* B: the gun finds its own target. Let go and press again: the next one */
  if (M.tgt != 255 && (!er[M.tgt] || (en[M.tgt].flags & (F_GHOST | F_HID)))) M.tgt = 255;
  if (!hand && trig) {
    if ((h & J_B) && !M.jam) { M.last = M.gap < 50 ? M.last : 255; M.tgt = pick(M.last); }
    else if ((M.tgt == 255 && !(tick & 3)) || !((tick+mi) & 31)) { if (M.tgt == 255 || !see(cx, cy+7, ex[M.tgt], ey[M.tgt]+4)) M.tgt = pick(255); }
    if (M.wpn == W_SWARM && !(M.trig & 7) && M.tgt != 255) { u8 n = 0; for (i = 0; i != NE; i++) if (en[i].tag == mi+1) n++; if (n < 3+M.mk*2) { if (!en[M.tgt].tag) { en[M.tgt].tag = mi+1; sfx(S_LOCK); } M.tgt = pick(M.tgt); } }
    if (M.tgt != 255) { turn(ang_to(cx, cy, ex[M.tgt], ey[M.tgt]), M.gap ? 32 : 5); M.last = M.tgt; }      /* the first shot goes to the target already */
    M.gap = 0;
  } else if (M.gap < 200) M.gap++;
}
/* the cutter: B close to an alien. The blade under the barrel holds on to it for a third of a second, plates and all */
u8 cutting;
#define D_CUT 64                                            /* ddir: this dash is the cutter */
FN u8 beside(void) {
  u8 i, b = 255, d, r = 255;
  for (i = 0; i != NE; i++) if (er[i] && !(en[i].flags & (F_GHOST | F_HID)) && (u8)(ex[i]-cx+34) < 68 && (u8)(ey[i]-cy+34) < 68) { d = dist8(cx, cy, ex[i], ey[i]); if (d < er[i]+14 && d < b) { b = d; r = i; } }
  return r;
}
FN void cut_on(u8 v) { M.act = A_DASH; M.t = 0; M.ddir = D_CUT; M.sv = v; M.a_t = M.steer = M.cov = M.still = 0; M.tgt = v; sfx(S_CUT); }
FN void cut_step(void) {
  u8 v = M.sv, a, d = 0; alien *e = en+v;
  M.t++; M.walk = 0;
  if (er[v]) {
    a = ang_to(cx, cy, ex[v], ey[v]); turn(a, 12); muzzle();
    if (dist8(cx, cy, ex[v], ey[v]) > er[v]+7) { move((i16)SX(a) << 2, (i16)SY(a) << 2); cx = PXM; cy = PYM-9; }
    if (!(e->flags & F_BOSS)) { e->stun = 12; et[v] = 0; e->vx = e->vy = 0; }
    if (M.t == 20) d = e->flags & F_BOSS ? 12 : 50; else if (!(M.t & 3)) d = 7+M.mk;
    if (d) { cutting = 1; alien_hit(v, hotter(d), a, H_ALL); cutting = 0; quake(2); fx_new(X_GORE, gx+(SX(a) >> 4), gy+(SY(a) >> 4), 9, e->pal); fx_new(X_SPARK, gx, gy, 5, 0); }
  }
  if (er[v] && M.t < 20) return;
  if (!er[v]) { gain(24); M.heat = 0; M.fresh = 6; fx_new(X_RING, cx, cy, 12, 0); }      /* it is dead: the gun is cool again */
  M.act = A_RUN; M.cool = 8; if (M.inv < 14) M.inv = 14;
}
/* where something low stands right beside the marine */
FN u8 cover(void) { u8 r = 0, w = y & 0xF0, c = x >> 4; if (cm[w | ((u8)(x+9) >> 4)] & (C_COVER | C_PROP)) r = 2; if (cm[w | ((u8)(x-10) >> 4)] & (C_COVER | C_PROP)) r |= 8; if (cm[((y-8) & 0xF0) | c] & (C_COVER | C_PROP)) r |= 1; if (cm[((y+7) & 0xF0) | c] & (C_COVER | C_PROP)) r |= 4; return r; }

/* returns 1 when the shot turned into a lunge */
FN u8 pull(void) {
  u8 i, f;
  if (hand && (h & J_B) && !M.jam && M.heat > 40) { jam(); return 0; }      /* steering by hand B is free: reload when you like */
  if ((h & J_B) && !hand && !M.jam && M.wpn != W_EDGE) { i = beside(); if (i != 255) { cut_on(i); return 1; } }
  if (M.jam) { trig = 0; reload(); }
  if (M.cool) M.cool--;
  if (trig) {
    if (M.trig < 250) M.trig++; M.rest = 0;
    if (M.wpn == W_LONG) { if (M.chg < 46 && !M.cool) { M.chg++; if (M.chg == 46) sfx(S_READY); } }
    else if (M.wpn == W_SWARM) { }
    else if (M.wpn == W_ARC && (h & J_B)) { for (i = 0; i != NB; i++) if (bu[i].k == B_ROD && bu[i].own == mi) bu[i].k = 0; shoot_b(B_ROD, cx, y-6, 0, 0, 255, 0); sfx(S_PLANT); }
    else if (!M.cool && (!hand || M.a_t > 6)) { fire(); if (M.act == A_DASH) return 1; }
  } else {
    if (M.wpn == W_LONG && M.chg > 8 && !M.jam) rail();
    if (M.wpn == W_SWARM && (l & J_B)) swarm();
    if (M.wpn == W_STICK && M.trig) { f = 1; for (i = 0; i != NB; i++) if (bu[i].k == B_STICK && bu[i].own == mi) { bu[i].last = 254; bu[i].t = f; f += 4; } }
    M.trig = 0; M.chg = 0; if (M.rest < 60) { M.rest++; if (M.rest == 16 && !M.jam) M.fresh = 6; }
    if (M.heat > 3 && !M.jam) M.heat -= 4; else if (!M.jam) M.heat = 0;
  }
  return 0;
}
FN void dashing(void) {
  u8 i; if (M.ddir & D_CUT) { cut_step(); return; }
    i8 sx, sy; u8 a = M.ddir & 128 ? M.ddir & 63 : M.ddir << 3, len = M.ddir & 128 ? 12 : mi == COLE ? 13 : 15; M.t++;
    sx = SX(a); sy = SY(a); i = M.ddir & 128 ? 14 : mi == COLE ? 11 : 13; move((i16)sx*i, (i16)sy*i); x = PXM; y = PYM; cx = x; cy = y-9;
    for (i = 0; i != NE; i++) if (er[i] && (u8)(ex[i]-cx+17) < 34 && (u8)(ey[i]-cy+17) < 34) {
      alien *e = en+i;
      if (e->cold > 90) alien_hit(i, 60, a, H_SHATTER | H_ALL);
      else if (M.ddir & 128) { if (e->tag != 200+(M.t >> 3)) { e->tag = 200+(M.t >> 3); alien_hit(i, hotter(w_dmg[W_EDGE]+M.mk*4), a, H_ALL); } }
      else if (mi == COLE && !e->stun) alien_hit(i, 9, a, H_PUSH | H_ALL);
    }
    if (M.t < 9 && (M.t & 1)) { shot *s = sh; u8 u, v; for (i = NS; i; i--, s++) if (s->k && !(s->k & 4)) {      /* shots on the way: the edge cuts them, Cole knocks them back, Mara feeds on them. All time slows down */
      u = ((u8 *)&s->x)[1]; v = ((u8 *)&s->y)[1]; if ((u8)(u-cx+11) > 21 || (u8)(v-cy+11) > 21) continue;
      if (M.t < 5 && !slow_t && !(M.ddir & 128)) { slow_t = 70; sfx(S_SLOW); }
      if (s->k == SH_FIRE) continue;
      if (M.ddir & 128) { s->k = 0; gain(2); }
      else if (mi == COLE) { u8 j = pick(255); bullet *b; s->k = 0; b = shoot_b(B_TRACE, u, v, j == 255 ? a : ang_to(u, v, ex[j], ey[j]), 100, 34, 9); b->hits = 1; gain(4); fx_new(X_SPARK, u, v, 5, 0); sfx(S_CLINK); }
      else if (!(s->k & 8)) { s->k |= 8; near_t = 60; gain(8); fx_new(X_ZAP, u, v, 5, a); sfx(S_GRAZE); } } }
    if (!(M.t & 3)) fx_new(X_SMOKE, x, y-4, 10, 0);
    if (M.t > len || (blk && M.t > 4)) { M.act = A_RUN; M.inv = M.inv < 8 ? 8 : M.inv; for (i = 0; i != NE; i++) if (en[i].tag >= 200) en[i].tag = 0; }
    M.run = ((a+4) >> 3) & 7; M.walk = 1; M.step += 5; if (M.step >= 96) M.step -= 96;
}
FN void marine_step(void) {
  u8 mv, f; i16 vx = 0, vy = 0;
  k = pad[M.in]; h = hit[M.in]; l = let[M.in]; x = PXM; y = PYM; cx = x; cy = y-9;
  if (M.hot) { M.hot--; if (!(M.hot & 15) && M.act == A_RUN) fx_new(X_SPARK, cx+(SX(M.gun) >> 3), cy+(SY(M.gun) >> 3), 6, 0); } if (M.inv) M.inv--; if (M.scd && !(tick & 3)) M.scd--; if (M.dcd) M.dcd--; if (M.kick) M.kick--;
  if (M.act == A_OUT) return;
  if (M.act == A_DOWN && co) {                                                      /* the partner can lift the fallen one: stay close for a second and a half */
    marine *o = pl+(mi^1); if (M.t < 90) M.t++;
    if (o->act < A_DOWN && M.t > 30 && dist8(x, y, PXH(o), PYH(o)) < 20) { if (!(++M.step & 15)) { fx_new(X_RING, x, y-4, 14, 0); sfx(S_TYPE); } if (M.step == 90) { M.hp = 2; hud_new = 1; enter(); M.wpn = pl[mi].wpn; sfx(S_VITALS); } }
    else if (M.step) M.step--;
    return;
  }
  if (M.act == A_DOWN) { if (M.t < 90) M.t++; if (!co && M.t == 50 && pl[mi^1].hp) { marine *o = pl+(mi^1); o->x = M.x; o->y = M.y; o->gun = M.gun; o->in = M.in; M.act = A_OUT; store(); load(mi^1); cur = mi; enter(); sfx(S_TAG); } return; }
  d8 = dpad[k & 15];
  if (M.px | M.py) { move((i16)M.px << 7, (i16)M.py << 7); M.px -= M.px >> 2; M.py -= M.py >> 2; if (M.px > 0 && M.px < 4) M.px--; if (M.py > 0 && M.py < 4) M.py--; }
  if (M.act == A_TAG) {
    M.t++; if (M.t == 12) { quake(6); fx_new(X_RING, x, y-6, 14, 0); if (mi == COLE) { ring(46, 14, H_PUSH | H_ALL); flash(3, 3); sfx(S_SLAM); } else { ring(54, 3, H_ZAP | H_ALL); flash(4, 3); sfx(S_ZAP); } }
    if (M.t < 20) return; M.act = A_RUN;
  }
  if (M.act == A_DASH) { dashing(); return; }
  if (h & J_SELECT) {                                        /* with a full charge it also calls the skyfire, if there is anything to burn */
    mv = 0; if (charge == CH_FULL && !sky_t && (en_n || bo_on)) { strike(x, y); mv = 1; if (M.inv < 40) M.inv = 40; }
    if (!co && !(mv && (pl[mi^1].hp == 0 || pl[mi^1].act != A_OUT))) { tag(); return; }
  }

  /* A: a tap dodges (running) or uses the special (standing). Held with the D-pad turned: the gun follows the D-pad
     while the legs keep going the way they went */
  mv = d8;
  if (h & J_A) { M.a_t = 1; M.a_dir = d8; }
  if (M.a_t) {
    if (M.a_t < 200) M.a_t++;
    if (M.steer != 1) {
      if (d8 != 255 && d8 != M.a_dir && (k & J_A) && (M.a_dir == 255 || M.a_t > 11 || ((u8)(d8-M.a_dir) & 7) > 1 && ((u8)(d8-M.a_dir) & 7) < 7)) { M.steer = 1; M.tgt = 255; }
      else if (!(k & J_A) || (M.a_t > 11 && M.a_dir != 255)) { if (M.a_dir == 255) { if (M.a_t < 20) special(); M.a_t = 0; } else if (M.dcd) M.a_t = 0; else { dash_start(M.a_dir); return; } }
      else mv = M.a_dir;
    }
    if (M.steer == 1) { if (k & J_A) { mv = M.a_dir; if (d8 != 255) turn(d8 << 3, 3); } else { M.steer = 0; M.a_t = 0; if (M.wpn == W_LONG && M.chg > 8) rail(); } }
  }
  aim(); if (pull()) return;
  if (mv != 255) {
    vx = runx[mi][mv]; vy = runy[mi][mv]; f = cm[(y & 0xF0) | (x >> 4)];
    if ((f & C_SLOW) || (M.wpn == W_LONG && M.chg > 4) || (M.wpn == W_THRESH && M.trig > 30)) { vx = vx/2; vy = vy/2; M.step += 3; } else M.step += 6;
    if (M.step >= 96) M.step -= 96;
    move(vx, vy); M.run = mv; M.walk = 1;
    if (M.gap > 9 && M.steer != 1) turn(mv << 3, 4);          /* not firing: the whole marine looks where they run */
    if (blk && solid(PXM, PYM)) { M.x += PXM < 128 ? 256 : -256; M.y += PYM < 112 ? 256 : -256; }      /* caught in something solid: out, to the middle */
    M.still = M.cov = 0;
  } else {                                                  /* standing: something low nearby is cover after a moment */
    M.walk = 0; M.step = 0; if (M.still < 200) M.still++; if (M.still == 5) { M.cov = cover(); if (M.cov) { sfx(S_DUCK); if (tip2 && mi == cur) { tip2--; say(Y_COVER, 60); } } }
  }
  if ((cm[(y & 0xF0) | (x >> 4)] & C_BAD) && !M.inv) { store(); marine_hurt(mi, 1, ((M.run << 3)+32) & 63); load(mi); }
}

/* ---------------------------------------------------------------- shield and sentry */
FN void helpers(void) {
  u8 i, j; helper *q = hp_; shot *s;
  for (i = 0; i != 2; i++, q++) {
    if (!q->on) continue;
    q->a++;
    if (q->on == 1) {
      for (j = 0, s = sh; j != NS; j++, s++) if (s->k && !(s->k & 4) && (u8)((s->x >> 8)-q->x+12) < 24 && (u8)((s->y >> 8)-q->y+18) < 24) { s->k = 0; fx_new(X_SPARK, s->x >> 8, s->y >> 8, 5, 0); sfx(S_CLINK); if (!--q->t) { q->on = 0; fx_new(X_BIT, q->x, q->y-6, 10, 0); } }
      if (q->a == 0 && --q->t == 0) q->on = 0;
    } else {
      if (!(q->a & 7)) { if (!--q->t || q->t < 180) { q->on = 0; fx_new(X_BIT, q->x, q->y-6, 10, 0); continue; } }
      if (!(q->a & (hp_[0].on ? 7 : 15))) { mi = i; cx = q->x; cy = q->y-6; j = pl[i].tgt; if (j == 255 || !er[j]) j = pick(255); if (j != 255) { shoot_b(B_TRACE, cx, cy, ang_to(cx, cy, ex[j], ey[j]), 96, 34, 4); sfx(S_RIFLE); } }
    }
  }
}

void marines_init(void) BANKED {
  u8 i; marine *m = pl; memset(pl, 0, sizeof pl); memset(bu, 0, sizeof bu); memset(hp_, 0, sizeof hp_); combo = combo_t = 0; tip = tip2 = 3; charge = nx = 0; mshown[0] = mshown[1] = 9999;
  for (i = 0; i != 2; i++, m++) { m->hpmax = m->hp = i == COLE ? 6 : 4; m->act = A_OUT; m->in = i; m->tgt = m->last = 255; m->gun = 32; m->run = 4; m->wpn = i == COLE ? W_RIFLE : W_FROST; m->fresh = 6; }
}
void marines_step(void) BANKED {
  u8 i, was = cur;
  if (combo_t && !--combo_t) { combo = 0; hud_new = 1; }
  if (co) for (i = 0; i != 2; i++) { load(i); marine_step(); store(); }
  else {
    marine *o = pl+(was^1); load(was); marine_step(); store();
    if (cur == was && o->act == A_OUT && o->hp && o->hp < o->hpmax && ++o->t == 0 && ++o->step > 4) { o->step = 0; o->hp++; hud_new = 1; }      /* the one who rests heals slowly */
  }
  lead = co ? 0 : cur; helpers();
  if (co) {                                                     /* the live wire: not too near and not too far from each other */
    cross_age(); if (!(tick & 7) && pl[0].act < A_DOWN && pl[1].act < A_DOWN) { u8 ax = PXH(pl), ay = PYH(pl)-7, bx = PXH(pl+1), by = PYH(pl+1)-7, d = dist8(ax, ay, bx, by); if (d > 28 && d < 84 && see(ax, ay+7, bx, by+7)) { wire = 1; line(ax, ay, bx, by, 3, H_ZAP | H_ALL, 5); wire = 0; } }
  }
}
