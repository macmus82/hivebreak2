#pragma bank 12
#include "hb.h"
#include "snd.h"
/* What flies at the marines, and what they get for daring it: near misses, gold, skyfire, storms, captains. */
u8 charge, gold_n, sky_t, sky_x, sky_y, sh_i, near_t, capt, capt_w; static u8 sky_i, capt_t, full;      /* full: no room for another shot in this step */
storm_t __at(0xC460) sto;
#define SXH(s) (((u8 *)&(s)->x)[1])
#define SYH(s) (((u8 *)&(s)->y)[1])
#define NEAR(a, b, r) ((u8)((a)-(b)+(r)) < (u8)((r) << 1))

void shoot(u8 k, u8 sx, u8 sy, u8 ang, u8 v) BANKED {
  u8 i; shot *s; if (full) return;
  for (i = NS; i; i--) {
    if (++sh_i == NS) sh_i = 0; s = sh+sh_i;
    if (!s->k) { s->k = k; s->x = (u16)sx << 8; s->y = (u16)sy << 8; s->vx = mul6(SX(ang), v); s->vy = mul6(SY(ang), v); s->t = 200; return; }
  }
  full = 1;
}
/* the shots round a point turn into gold; r 255: every one there is */
void gold(u8 x, u8 y, u8 r) BANKED {
  u8 i; shot *s = sh;
  for (i = NS; i; i--, s++) {
    if (!s->k || (s->k & 4)) continue;
    if (s->k == SH_FIRE) { if (r == 255) s->k = 0; continue; }
    if (r != 255 && !(NEAR(SXH(s), x, r) && NEAR(SYH(s), y, r))) continue;
    s->k = SH_GOLD; s->t = 140; s->vx /= 4; s->vy /= 4; gold_n = 142;
  }
}
FN void gold_step(void) {
  u8 i = tick & 7, a, b, c, d, c0, d0; shot *s = sh+i; marine *q;
  gold_n--; q = pl+lead; c0 = PXH(q); d0 = PYH(q)-8;
  for (; i < NS; i += 8, s += 8) if ((s->k & 4) && s->t < 128) {
    a = SXH(s); b = SYH(s); c = c0; d = d0;
    if (co) { q = pl+lead; if (pl[0].act >= A_DOWN || (pl[1].act < A_DOWN && dist8(a, b, PXH(pl+1), PYH(pl+1)) < dist8(a, b, PXH(pl), PYH(pl)))) q = pl+1; c = PXH(q); d = PYH(q)-8; }
    if (NEAR(a, c, 12) && NEAR(b, d, 12)) { s->k = 0; gain(2); if (!(tick & 8)) sfx(S_GOLD); continue; }
    if (c > a) { c -= a; s->vx = c > 55 ? 110 : c << 1; } else { c = a-c; s->vx = c > 55 ? -110 : -(i8)(c << 1); }
    if (d > b) { d -= b; s->vy = d > 55 ? 110 : d << 1; } else { d = b-d; s->vy = d > 55 ? -110 : -(i8)(d << 1); }
  }
}

/* behind something low: does it stop a shot that flies like this? */
FN u8 covered(marine *q, shot *s) {
  u8 c = q->cov, a, b; if (!c || q->trig) return 0;
  a = ABS(s->vx); b = ABS(s->vy);
  if ((a << 1) >= b && (c & (s->vx < 0 ? 2 : 8))) return 1;
  return (b << 1) >= a && (c & (s->vy < 0 ? 4 : 1));
}
void shots_step(void) BANKED {
  u8 i, j, a, b, k; shot *s = sh; marine *q = pl;
  for (i = 0; i != 2; i++, q++) { box[i << 1] = PXH(q); box[(i << 1)+1] = q->act == A_RUN && !q->inv ? PYH(q)-8 : 240; }
  if (near_t) near_t--; if (gold_n) gold_step(); full = 0;
  shots_fly();
  for (i = 0; i != sh_ev; i++) {
    a = shl[i]; s = (shot *)(((u16)(a & 1 ? 0xC5 : 0xC4) << 8) | (a & 0xF8)); k = s->k;
    a = SXH(s); b = SYH(s); s->k = k & 15;
    if (k & 0x80) { s->k = 0; if (k & 2 || !((u8)(u16)s & 8)) fx_new(X_SPARK, a, b, 5, 1); }
    else if (k & 0x60) {
      j = k & 0x40 ? 0 : 1; q = pl+j; s->k = 0;
      if (covered(q, s)) { fx_new(X_SPARK, a, b, 5, 0); sfx(S_CLINK); gain(2); } else marine_hurt(j, 1, ang_to(a, b, PXH(q), PYH(q)-8));
    }
    else { near_t = 60; gain(4); fx_new(X_SPARK, a, b, 4, 0); sfx(S_GRAZE); }      /* it came near for the first time */
  }
}

