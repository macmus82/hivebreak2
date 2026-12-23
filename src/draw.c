#pragma bank 6
#include "hb.h"
#include "snd.h"
/* Puts everything on the screen: who is where, which picture they need, and the status bar. */
effect fx[NF]; item it[NP];
u8 mlist[2][24]; u16 mshown[2];
FN void marine_show(u8 i) {
  marine *m = pl+i; u8 sx = PXH(m)-shx, sy = PYH(m)-shy, a = ((m->gun+2) >> 2) & 15; u16 f, src; u8 b;
  if (m->act == A_OUT) return;
  if (m->act == A_DOWN) f = m->t > 23 ? 787 : 784+(m->t >> 3);
  else if (m->cov && !m->trig && m->act == A_RUN) f = 788+a;                                  /* ducked */
  else f = m->walk || (m->act == A_DASH && m->ddir != 64) ? 16+(((u16)m->run*6+(m->step >> 4)) << 4)+a : a;
  if (f != mshown[i] && vq_left > 17) {
    b = (i ? B_MAR_MARA : B_MAR_COLE)+(u8)(f >> 6); src = 0x4000+((f & 63) << 8);
    copy_far(b, (u8 *)src, mlist[i], 24); vq(b, src+32, i ? 0x8100 : 0x8000, mlist[i][0] << 1); mshown[i] = f;
  }
  if (m->act == A_TAG && m->t < 12) sy -= (12-m->t) << 3;
  if ((m->inv & 2) && m->act < A_TAG) { if (m->act != A_DASH || i == MARA) return; }
  if (m->kick) { sx -= SX(m->gun) >> 5; sy -= SY(m->gun) >> 5; }
  fd_p = mlist[i]; fd_t = i ? 16 : 0; fd_a = 0; fig_draw(sy, sx);
}

FN void pair(u8 y, u8 x, u8 t, u8 a) { spr(y, x, t, a); spr(y, x+8, t+2, a); }
FN void twin(u8 y, u8 x, u8 t, u8 a) { spr(y, x, t, a); spr(y, x+8, t, a | 0x20); }
static u8 boom_c[2] = { 255, 255 };

