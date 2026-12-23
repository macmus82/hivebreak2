#pragma bank 6
#include "hb.h"
#include "snd.h"
/* Puts everything on the screen: who is where, which picture they need, and the status bar. */
effect fx[NF]; item it[NP];
static u8 rot, shx, shy; u8 mlist[2][24]; u16 mshown[2];
static const u8 z_w[5] = { 1, 2, 2, 3, 4 }, z_b[5] = { 2, 4, 8, 12, 16 };          /* pieces across; blocks a picture */
static const u8 z_ox[5] = { 4, 8, 8, 12, 16 }, z_oy[5] = { 11, 12, 27, 22, 24 };  /* feet inside the picture */

static void marine_show(u8 i) {
  marine *m = pl+i; u8 sx = PXH(m)-shx, sy = PYH(m)-shy, a = ((m->gun+2) >> 2) & 15; u16 f, src; u8 b;
  if (m->act >= A_DOWN) return;
  f = m->walk || m->act == A_DASH ? 16+(((u16)m->run*6+(m->step >> 4)) << 4)+a : a;
  if (f != mshown[i] && vq_left > 17) {
    b = (i ? B_MAR_MARA : B_MAR_COLE)+(u8)(f >> 6); src = 0x4000+((f & 63) << 8);
    copy_far(b, (u8 *)src, mlist[i], 24); vq(b, src+32, i ? 0x8100 : 0x8000, mlist[i][0] << 1); mshown[i] = f;
  }
  if (m->act == A_TAG && m->t < 12) sy -= (12-m->t) << 3;
  if ((m->inv & 2) && m->act != A_TAG) { if (m->act != A_DASH || i == MARA) return; }
  if (m->kick) { sx -= SX(m->gun) >> 5; sy -= SY(m->gun) >> 5; }
  fd_p = mlist[i]; fd_t = i ? 16 : 0; fd_a = 0; fig_draw(sy, sx);
}

static void alien_show(alien *e) {
  u8 sx = (e->x >> 8)-shx, sy = (e->y >> 8)-shy, f, n, t, a; u16 src; const far_t *q;
  if ((u8)(sx+20) > 200 || (u8)(sy+8) > 168) return;
  n = e->sz == 0 ? 4 : 6;
  if (e->stun || e->cold > 90) f = n+2; else if (e->st == 1) f = n; else if (e->st == 2) f = n+1;
  else { if (e->vx | e->vy) e->an += ((u8)ABS(e->vx)+(u8)ABS(e->vy)) >> 1; f = e->an >> 4; if (f >= n) { e->an -= n << 4; f -= n; if (f >= n) f = 0; } }
  f += e->dir*(n+3);
  if (f != e->shown) {
    n = z_b[e->sz];
    if (vq_left > n+3) {
      q = alien_art+e->kind-1; a = q->bank; src = (u16)q->p;
      if (n > 8) { a += f >> 6; src += (u16)(f & 63) << 8; } else src += (u16)f*(n == 2 ? 32 : n == 4 ? 64 : 128);
      vq(a, src, 0x8001+((u16)e->cell << 5), n); e->shown = f;
    } else if (e->shown == 255) return;
  }
  if (e->st == 250) { if (e->t > 8 || (e->t & 1)) return; }
  a = e->pal | 8; if (e->flash) a = 10; else if (e->cold > 90 || e->shock) a = 12; else if (e->burn && (e->burn & 4)) a = 11;
  t = e->cell << 1; sx += 8-z_ox[e->sz]; sy += 16-z_oy[e->sz];
  switch (e->sz) {
    case 0: spr(sy, sx, t, a); break;
    case 1: spr(sy, sx, t, a); spr(sy, sx+8, t+2, a); break;
    default: for (f = 0; f != 2; f++) { for (n = z_w[e->sz]; n; n--) { spr(sy, sx, t, a); sx += 8; t += 2; } sx -= z_w[e->sz] << 3; sy += 16; }
  }
}