/* ---------------------------------------------------------------- skyfire: a beam from orbit goes from alien to alien */
void strike(u8 x, u8 y) BANKED {
  charge = 0; sky_t = 140; sky_x = x; sky_y = y > 50 ? y-34 : 16; sky_i = 255; gold(0, 0, 255); flash(4, 10); quake(14); sfx(S_SKY); say(Y_SKYFIRE, 80);
}
FN void sky_step(void) {
  u8 i, d, b;
  sky_t--; if (sky_t > 126) return;                          /* it takes a moment to come down */
  if (sky_i == 255 || !er[sky_i] || !(sky_t & 31)) for (sky_i = 255, b = 255, i = 0; i != NE; i++) if (er[i] && !(en[i].flags & F_GHOST)) { d = dist8(sky_x, sky_y, ex[i], ey[i]); if (d < b) { b = d; sky_i = i; } }
  if (sky_i != 255) { d = ex[sky_i]; if (sky_x+3 < d) sky_x += 3; else if (sky_x > d+3) sky_x -= 3; d = ey[sky_i]; if (sky_y+3 < d) sky_y += 3; else if (sky_y > d+3) sky_y -= 3; }
  else if (sky_t > 24 && !spawn_n) sky_t = 24;
  if (sky_t < 12) return;
  switch (sky_t & 7) {                                       /* one thing at a time; 0 to 3 are for the aliens */
    case 4: gold(sky_x, sky_y, 44); break;
    case 5: splat(sky_x, sky_y+4); break;
    case 7: sfx(S_BEAM); quake(3); fx_new(X_SPARK, sky_x+(vrnd() & 31)-16, sky_y+(vrnd() & 15)-8, 8, 0);
  }
  if ((i = sky_t & 7) < 4) for (i <<= 2, b = i+4; i != b; i++) if (er[i] && NEAR(ex[i], sky_x, er[i]+16) && NEAR(ey[i], sky_y, er[i]+16)) alien_hit(i, 12, ang_to(sky_x, sky_y, ex[i], ey[i]), H_BLAST | H_ALL);
}