FN void bullets_show(void) {                              /* the ones that change shape: a quarter of them each frame. 0x10: wide */
  u8 i = tick & 3; bullet *b = bu+i;
  for (; i < NB; i += 4, b += 4) switch (b->k) {
    case B_FLAME: b->tile = b->t > 11 ? T_FLAME0 : b->t > 7 ? T_FLAME1 : b->t > 3 ? T_FLAME2 : T_FLAME3; b->at = b->t > 7 ? 3 : 0x13; break;
    case B_FROST: b->tile = b->t > 8 ? T_FLAME0 : T_FLAME1; b->at = 4; break;
    case B_SAW: b->at ^= 0x60; break;
    case B_BALL: b->tile = tick & 4 ? T_BALL : T_RING; break;
    case B_PATCH: b->tile = b->t & 4 ? T_FLAME1 : T_FLAME0; b->at = b->t & 16 ? 0x23 : 3; break;
  }
}
FN void fx_show(void) {                                   /* big blasts: their pictures come from the cartridge */
  u8 i, x, y, c, r, k; effect *f = fx;
  for (i = 0; i != NF; i++, f++) {
    if (f->k != X_BOOM) continue;
    x = f->x-shx+4; y = f->y-shy+8; c = f->t >> 2;
    if (c == 8) { if (f->a > 1) boom_c[f->a-2] = 255; f->k = 0; big_n--; continue; }
    if (!f->t) { f->a = boom_c[0] == 255 ? 2 : boom_c[1] == 255 ? 3 : 1; if (f->a > 1) boom_c[f->a-2] = 32+(f->a << 3); }
    if (f->a == 1) { if (f->t < 14) pair(y, x-4, f->t < 7 ? T_FLAME2 : T_FLAME3, 3); f->t++; continue; }
    if (!(f->t & 3)) { if (vq_left < 19) continue; vq(ART(BOOM)+((u16)c << 8), 0x8001+((u16)boom_c[f->a-2] << 5), 16); }
    f->t++; if (x > 188 || y > 176) continue;
    c = boom_c[f->a-2] << 1; x -= 12; y -= 8; for (r = 0; r != 2; r++) { for (k = 0; k != 4; k++) { spr(y, x, c, 11); x += 8; c += 2; } x -= 32; y += 16; }
  }
}
static u8 sky_up;                                            /* the beam has the place of a big blast: 0 not there, 1 its pictures are on the way, 2 it can be shown */
void boom_reset(void) BANKED { boom_c[0] = boom_c[1] = 255; sky_up = 0; }
/* skyfire: a column from the top of the screen to where it burns */
FN void sky_show(void) {
  u8 x, y, t, a, i;
  if (!sky_up) { if (boom_c[1] != 255 || vq_left < 19) return; boom_c[1] = 56; vq(ART(BEAM), 0x8001+((u16)56 << 5), 16); sky_up = 1; return; }
  sky_up = 2; x = sky_x-shx; y = sky_y-shy+16; if (x > 200 || (y > 176 && y < 236)) { if (y < 200 || x > 200) return; }
  t = 112+(tick & 4); a = tick & 2 ? 0x2C : 12; if (y > 236) y = 0;
  if (sky_t > 126) { i = (140-sky_t) << 1; if (y > i+16) y -= (140-sky_t) << 3 < y ? 0 : 0; }
  if (sky_t < 12 && (tick & 2)) return;
  if (sky_t < 127) { spr(y-8, x-8, 120, 12); spr(y-8, x, 122, 12); spr(y-8, x+8, 124, 12); spr(y-8, x+16, 126, 12); if (y < 16) return; y -= 16; }
  while (1) { if (a & 0x20) { spr(y, x+8, t, a); spr(y, x, t+2, a); } else { spr(y, x, t, a); spr(y, x+8, t+2, a); } if (y < 16) break; y -= 16; }
}
static const u8 it_t[9] = { 0, T_MED, T_CORE, T_CRATE, T_LOG, T_HEART, T_MED, T_CORE, T_SKULL }, it_a[9] = { 0, 3, 4, 3, 4, 3, 3, 4, 3 };
FN void items_show(void) { u8 i, x, y; item *q = it; for (i = 0; i != NP; i++, q++) if (q->k && (q->t > 40 || q->k > I_CORE || (q->a & 4))) { x = q->x-shx+4; y = q->y-shy+4-((q->a >> 4) & 1); if (x > 172 || y > 160) continue; if (q->k == I_CRATE) twin(y, x-4, T_CRATE, 3); else { spr(y, x, it_t[q->k], it_a[q->k]); if (q->k >= I_HEART && (q->a & 8)) { spr(y-7, x-8, T_FLAKE, 3); spr(y+3, x+9, T_FLAKE, 3); } } } }
FN void helpers_show(void) { u8 i; helper *q = hp_; for (i = 0; i != 2; i++, q++) if (q->on) twin(q->y-shy+2, q->x-shx, q->on == 1 ? T_SHIELD : T_SENTRY, q->on == 1 ? 0 : 1); }
/* over each open gate: what is behind it, and an arrow */
static const u8 gx_[4] = { 128, 226, 128, 30 }, gy_[4] = { 34, 112, 190, 112 };
FN void signs_show(void) {
  u8 g, x, y, k, b = (tick >> 3) & 3; if (b == 3) b = 1;
  for (g = 0; g != 4; g++) if ((k = sign[g])) {
    x = gx_[g]-shx+4; y = gy_[g]-shy+4-b; if ((u8)(x+8) > 180 || (u8)(y+8) > 164) continue;
    if (k == I_CRATE) twin(y, x-4, T_CRATE, 3); else spr(y, x, it_t[k], it_a[k]);
  }
}
/* where something will come down */
FN void marks_show(void) { u8 i, x, y; for (i = tick & 1; i < 6; i += 2) if (mk_t[i] && (mk_t[i] < 14 || (mk_t[i] & 8))) { x = mk_x[i]-shx+4; y = mk_y[i]-shy+8; if ((u8)(x+8) < 180 && y < 160) twin(y, x-4, T_RING, 3); } }
/* a ring on the floor to stand in */
FN void ring_show(void) { u8 i, a = (tick >> 1)+(tick & 1 ? 4 : 0), x, y; for (i = 0; i != 8; i++, a += 8) { x = sp_x+mul6(SX(a), sp_r)-shx+4; y = sp_y+mul6(SY(a), sp_r-(sp_r >> 2))-shy+8; if ((u8)(x+8) < 180 && y < 160) spr(y, x, T_DOTS, prog & 1 ? 3 : 4); } }
/* rain, ash, sparks: they come last, so they give way when there is no room */
static const struct { u8 t, a; i8 vx, vy; } wk[8] = { { 0,0,0,0 }, { T_FLAKE,0,-1,1 }, { T_RAIN,4,-2,5 }, { T_FLAKE,0,0,7 }, { T_FLAKE,7,1,-1 }, { T_FLAKE,3,0,-1 }, { T_FLAKE,4,0,3 }, { T_FLAKE,4,1,0 } };
FN void weather_show(void) {
  static u8 wcx, wcy;
  if (weather && on < 32) { wx_dx = wk[weather].vx-(u8)(camx-wcx); wx_dy = wk[weather].vy-(u8)(camy-wcy); wx_t = wk[weather].t; wx_a = wk[weather].a; wx_n = on < 26 ? 7 : 3; weather_draw(); }
  wcx = camx; wcy = camy;
}
/* four corners round the alien the gun has found */
FN void target_show(void) {
  marine *m = pl+cur; u8 i = m->tgt, x, y, r;
  if (i == 255 || !er[i] || m->act > A_TAG || !(m->trig)) return;
  r = er[i]+2; x = ex[i]-shx+8; y = ey[i]-shy+16; spr(y-r, x-r, T_RET, 4); spr(y-r, x+r-8, T_RET, 0x24); spr(y+r-16, x-r, T_RET, 0x44); spr(y+r-16, x+r-8, T_RET, 0x64);
}

