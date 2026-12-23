#pragma bank 5
#include "hb.h"
#include "snd.h"
#include "ui.h"
/* The room: loading its picture, its light, gates, things that break, stains, the way to the marines, and who comes in. */
u8 camx, camy, room_bank, light_st, light_t, shake, gate, area, dark, hard, slow_t, stop_t, arena, wreck;
u8 room_n, room_shut, wave_left, wave_t; u8 spawn_q[16], spawn_n, spawn_t;
static u8 sqx[8], sqy[8], sq_n;                               /* waiting stains: one is made each frame */
u8 light_now, light_want; static u8 light_c, an_n, an_c, an_p, an_t, pr_n, pr_c[24], pr_h[24], brk[8], brk_n, bolt; static u16 cut_t;
u8 weather, sign[NG], sp_x, sp_y, sp_r, got, it_n, gate_open;
static const u16 hud_pal[4] = { 0x3187, 0x0C62, 0x1E9F, 0x6FBF };

void room_light(u8 st) BANKED { if (st == light_now) return; light_now = st; copy_far(room_bank, (u8 *)(0x6300+(st << 6)), bgp, 56); if (wreck) copy_far(room_bank, (u8 *)(0x7100+(st << 5)), bgp+24, 32); memcpy(bgp+56, hud_pal, 8); pal_new |= P_BG; vq_left = vq_left > 20 ? vq_left-20 : 0; }

void room_alt(void) BANKED { room_bank = rooms[ROOM_BOSS10].bank; light_now = 255; }      /* the same ground with the colours of the next giant */

/* ---------------------------------------------------------------- fades: the picture is never changed while it can be seen */
static u8 __at(0xD6C0) dm[32];                                /* every strength of a colour at this brightness */
FN void fade(u8 k) {
  u8 i, l, h, g; const u8 *q; u8 *p = bgp; static u8 full[128];
  if (k == 255) { memcpy(full, bgp, 128); return; }
  for (i = 0, l = 0; i != 32; i++) { dm[i] = l >> 3; l += k; }
  for (i = 64, q = full; i; i--) { l = *q++; h = *q++; g = dm[(u8)(((h & 3) << 3) | (l >> 5))]; *p++ = dm[l & 31] | (u8)(g << 5); *p++ = (u8)(dm[(h >> 2) & 31] << 2) | (g >> 3); }
  pal_new = P_BG | P_OB;
}
void fade_out(void) BANKED { u8 k; fade(255); for (k = 7; k != 255; k--) { on = 0; draw(); fade(k); frame(); } }
void fade_in(void) BANKED { u8 k; fade(255); for (k = 0; k != 9; k++) { on = 0; draw(); fade(k); frame(); } }

/* ---------------------------------------------------------------- loading: only while everything is black */
FN void tiles_in(u8 bank, u16 src, u16 n, u16 first) {      /* background tiles first..first+n */
  u8 k; u16 d;
  while (n) {
    k = 16-(first & 15); if (k > n) k = n;
    d = ((u8)first & 128 ? 0x8800 : 0x9000)+((u16)(first & 127) << 4); if (first > 255) d |= 1;
    if (vq_left < k+3) frame();
    vq(bank, src, d, k); src += (u16)k << 4; first += k; n -= k;
  }
}
static const u8 dx_[4] = { 14, 30, 14, 0 }, dy_[4] = { 0, 12, 26, 12 }, dw_[4] = { 4, 2, 4, 2 };       /* the gates' tiles */
static const u8 dc_[4][2] = { { 0x07, 0x08 }, { 0x6F, 0x7F }, { 0xD7, 0xD8 }, { 0x60, 0x70 } };
static u8 gate_b[16];
FN void put(u16 o, u8 t, u8 a) { mt_set(o, t, a); mq(0x9800+o, t, a); }
FN void gate_put(u8 g, u8 shut) {
  u8 i, x = 0; u16 o = (u16)dy_[g]*32+dx_[g]; const u8 *s = gate_b;
  copy_far(room_bank, (u8 *)(0x6A00+(shut ? 0 : 64)+(g << 4)), gate_b, 16);
  for (i = 0; i != 8; i++) { put(o+x, s[0], s[1]); s += 2; if (++x == dw_[g]) { x = 0; o += 32; } }
  cm[dc_[g][0]] = cm[dc_[g][1]] = shut ? C_WALK | C_SHOT | C_DOOR : C_DOOR;
}
void gates_set(u8 shut) BANKED { u8 g; room_shut = shut; for (g = 0; g != 4; g++) if (gate & (1 << g)) { gate_put(g, shut); on = 40; frame(); } if (!shut) sfx(S_OPEN); }