/* shots are drawn in 5 pictures and their mirror images */
static const u8 way16[16] = { 0,1,2,3,4,3,2,1,0,1,2,3,4,3,2,1 }, flip16[16] = { 0,0,0,0,0,0x40,0x40,0x40,0x40,0x60,0x60,0x60,0x20,0x20,0x20,0x20 };
static void pair(u8 y, u8 x, u8 t, u8 a) { spr(y, x, t, a); spr(y, x+8, t+2, a); }
static void twin(u8 y, u8 x, u8 t, u8 a) { spr(y, x, t, a); spr(y, x+8, t, a | 0x20); }
static u8 boom_c[2] = { 255, 255 };

static void bullets_show(void) {
  u8 i, x, y, q; bullet *b = bu;
  for (i = 0; i != NB; i++, b++) {
    if (!b->k) continue;
    x = (b->x >> 8)-shx+4; y = (b->y >> 8)-shy+8; if (x > 172 || y > 160) continue; q = ((b->a+2) >> 2) & 15;
    switch (b->k) {
      case B_TRACE: spr(y, x, T_TRACE0+(way16[q] << 1), 3 | flip16[q]); break;
      case B_PELLET: spr(y, x, T_PELLET, 3); break;
      case B_SHARD: spr(y, x, T_SHARD, 4); break;
      case B_FLAME: if (b->t > 11) spr(y, x, T_FLAME0, 3); else if (b->t > 7) spr(y, x, T_FLAME1, 3); else pair(y, x-4, b->t > 3 ? T_FLAME2 : T_FLAME3, 3); break;
      case B_FROST: if (b->t > 8) spr(y, x, T_FLAME0, 4); else spr(y, x, T_FLAME1, 4); break;
      case B_SAW: spr(y, x, T_SAW, frames & 2 ? 4 : 0x64); break;
      case B_ROCKET: spr(y, x, T_TRACE0+(way16[q] << 1), 2 | flip16[q]); break;
      case B_BALL: twin(y, x-4, frames & 4 ? T_BALL : T_RING, 4); break;
      case B_STICK: spr(y, x, T_BOMB, frames & 8 ? 3 : 2); break;
      case B_ROD: spr(y, x, T_ROD, frames & 4 ? 4 : 2); break;
      case B_PATCH: if ((frames+i) & 1) spr(y, x+((b->t & 8) ? 2 : -2), b->t & 4 ? T_FLAME1 : T_FLAME0, 3 | (b->t & 16 ? 0x20 : 0)); break;
    }
  }
}
static void shots_show(void) { u8 i, x, y; shot *s = sh; for (i = 0; i != NS; i++, s++) if (s->k) { x = (s->x >> 8)-shx+4; y = (s->y >> 8)-shy+8; if (x < 172 && y < 160) spr(y, x, frames & 4 ? T_ACID0 : T_ACID1, 7); } }
static void fx_show(void) {
  u8 i, x, y, c; effect *f = fx;
  for (i = 0; i != NF; i++, f++) {
    if (!f->k) continue;
    x = f->x-shx+4; y = f->y-shy+8;
    if (f->k == X_BOOM) {                                 /* a big one: its pictures come from the cartridge */
      c = f->t >> 2; if (c == 8) { if (f->a > 1) { cell_free(boom_c[f->a-2], 8); boom_c[f->a-2] = 255; } f->k = 0; continue; }
      if (!f->t) { f->a = boom_c[0] == 255 ? 2 : boom_c[1] == 255 ? 3 : 1; if (f->a > 1) { boom_c[f->a-2] = cell_get(8); if (boom_c[f->a-2] == 255) f->a = 1; } }
      if (f->a == 1) { if (f->t < 14) pair(y, x-4, f->t < 7 ? T_FLAME2 : T_FLAME3, 3); f->t++; continue; }
      if (!(f->t & 3)) { if (vq_left < 19) continue; vq(B_BOOM, A_BOOM+((u16)c << 8), 0x8001+((u16)boom_c[f->a-2] << 5), 16); }
      f->t++; c = boom_c[f->a-2] << 1; x -= 12; y -= 8; { u8 r, k; for (r = 0; r != 2; r++) { for (k = 0; k != 4; k++) { spr(y, x, c, 11); x += 8; c += 2; } x -= 32; y += 16; } }
      continue;
    }
    if (!f->t) { f->k = 0; continue; } f->t--;
    if (x > 172 || y > 160) continue;
    switch (f->k) {
      case X_MUZ: twin(y, x-4, T_MUZ, 3); break;
      case X_SPARK: spr(y, x, T_SPARK, 3); break;
      case X_GORE: pair(y, x-4, f->t > 6 ? T_GORE0 : T_GORE1, f->a); break;
      case X_BIT: pair(y, x-4, f->t > 6 ? T_BIT0 : T_BIT1, 3); break;
      case X_SMOKE: if (f->t & 1) spr(y, x, T_FLAME1, 0); break;
      case X_STEAM: if (f->t & 1) spr(y-((30-f->t) >> 1), x, f->a ? T_FLAME0 : T_FLAME1, f->a ? 3 : 2); break;
      case X_RING: twin(y, x-4, T_RING, 4); break;
      case X_ZAP: { u8 q = ((f->a+4) >> 3) & 3; if (q == 0) spr(y, x, T_ZAP0, frames & 1 ? 4 : 0x24); else if (q == 2) spr(y, x, T_ZAP1, frames & 1 ? 4 : 0x44); else spr(y, x, T_BEAM2, 4 | (q == 3 ? 0x20 : 0)); } break;
    }
  }
}
static const u8 it_t[5] = { 0, T_MED, T_CORE, T_CRATE, T_LOG };
static void items_show(void) { u8 i, x, y; item *q = it; for (i = 0; i != NP; i++, q++) if (q->k && (q->t > 40 || q->k > I_CORE || (q->a & 4))) { x = q->x-shx+4; y = q->y-shy+4-((q->a >> 4) & 1); if (x > 172 || y > 160) continue; if (q->k == I_CRATE) twin(y, x-4, T_CRATE, 3); else spr(y, x, it_t[q->k], q->k == I_MED ? 3 : 4); } }
static void helpers_show(void) { u8 i; helper *q = hp_; for (i = 0; i != 2; i++, q++) if (q->on) twin(q->y-shy+2, q->x-shx, q->on == 1 ? T_SHIELD : T_SENTRY, q->on == 1 ? 0 : 1); }
/* four corners round the alien the gun has found */
static void target_show(void) {
  marine *m = pl+cur; u8 i = m->tgt, x, y, r;
  if (i == 255 || !er[i] || m->act > A_TAG || !(m->trig)) return;
  r = er[i]+2; x = ex[i]-shx+8; y = ey[i]-shy+16; spr(y-r, x-r, T_RET, 4); spr(y-r, x+r-8, T_RET, 0x24); spr(y+r-16, x-r, T_RET, 0x44); spr(y+r-16, x+r-8, T_RET, 0x64);
}