FN void camera(void) {
  marine *m = pl+cur; i16 tx = (i16)PXH(m)-80+(SX(m->gun) >> 2), ty = (i16)PYH(m)-70+(SY(m->gun) >> 2); i8 d;
  if (bo_on) {                                            /* with a giant about, both have to be seen */
    u8 q = bx; tx = ((i16)PXH(m)+q)/2-80; if (tx < (i16)PXH(m)-140) tx = (i16)PXH(m)-140; if (tx > (i16)PXH(m)-20) tx = (i16)PXH(m)-20; ty = (i16)PYH(m)-114; if (ty < (bo_sy << 3)-8) ty = (bo_sy << 3)-8; if (ty > (i16)PYH(m)-30) ty = (i16)PYH(m)-30;
  }
  if (tx < 0) tx = 0; if (tx > 96) tx = 96; if (ty < 0) ty = 0; if (ty > 96) ty = 96;
  d = (i8)((u8)tx-camx); camx += d > 7 ? (d >> 3) : d < -7 ? -((-d) >> 3) : (tick & 3) ? 0 : d > 0 ? 1 : d < 0 ? -1 : 0;
  d = (i8)((u8)ty-camy); camy += d > 7 ? (d >> 3) : d < -7 ? -((-d) >> 3) : (tick & 3) ? 0 : d > 0 ? 1 : d < 0 ? -1 : 0;
  shx = camx; shy = camy;
  if (shake) { shake--; shx += (vrnd() & 3)-1; shy += (vrnd() & 3)-1; if (shx > 200) shx = 0; if (shx > 96) shx = 96; if (shy > 200) shy = 0; if (shy > 96) shy = 96; }
  scx = shx; scy = shy;
}
void cam_snap(void) BANKED { u8 x = PXH(pl+cur), y = PYH(pl+cur); camx = x < 80 ? 0 : x > 176 ? 96 : x-80; camy = y < 70 ? 0 : y > 166 ? 96 : y-70; }
/* two players: an arrow at the edge points to the partner who is out of sight */
FN void mate_show(void) {
  marine *m = pl+(cur^1); i16 x = (i16)PXH(m)-shx+4, y = (i16)PYH(m)-shy-2; u8 o = 0; if (m->act == A_OUT || (tick & 8)) return;
  if (x < 0) { x = 5; o = 1; } else if (x > 160) { x = 154; o = 1; } if (y < 4) { y = 16; o = 1; } else if (y > 140) { y = 124; o = 1; }
  if (o) spr(y, x, T_BALL, m->act == A_DOWN ? 3 : 4);
}
/* the reload: a bar over the head (under the feet at the top of the screen) with a mark on it and something that runs along */
FN void reload_show(void) {
  marine *m = pl+cur; u8 x, y, i, z = rl_at[m->wpn], p;
  if (!m->jam || m->act >= A_DOWN) return;
  x = PXH(m)-shx-8; y = PYH(m)-shy; y = y < 44 ? y+20 : y-20; if (m->rl & 128 && (tick & 4)) return;
  p = m->rl & 127; p = p < RL_LAG ? 0 : (u8)(p-RL_LAG) >> 1; if (p < 32) spr(y-1, x+p-2, T_RMARK, 3);
  for (i = 0; i != 4; i++, x += 8) if (i == z) spr(y, x, T_RZONE, 4); else spr(y, x, T_RBAR, 3);
}
/* the one spot of a marine a shot can hit: a light on the chest, shown while shots fly close. The cutter's blade */
FN void core_show(void) {
  marine *m = pl+cur; u8 x = PXH(m)-shx+4, y = PYH(m)-shy;
  if (m->act == A_DASH && m->ddir == 64) { spr(y-1+(SY(m->gun) >> 2)-(SY(m->gun) >> 5), x+(SX(m->gun) >> 2)-(SX(m->gun) >> 5), T_SAW, tick & 1 ? 4 : 0x64); return; }
  if (capt != 255 && er[capt] && !(en[capt].flags & F_HID)) { u8 u = ex[capt]-shx+4, v = ey[capt]-er[capt]-shy-3-((tick >> 4) & 1); if (u < 172 && v < 150) spr(v, u, T_SKULL, 3); }      /* a captain wears its rank */
  if ((near_t || sto.on) && m->act == A_RUN && !m->inv) spr(y, x+1, T_FLAKE, tick & 2 ? 4 : 3);
}
void draw(void) BANKED {
  camera(); on = 0; rot = (rot+5) & 15; reload_show(); core_show(); if (sky_t) sky_show(); else if (sky_up) { sky_up = 0; boom_c[1] = 255; }
  marine_show(cur); if (co) { marine_show(cur^1); mate_show(); }
  if (!(tick & 1)) target_show();
  { u8 *q = shot_look+2; *q++ = tick & 4 ? T_ACID0 : T_ACID1; *q++ = 7; *q++ = tick & 8 ? T_FLAME0 : T_FLAME1; *q++ = 7; *q++ = tick & 4 ? T_ACID1 : T_ACID0; *q++ = 4; *q++ = tick & 4 ? T_PELLET : T_FLAKE; *q = 3; } shots_draw();
  aliens_draw(); bullets_show(); bullets_draw(); if (it_n) items_show(); if (gate_open) signs_show(); if (sp_r) ring_show(); if (mk_n) marks_show(); helpers_show(); fx_draw(); if (big_n) fx_show();
  if (tick & 1) target_show(); if (spent() < 120) weather_show();
}