/* ---------------------------------------------------------------- storms: two layers of volleys, each turning in its own way */
typedef struct { u8 every, n, arc; i8 spin, curl; u8 v, how; } layer_t;      /* steps between volleys, shots in one and how wide they lie (64: all round), what the angle gains, and what that gains; speed; L_ */
#define L_BLUE 1
#define L_AIM 2                                             /* the angle is measured from the prey */
#define L_SWAY 4                                            /* turns back every 16 volleys */
#define L_STEP 8                                            /* volleys at four speeds: they overtake each other */
#define L_ORB 16                                            /* the place it comes from goes round */
#define L_TOP 32                                            /* a row from the top with a hole that wanders */
#define L_HOLE 64                                           /* a ring with a hole near the prey */
static const layer_t sl[NSTORM][2] = {
  { { 11, 4, 64, 3, 0, 20, 0 }, { 0 } },                                                          /* the Harrower: a wheel */
  { { 15, 3, 64, 4, 0, 20, 0 }, { 15, 3, 64, -5, 0, 24, L_BLUE } },                                /* two wheels against each other */
  { { 34, 9, 0, 1, 0, 18, L_TOP }, { 0 } },                                                       /* the Undertow: rows with a hole */
  { { 40, 9, 0, 2, 0, 18, L_TOP }, { 34, 3, 10, 0, 0, 24, L_BLUE | L_AIM } },
  { { 9, 2, 14, 3, 0, 30, L_AIM | L_SWAY }, { 0 } },                                              /* the Chaser: streams that sweep past you */
  { { 11, 2, 16, 3, 0, 30, L_AIM | L_SWAY }, { 44, 10, 64, 3, 0, 18, L_BLUE } },
  { { 30, 11, 64, 3, 0, 19, 0 }, { 0 } },                                                         /* the Matron: rings, each turned a little */
  { { 36, 10, 64, 3, 0, 18, 0 }, { 30, 3, 16, 0, 0, 30, L_BLUE | L_AIM } },
  { { 13, 5, 64, 1, 1, 18, L_SWAY }, { 0 } },                                                     /* the Bloom: petals that curl over */
  { { 17, 4, 64, 2, 1, 18, L_SWAY }, { 17, 3, 64, -3, 0, 22, L_BLUE } },
  { { 14, 5, 64, 5, 0, 16, L_STEP }, { 0 } },                                                     /* the Smelter: four speeds */
  { { 18, 5, 64, 5, 0, 16, L_STEP }, { 26, 3, 20, 0, 0, 28, L_BLUE | L_AIM } },
  { { 5, 1, 0, 2, 0, 38, L_AIM | L_SWAY }, { 40, 8, 64, 3, 0, 20, L_BLUE } },                      /* Hale: a gun that sweeps, and rings */
  { { 6, 1, 0, 3, 0, 38, L_AIM | L_SWAY }, { 36, 9, 64, 5, 0, 20, L_BLUE | L_HOLE } },
  { { 10, 3, 64, 3, 0, 20, L_ORB }, { 0 } },                                                      /* the Climber: threads from a point that circles */
  { { 14, 3, 64, 3, 0, 20, L_ORB }, { 14, 3, 64, -3, 0, 20, L_ORB | L_BLUE } },
  { { 34, 14, 64, 0, 0, 20, L_HOLE }, { 0 } },                                                    /* the Caller: rings with a way through */
  { { 38, 13, 64, 0, 0, 20, L_HOLE }, { 24, 2, 8, 0, 0, 30, L_BLUE | L_AIM } },
  { { 12, 4, 64, 2, 1, 20, L_SWAY }, { 40, 8, 64, 4, 0, 24, L_BLUE } },                            /* the Voice: all of it */
  { { 15, 3, 64, 3, 1, 20, L_SWAY | L_ORB }, { 15, 3, 64, -4, 0, 24, L_BLUE | L_STEP } },
  /* the captains, one for each area */
  { { 14, 4, 64, 5, 0, 20, 0 }, { 0 } }, { { 26, 8, 64, 3, 0, 20, L_BLUE }, { 0 } }, { { 9, 2, 20, 3, 0, 30, L_AIM | L_SWAY }, { 0 } }, { { 30, 10, 64, 3, 0, 18, 0 }, { 0 } }, { { 15, 5, 64, 1, 1, 18, L_SWAY }, { 0 } },
  { { 16, 5, 64, 5, 0, 16, L_STEP }, { 0 } }, { { 7, 1, 0, 3, 0, 36, L_AIM | L_SWAY }, { 50, 8, 64, 3, 0, 20, L_BLUE } }, { { 12, 3, 64, 4, 0, 22, L_ORB }, { 0 } }, { { 30, 12, 64, 0, 0, 20, L_HOLE }, { 0 } },
};
void storm_begin(u8 n, u16 t) BANKED { sto.on = n+1; sto.left = t; memset(sto.l, 0, sizeof sto.l); sto.l[0].a = rnd() & 63; sto.l[1].a = rnd() & 63; sto.l[1].c = 20; }
void storm_run(u8 x, u8 y) BANKED {
  const layer_t *q = sl[sto.on-1]; u8 i, j, n, a, v, k, ox, oy, h; u16 p, d; marine *m;
  if (sto.left) sto.left--; m = pl+lead; if (co && (pl[0].act >= A_DOWN || (pl[1].act < A_DOWN && dist8(x, y, PXH(pl+1), PYH(pl+1)) < dist8(x, y, PXH(pl), PYH(pl))))) m = pl+1;
  for (j = 0; j != 2; j++, q++) {
    if (!q->every) continue;
    if (sto.l[j].c) { sto.l[j].c--; continue; }
    v = q->every; if (hard) v -= v >> 2; sto.l[j].c = v-1; if (sto.left && sto.left < 40) continue;      /* it dies down before it ends */
    k = q->how & L_BLUE ? SH_BLUE : SH_DROP; a = sto.l[j].a; h = sto.l[j].n++; v = q->v; if (q->how & L_STEP) v += (h & 3) << 2; ox = x; oy = y;
    if (q->how & L_TOP) {
      n = (h*3+(a & 7)) & 7; for (i = 0, ox = h & 1 ? 20 : 30; i != 9; i++, ox += 24) if (i != n && i != n+1) shoot(k, ox, 34, 0, v);
      sfx(S_SPIT); continue;
    }
    if (q->how & L_ORB) { i = h << 2; ox += SX(i) >> 1; oy += (SY(i) >> 2)+6; }
    if (q->how & (L_AIM | L_HOLE)) { i = ang_to(ox, oy, PXH(m), PYH(m)-8); a += i; }
    n = q->n;
    if (q->how & L_HOLE) { a = i+(h & 1 ? 5 : -5)+4; d = (u16)56*256/(n-1); p = (u16)a << 8; }
    else if (q->arc == 64) { d = 16384/n; p = (u16)a << 8; }
    else { d = n > 1 ? ((u16)q->arc << 8)/(n-1) : 0; p = (u16)(u8)(a-(q->arc >> 1)) << 8; }
    while (n) { shoot(k, ox, oy, p >> 8, v); p += d; n--; }
    if (!(h & 3) || q->every > 20) sfx(q->every > 20 ? S_BALL : S_SPIT);
    i = sto.l[j].s; if ((q->how & L_SWAY) && (h & 16)) sto.l[j].a = (sto.l[j].a-q->spin-i) & 63; else sto.l[j].a = (sto.l[j].a+q->spin+i) & 63; if (q->curl && !(h & 1)) sto.l[j].s = (i+q->curl) & 7;
  }
}