static u8 sp_i; static u16 sp_o[24];                          /* stains: which place of the map each one took */
FN void liquid(void) { vq(room_bank, 0x6C40+((u16)an_p << 8), (0x8800+((u16)(an_t & 127) << 4)) | 1, 16); }
void room_load(u8 n) BANKED {
  u8 i, c; u16 k;
  room_n = n; room_bank = rooms[n].bank; vq_left = 0; frame();
  k = peek_far(room_bank, 0x6C00) | (u16)peek_far(room_bank, 0x6C01) << 8; arena = peek_far(room_bank, 0x6C02) == 1; if (arena) { tiles_in(room_bank, 0x4000, k > 128 ? 128 : k, 128); if (k > 128) tiles_in(room_bank, 0x4800, k-128, 384); } else tiles_in(room_bank, 0x4000, k, 0); frame();
  vq(room_bank, 0x5C00, 0x9800, 56); frame(); vq(room_bank, 0x5F80, 0x9801, 56); frame();
  SVBK_REG = 2; copy_far(room_bank, (u8 *)0x5C00, (u8 *)MT, 1792); SVBK_REG = 1;
  memset(cm, 3, 256); copy_far(room_bank, (u8 *)0x6500, cm, 224);
  for (i = 0; i != 16; i++) { cm[i] |= C_WALK; cm[0xD0+i] |= C_WALK; if (i < 14) { cm[i << 4] |= C_WALK; cm[(i << 4)+15] |= C_WALK; } }      /* nobody stands at the very edge, half out of the picture; the gates are opened below */
  for (pr_n = 0, k = 0x6600; pr_n != 24; pr_n++, k += 40) { c = peek_far(room_bank, k); if (c == 255) break; pr_c[pr_n] = c; pr_h[pr_n] = cm[c] & C_TANK ? 5 : 14; }
  for (i = 0; i != 24; i++) sp_o[i] = 0xFFFF;
  sp_i = brk_n = sq_n = 0; dark = 0; cut_t = 420; memset(sign, 0, NG); gate_open = it_n = 0; sp_r = 0; got = 0; wreck = 0; light_now = 255; light_st = light_t = 0; memset((u8 *)0xDA00, 255, 512); fl_page = 0xDA; fl_go = 0; room_shut = 0;
  for (i = 0; i != 4; i++) { gate_put(i, !(gate & (1 << i))); cm[dc_[i][0]] |= C_WALK; cm[dc_[i][1]] |= C_WALK; frame(); }      /* the way in only looks open: it must not shut on someone who turned back */
  storm_clear(); boom_reset(); aliens_clear(); fx_clear(); memset(it, 0, sizeof(item)*NP);
  an_n = peek_far(room_bank, 0x6C03); an_t = peek_far(room_bank, 0x6C04); an_c = an_p = 0; if (an_n) { frame(); liquid(); }
  room_light(0); bolt = light_c = 0;
}

/* ---------------------------------------------------------------- things that break */
void prop_hit(u8 c, u8 dmg) BANKED {
  u8 i; for (i = 0; i != pr_n && pr_c[i] != c; i++); if (i == pr_n || !pr_h[i]) return;
  if (pr_h[i] > dmg) { pr_h[i] -= dmg; return; }
  pr_h[i] = 0; if (brk_n < 8) brk[brk_n++] = i;
}
FN void prop_break(u8 i) {
  static u8 b[40]; u8 c = pr_c[i], x = (c << 4)+8, y = (c & 0xF0)+8, n, k = cm[c]; const u8 *p = b+2; u16 o; item *q = it;
  copy_far(room_bank, (u8 *)(0x6600+(u16)i*40), b, 40); cm[c] = 0;
  for (n = b[1]; n; n--, p += 4) { o = (p[0] | (u16)p[1] << 8)-0x9800; put(o, p[2], p[3]); }
  if (k & C_TANK) { blast(x, y, 40, 34, 0); for (n = 0; n != 2; n++) if (dist8(x, y, PXH(pl+n), PYH(pl+n)) < 26) marine_hurt(n, 1, ang_to(x, y, PXH(pl+n), PYH(pl+n))); }
  else { fx_new(X_BIT, x, y-4, 12, 0); sfx(S_CRATE); if (rnd() < 90) for (n = 0; n != NP; n++, q++) if (!q->k) { q->k = rnd() < 90 ? I_MED : I_CORE; q->x = x; q->y = y+4; q->t = 255; q->a = 0; break; } }
}