/* ---------------------------------------------------------------- the status bar */
#define HT 200                                          /* its tiles */
static u8 face_now = 255, hud_ph;
static u8 msg[12], msg_t, last_h, last_c;                   /* last_c: the charge that is shown */
FN u8 glyph(char c) { if (c >= 'A' && c <= 'Z') return HT+1+c-'A'; if (c >= '0' && c <= '9') return HT+27+c-'0'; switch (c) { case '.': return HT+37; case '!': return HT+38; case '-': return HT+39; case '/': return HT+40; case ':': return HT+41; case '\'': return HT+42; } return HT; }
#define PIP (HT+43)
#define BAR (HT+45)
#define FACE (HT+50)
#define ICON (HT+54)
static const char wname[N_WPN][8] = { "RIFLE", "BREACH", "DRAGON", "ARC ROD", "LONGBLT", "RIPSAW", "SWARM", "FROST", "GRAVITY", "THRESH", "STICKY", "EDGE" };
void hud_init(void) BANKED {
  u8 i; for (i = 0; i != 64; i++) hudb[i] = HT;
  if (vq_left < 60) frame(); vq(ART(HUD), 0x8C81, 50); frame(); vq(ART(HUD)+50*16, 0x8FA1, 6); vq(ART(HUDAT), 0x9C01, 4); frame();
  hud_go = 1; frame(); wy = 128; msg_t = 0; last_h = last_c = 255; hud_new = 1; face_now = 255;
}
static const char words[][12] = { "", "CRASH SITE", "DOCKS", "NIGHT LINE", "QUARANTINE", "GLASSHOUSE", "FOUNDRY", "HALDEN HQ", "THE CABLE", "THE CRADLE", "HARROWER", "UNDERTOW", "CHASER", "MATRON", "BLOOM", "SMELTER", "HALE", "CLIMBER", "CALLER", "KILL NESTS", "HOLD OUT", "STAY INSIDE", "BIG WAVE", "CONTACT", "ALL CLEAR", "PATCHED UP", "HIVE CORES", "STRONGER", "EVIDENCE", "PAUSED", "NEW WEAPON", "HOLD B FIRE", "HOLD A AIM", "TAP A DODGE", "SELECT SWAP", "BLACKOUT", "LINK LOST", "HELP COLE", "HELP MARA", "STAY CLOSE", "B ON BLUE", "PERFECT!", "SKYFIRE", "SEL SKYFIRE", "CAPTAIN", "IN COVER",
  "NEAR MISSES", "FILL METER", "B UP CLOSE", "CUTS THEM", "STOP BEHIND", "LOW WALLS",
  "ASH WHEEL", "WRECKSTORM", "HIGH TIDE", "BLACK WATER", "TRACER RAIN", "LAST TRAIN", "BROOD RING", "NEEDLES", "POLLEN", "FULL BLOOM", "SLAG WHEEL", "MELTDOWN", "HALESTORM", "OVERRIDE", "THREADS", "THE WEB", "OLD SONG", "ECHOES", "LAST SONG", "SILENCE" };