static void camera(void) {
  marine *m = pl+cur; i16 tx = (i16)PXH(m)-80+(SX(m->gun) >> 2), ty = (i16)PYH(m)-70+(SY(m->gun) >> 2); i8 d;
  if (tx < 0) tx = 0; if (tx > 96) tx = 96; if (ty < 0) ty = 0; if (ty > 96) ty = 96;
  d = (i8)((u8)tx-camx); camx += d > 7 ? (d >> 3) : d < -7 ? -((-d) >> 3) : (frames & 3) ? 0 : d > 0 ? 1 : d < 0 ? -1 : 0;
  d = (i8)((u8)ty-camy); camy += d > 7 ? (d >> 3) : d < -7 ? -((-d) >> 3) : (frames & 3) ? 0 : d > 0 ? 1 : d < 0 ? -1 : 0;
  shx = camx; shy = camy;
  if (shake) { shake--; shx += (vrnd() & 3)-1; shy += (vrnd() & 3)-1; if (shx > 200) shx = 0; if (shx > 96) shx = 96; if (shy > 200) shy = 0; if (shy > 96) shy = 96; }
  scx = shx; scy = shy;
}
void draw(void) BANKED {
  u8 i, n; camera(); on = 0; rot = (rot+5) & 15;
  marine_show(cur); if (co) marine_show(cur^1);
  if (!(frames & 1)) target_show();
  shots_show();
  for (i = rot, n = 16; n; n--) { if (en[i].kind) alien_show(en+i); i = (i+1) & 15; }
  bullets_show(); items_show(); helpers_show(); fx_show();
  if (frames & 1) target_show();
}