/* ---------------------------------------------------------------- stains: a floor tile gets a copy of its own with dark spots */
static const u8 blot[8][8] = { { 0,0x18,0x3C,0x7E,0x7E,0x3D,0x18,0 }, { 0x40,0x0C,0x1E,0x5F,0x3E,0x3C,0x18,2 }, { 0,0x20,0x71,0x38,0x1C,0x0E,0x44,0 }, { 0x10,0x38,0x7C,0x7C,0x38,0x12,0x40,0 },
  { 0,2,0x18,0x3E,0x7C,0x38,0x81,0 }, { 0x24,0,0x3C,0x7E,0xFE,0x7C,0x10,0x22 }, { 0,0x44,0x0E,0x1F,0x3E,0x1C,0x40,4 }, { 0x18,0x3C,0x7E,0xFF,0x7E,0x7E,0x3C,0x11 } };
static u8 sbuf[4][31], sbuf_i;                                /* room for a tile on a 16-byte line in each */
void splat(u8 x, u8 y) BANKED { if (sq_n < 8) { sqx[sq_n] = x; sqy[sq_n] = y; sq_n++; } }
FN void stain(u8 x, u8 y) {
  u8 *d, *s; const u8 *m; u8 i, t, a, v; u16 o, src;
  if (arena || vq_left < 8 || y > 215 || (cm[(y & 0xF0) | (x >> 4)] & ~C_SLOW)) return;
  o = ((u16)(y >> 3) << 5) | (x >> 3); t = mt_get(MT+o); a = mt_get(MA+o); if ((a & 8) && t > 175) return;     /* stained already */
  src = 0x4000+((u16)t << 4)+(a & 8 ? 0x1000 : 0);
  sbuf_i = (sbuf_i+1) & 3; s = sbuf[sbuf_i]; d = (u8 *)(((u16)s+15) & 0xFFF0); copy_far(room_bank, (u8 *)src, d, 16);
  m = blot[vrnd() & 7]; for (i = 8, s = d; i; i--) { v = ~*m++; *s++ &= v; *s++ &= v; }
  if (sp_o[sp_i] != 0xFFFF) { u16 p = sp_o[sp_i]; if ((mt_get(MA+p) & 8) && mt_get(MT+p) == 176+sp_i) { u8 ot, oa; ot = peek_far(room_bank, 0x5C00+p); oa = peek_far(room_bank, 0x5F80+p); put(p, ot, oa); } }
  sp_o[sp_i] = o; v = 176+sp_i; vq(room_bank, (u16)d, (0x8800+((u16)(v & 127) << 4)) | 1, 1); put(o, v, (a & 0xF7) | 8);
  if (++sp_i == 24) sp_i = 0;
}

/* ---------------------------------------------------------------- the way to the nearest marine from every cell, a few cells a frame */
static u8 fl_was, fl_rest;
void flow_step(void) BANKED {
  u8 c, *w; marine *q;
  if (bo_on && !en_n) return;                                /* a giant alone doesn't walk that way */
  if (sto.on && (tick & 1)) return;                          /* in a storm the way may be a little old: the time goes to the shots */
  if (fl_go) { flow_run(); if (!fl_go) { fl_page ^= 1; fl_was = 1; fl_rest = 6; } return; }
  if (fl_rest) { fl_rest--; return; }
  if (fl_was) { fl_was = 0; memset((u8 *)((u16)fl_page << 8), 255, 112); return; }                   /* wiping the old map takes two turns */
  w = (u8 *)((u16)fl_page << 8); memset(w+112, 255, 112);
  q = pl+lead; c = (PYH(q) & 0xF0) | (PXH(q) >> 4); fq[0] = c; w[c] = 8; fl_h = 0; fl_t = 1; fl_go = 1;
  if (co && pl[lead^1].act < A_DOWN) { q = pl+(lead^1); c = (PYH(q) & 0xF0) | (PXH(q) >> 4); if (w[c] == 255) { w[c] = 8; fq[1] = c; fl_t = 2; } }
}