void say(u8 n, u8 t) BANKED { u8 i; const char *s = words[n]; for (i = 0; i != 12; i++) msg[i] = *s ? glyph(*s++) : HT; msg_t = t; hud_new = 1; }
FN void num(u8 *p, u8 n) { u8 t = 0; while (n > 9) { n -= 10; t++; } if (t) *p++ = glyph('0')+t; *p = glyph('0')+n; }
/* worked out over two tick, the top row and then the bottom row */
void hud_step(void) BANKED {
  u8 i, h, f; marine *m = pl+cur, *o = pl+(cur^1); u8 *p; const char *c;
  h = m->heat >> 4; if (h != last_h) { last_h = h; hud_new = 1; }
  if (msg_t && !--msg_t) hud_new = 1;
  h = charge == CH_FULL ? 16+((tick >> 4) & 1) : charge >> 4; if (h != last_c) { last_c = h; hud_new = 1; }
  if (hud_new && !hud_ph) hud_ph = 2;
  hud_new = 0; if (!hud_ph) return;
  hud_ph--;
  if (hud_ph) {
    if (face_now != cur && vq_left > 24) { face_now = cur; vq(ART(FACES)+((u16)cur << 6), 0x8FA1, 4); }
    p = hudb; *p++ = FACE; *p++ = FACE+1; h = m->hp; f = m->hpmax; for (i = 0; i != 7; i++) *p++ = i < h ? PIP : i < f ? PIP+1 : HT;
    for (i = 7, c = wname[m->wpn]; i; i--) *p++ = glyph(*c++);
    f = m->heat >> 3; for (i = 4; i; i--) { *p++ = f > 7 ? BAR+4 : BAR+(f >> 1); f = f > 8 ? f-8 : 0; }
    return;
  }
  p = hudb+32; *p++ = FACE+2; *p++ = FACE+3; h = o->hp; f = o->act == A_DOWN ? 0 : o->hpmax; for (i = 0; i != 7; i++) *p++ = i >= f ? HT : i < h ? ICON : ICON+1;
  if (msg_t) for (i = 0; i != 11; i++) *p++ = msg[i];
  else {
    if (boss_bar || prog != 255) { h = boss_bar ? boss_bar : prog; h = ((h << 2)+h+4) >> 3; for (i = 7; i; i--) { *p++ = h > 3 ? BAR+4 : BAR+h; h = h > 4 ? h-4 : 0; } }
    else { for (i = 7; i; i--) *p++ = HT; if (combo > 1) { hudb[41] = glyph('X'); num(hudb+42, combo); } h = cores > 99 ? 99 : cores; hudb[44] = ICON; num(hudb+45, h); }
    if (last_c == 17) { *p++ = glyph('S'); *p++ = glyph('E'); *p++ = glyph('L'); *p++ = glyph('!'); }
    else for (i = 4, h = last_c; i; i--) { *p++ = h > 3 ? BAR+4 : BAR+h; h = h > 4 ? h-4 : 0; }
  }
  hud_go = 1;
}