/* ---------------------------------------------------------------- the status bar */
#define HT 200                                          /* its tiles */
static u8 msg[12], msg_t, last_h, last_c; u8 boss_bar;
static u8 glyph(char c) { if (c >= 'A' && c <= 'Z') return HT+1+c-'A'; if (c >= '0' && c <= '9') return HT+27+c-'0'; switch (c) { case '.': return HT+37; case '!': return HT+38; case '-': return HT+39; case '/': return HT+40; case ':': return HT+41; case '\'': return HT+42; } return HT; }
#define PIP HT+43
#define BAR HT+45
#define FACE HT+50
#define ICON HT+54
static const char wname[N_WPN][8] = { "RIFLE", "BREACH", "DRAGON", "ARC ROD", "LONGBLT", "RIPSAW", "SWARM", "FROST", "GRAVITY", "THRESH", "STICKY", "EDGE" };
void hud_init(void) BANKED {
  u8 i; for (i = 0; i != 64; i++) hudb[i] = HT;
  if (vq_left < 60) frame(); vq(B_HUD, A_HUD, 0x8C81, 50); frame(); vq(B_HUD, A_HUD+50*16, 0x8FA1, 6); vq(B_HUD, A_HUDAT, 0x9C01, 4); frame();
  wy = 128; msg_t = 0; last_h = last_c = 255; hud_new = 1;
}
void say(const char *s, u8 t) BANKED { u8 i; for (i = 0; i != 12; i++) msg[i] = *s ? glyph(*s++) : HT; msg_t = t; hud_new = 1; }
static u8 face_now = 255;
void hud_step(void) BANKED {
  u8 i, h, n, f; marine *m = pl+cur, *o = pl+(cur^1); u8 *p;
  h = m->heat >> 4; if (h != last_h) { last_h = h; hud_new = 1; }
  if (msg_t && !--msg_t) hud_new = 1;
  if (!hud_new) return;
  if (face_now != cur && vq_left > 12) { face_now = cur; vq(B_FACES, A_FACES+((u16)cur << 6), 0x8FA1, 4); }
  hudb[0] = FACE; hudb[1] = FACE+1; hudb[32] = FACE+2; hudb[33] = FACE+3;
  for (i = 0, p = hudb+2; i != 7; i++) *p++ = i < m->hp ? PIP : i < m->hpmax ? PIP+1 : HT;
  for (i = 0, p = hudb+34; i != 7; i++) *p++ = o->act == A_DOWN || !o->hpmax ? HT : i < o->hp ? ICON : i < o->hpmax ? ICON+1 : HT;
  if (msg_t) { for (i = 0, p = hudb+41; i != 11; i++) *p++ = msg[i]; }
  else { p = hudb+41; n = combo; for (i = 0; i != 11; i++) p[i] = HT; if (n > 1) { p[0] = glyph('X'); p[1] = n > 9 ? glyph('0'+n/10) : glyph('0'+n); if (n > 9) p[2] = glyph('0'+n%10); } p[8] = HT; }
  for (i = 0, p = hudb+9; i != 7; i++) *p++ = glyph(wname[m->wpn][i]);
  f = m->heat >> 3; for (i = 0, p = hudb+16; i != 4; i++) { *p++ = BAR+(f > 7 ? 4 : f >> 1); f = f > 8 ? f-8 : 0; }
}