/* ---------------------------------------------------------------- a captain leads the last wave of the strong ones: four lives, and a storm of its own */
static const u8 ck[9] = { K_SPITTER, K_SNAPPER, K_LEAPER, K_HUSK, K_BLOOMER, K_SLAG, K_SHIELDER, K_BRUTE, K_PRIEST };
u8 captain_kind(void) BANKED { return ck[area-1]; }
void captain_new(u8 i) BANKED { alien *a = en+i; capt = i; capt_t = 150; a->hp <<= 2; if (a->kind == K_BRUTE || a->kind == K_BLOOMER) a->hp >>= 1; say(Y_CAPTAIN, 120); sfx(S_HUGE); quake(10); }
void captain_dead(u8 x, u8 y) BANKED {
  u8 i, n = 0; item *q = it; capt = 255; sto.on = 0; gold(0, 0, 255); slow_t = 50; flash(3, 8); quake(16); sfx(S_BIGBOOM); fx_new(X_BOOM, x, y, 0, 0); cores += 3;
  for (i = 0; i != NP-1 && n != 2; i++, q++) if (!q->k) { q->k = I_MED; q->x = x+(n ? 8 : -8); q->y = y+5; q->t = 255; q->a = 0; n++; }
}
FN void captain_step(void) {
  u8 i = capt; alien *a = en+i;
  if (!er[i] || a->stun || a->cold > 90) return;
  capt_t++;
  if (capt_t == 226) { fx_new(X_RING, ex[i], ey[i], 14, 0); sfx(S_WARN); }
  if (!capt_t) storm_begin(20+area-1, 0);
  if (capt_t < 130 && sto.on) storm_run(ex[i], ey[i]);
}

void storm_step(void) BANKED { if (sky_t) sky_step(); if (capt != 255) captain_step(); }
void storm_clear(void) BANKED { sto.on = sky_t = gold_n = near_t = capt_w = full = 0; capt = 255; sh_i = 0; memset(sh, 0, sizeof(shot)*NS); }