/* ---------------------------------------------------------------- each frame */
FN void items_step(void) {
  u8 i, j; item *q = it; marine *m; it_n = 0;
  for (i = 0; i != NP; i++, q++) {
    if (!q->k) continue;
    it_n++; q->a += 2; if (!(q->a & 2) && q->k <= I_CORE && !--q->t) { q->k = 0; continue; } if (q->k > I_CORE && q->t) { q->t--; continue; }
    for (j = 0, m = pl; j != 2; j++, m++) if (m->act < A_DOWN) {
      u8 d = dist8(q->x, q->y, PXH(m), PYH(m));
      if (d < 34 && d > 2 && q->k <= I_CORE) { u8 a = ang_to(q->x, q->y, PXH(m), PYH(m)); q->x += SX(a) >> 4; q->y += SY(a) >> 4; }
      if (d < 11) {
        if (q->k == I_MED) { if (m->hp < m->hpmax) m->hp++; else if (pl[j^1].act == A_OUT && pl[j^1].hp < pl[j^1].hpmax) pl[j^1].hp++; sfx(S_PICK); }
        else if (q->k == I_CORE) { cores++; sfx(S_CORE); }
        else { got = q->k; got_by = j; fx_new(X_RING, q->x, q->y-6, 14, 0); }
        hud_new = 1; q->k = 0; break;
      }
    }
  }
}
FN void spawns(void) {
  u8 n = 10, c, x, y, d; if (!spawn_n) return; if (spawn_t) { spawn_t--; return; }
  if (en_n > 11) return;
  while (n) {
    n--; c = rnd(); if (c > 223 || (spawn_q[spawn_n-1] == K_EEL ? (cm[c] & 3) != C_WALK : cm[c])) continue; x = (c << 4)+8; y = (c & 0xF0)+10; d = dist8(x, y, PXH(pl+lead), PYH(pl+lead)); if (co) { u8 e = dist8(x, y, PXH(pl+1), PYH(pl+1)); if (e < d) d = e; } if (d < 60 || d > 150) continue;
    n = alien_new(spawn_q[spawn_n-1], x, y); if (n == 255) return; if (capt_w) { capt_w = 0; captain_new(n); } spawn_n--; spawn_t = 5; sfx(S_SPAWN); return;
  }
}
void room_step(void) BANKED {
  u8 st;
  if (brk_n) { u8 i = brk[0], j; brk_n--; for (j = 0; j != brk_n; j++) brk[j] = brk[j+1]; prop_break(i); }
  if (sq_n && spent() < 100) { sq_n--; stain(sqx[sq_n], sqy[sq_n]); }
  if (tick & 1) items_step(); else spawns();
  flow_step();
  if (an_n && ++an_c >= an_n) { if (vq_left > 34) { an_c = 0; an_p = (an_p+1) & 3; liquid(); } }
  if (area == 4 && !arena) { if (!--cut_t) { dark ^= 1; cut_t = dark ? 230 : 560; sfx(dark ? S_ALARM : S_READY); } }      /* the power goes: the husks like that */
  if (light_t) { light_t--; st = light_st; }
  else {
    if (!light_c) { light_c = 4+(vrnd() & 3); st = vrnd() & 3; light_st = st == 3 ? 0 : st; if (area == 4 || area == 7 || area == 8) light_st = 0; } light_c--; st = light_st;
    switch (area) {
      case 1: case 2: if (!bolt) { if (!(vrnd() | (vrnd() & (area == 1 ? 1 : 3)))) bolt = 16; } else { bolt--; if (bolt == 15) sfx(S_THUNDER); if (bolt > 12 || (bolt > 3 && bolt < 9)) st = 4; } break;
      case 3: bolt++; st = bolt < 5 ? 2 : bolt > 178 && bolt < 222 ? 5 : 0; if (bolt == 178) sfx(S_STOMP); break;      /* lamps beside the line, and a tunnel */
      case 4: if (dark || (cut_t < 50 && (cut_t & 9) == 1)) st = 5; break;
      case 9: bolt++; st = (bolt & 63) < 6 || ((bolt & 63) > 12 && (bolt & 63) < 17) ? 2 : (bolt & 63) > 40 ? 1 : 0; break;               /* a heart beats somewhere */
    }
  }
  light_want = (opt & O_FLASH) || (st != 3 && st != 4) ? st : 0;      /* draw() does it, when the colours may be changed */
}
