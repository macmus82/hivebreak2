#pragma bank 4
#include "hb.h"
#include "snd.h"
/* What the aliens do, and what is done to them. */
u8 en_n;
static alien __at(0xC440) E; static u8 ei, x, y, px, py, pd, pa;         /* the alien being moved, where it is, and its prey */
static marine *prey;
#define e (&E)

typedef struct { u8 hp, r, sz, sp, flags, dmg, pal; } kind_t;
enum { Z_S, Z_M, Z_T, Z_L, Z_X };
static const u8 z_n[5] = { 1, 2, 4, 6, 8 };
static const kind_t kd[N_KINDS] = {                          /* health, reach, size, speed, flags, bite, colours */
  /* mite     */ { 5, 7, Z_S, 15, 0, 1, AP_RUST },
  /* hound    */ { 22, 9, Z_M, 20, 0, 1, AP_VIOLET },
  /* spitter  */ { 20, 9, Z_M, 11, 0, 1, AP_MOSS },
  /* ram      */ { 110, 13, Z_L, 9, F_PLATE | F_HEAVY, 2, AP_BONE },
  /* snapper  */ { 40, 10, Z_M, 13, F_PLATE, 1, AP_PINK },
  /* eel      */ { 26, 9, Z_M, 0, 0, 1, AP_MOSS },
  /* wasp     */ { 9, 9, Z_M, 24, F_FLY, 1, AP_EMBER },
  /* leaper   */ { 26, 10, Z_M, 9, 0, 1, AP_PINK },
  /* husk     */ { 30, 9, Z_T, 7, 0, 1, AP_BONE },
  /* stalker  */ { 26, 9, Z_M, 17, 0, 1, AP_ICE },
  /* bloomer  */ { 90, 13, Z_L, 0, F_HEAVY, 1, AP_PINK },
  /* puffer   */ { 8, 10, Z_M, 7, F_FLY, 0, AP_MOSS },
  /* slag     */ { 42, 10, Z_M, 12, 0, 1, AP_EMBER },
  /* borer    */ { 46, 10, Z_M, 19, 0, 1, AP_RUST },
  /* guard    */ { 26, 9, Z_T, 13, 0, 0, AP_STEEL },
  /* shielder */ { 40, 10, Z_T, 8, F_PLATE, 1, AP_STEEL },
  /* drone    */ { 18, 9, Z_M, 15, F_FLY | F_MACH, 0, AP_STEEL },
  /* priest   */ { 44, 9, Z_T, 10, 0, 1, AP_VIOLET },
  /* brute    */ { 230, 16, Z_X, 9, F_HEAVY, 2, AP_RUST },
  /* sapper   */ { 8, 8, Z_M, 23, 0, 0, AP_EMBER },
  /* nest     */ { 90, 13, Z_L, 0, F_HEAVY, 0, AP_VIOLET },
};
u8 nest_k[3]; u8 apal[3];                                                 /* the three sets of alien colours loaded now */
static u8 ward[NE], det[NE];                                 /* det: goes round something low that it can see over */
                                        /* a priest looks after these */
static u8 bqx[6], bqy[6], bqk[6], bqn, bqt;                 /* bursts waiting their turn: one kills the next, never all in one frame */
FN void later(u8 bx, u8 by, u8 k) { if (bqn < 6) { bqx[bqn] = bx; bqy[bqn] = by; bqk[bqn] = k; bqn++; } }

u8 alien_new(u8 kind, u8 ax, u8 ay) BANKED {
  u8 i, c; const kind_t *q = kd+kind-1; alien *a = en;
  for (i = 0; i != NE && a->kind; i++) a++;
  if (i == NE) return 255;
  c = cell_get(z_n[q->sz]); if (c == 255) return 255;
  memset(a, 0, sizeof(alien)); a->kind = kind; a->x = (u16)ax << 8; a->y = (u16)ay << 8; a->hp = q->hp; if (hard) a->hp += a->hp >> 2; if (co) a->hp += a->hp >> 1;
  a->cell = c; a->sz = q->sz; a->pal = apal[0] == q->pal ? 5 : apal[1] == q->pal ? 6 : apal[2] == q->pal ? 7 : kind == K_EEL || kind == K_WASP ? 7 : 5+(kind & 1); ward[i] = det[i] = 0; cross_new(i); a->r = q->r; a->flags = q->flags; a->shown = 255; a->tile = c << 1; a->st = 250; a->t = 26; a->b = rnd(); er[i] = et[i] = 0; en_n++;
  return i;
}
FN void gone(u8 i) { alien *a = en+i; cell_free(a->cell, z_n[a->sz]); a->kind = 0; er[i] = et[i] = 0; en_n--; }

FN void drop(u8 a, u8 b) {
  u8 i, r = rnd(); item *q = it;
  if (r > 40) return;
  for (i = 0; i != NP; i++, q++) if (!q->k) { q->k = r < 9 ? I_MED : I_CORE; q->x = a; q->y = b+5; q->t = 255; q->a = 0; return; }
}
static u8 deep;
FN void die(u8 i, u8 ang) {
  alien *a = en+i; u8 bx = ex[i], by = ey[i], n;
  if (a->flags & F_MACH) { fx_new(X_BOOM, bx, by, 0, 0); sfx(S_BOOM); splat(bx, by+4); }
  else {
    fx_new(X_GORE, bx, by, 12, a->pal); splat(bx, by+4); splat(bx+(SX(ang) >> 3), by+4+(SY(ang) >> 3)); if (a->sz > Z_M) { splat(bx-9, by+8); splat(bx+9, by); splat(bx, by-6); fx_new(X_GORE, bx-8, by+4, 14, a->pal); fx_new(X_GORE, bx+8, by-4, 16, a->pal); quake(4); }
    sfx(a->sz > Z_M ? S_BIGGORE : S_GORE);
  }
  if (a->cold > 90) { bullet *b = bu; u8 k = 0; sfx(S_SHATTER); for (n = 0; n != NB && k < 6; n++, b++) if (!b->k) { b->k = B_SHARD; b->x = (u16)bx << 8; b->y = (u16)by << 8; b->vx = SX(k*11+5); b->vy = SY(k*11+5); b->t = 14; b->dmg = 12; b->own = lead; b->hits = 1; b->last = i; b->a = k*11+5; b->tile = T_SHARD; b->at = 4; b->ev = 0; k++; } }
  if (combo < 99) combo++; kills++; combo_t = 150; hud_new = 1; n = a->kind; gone(i);
  if (n == K_SAPPER) later(bx, by, 0); else if (n == K_PUFFER) later(bx, by, 1); else if (n == K_HUSK && rnd() < 70) alien_new(K_MITE, bx, by+6);
  if (n != K_SAPPER) drop(bx, by);
}

void alien_hit(u8 i, u8 dmg, u8 ang, u8 how) BANKED {
  alien *a = en+i; u8 d, j;
  if (!er[i]) return;
  if (a->flags & F_GHOST) { if (a->kind != K_BLOOMER) return; if (!(how & H_BLAST)) { dmg = (dmg+3) >> 2; if (!(how & H_FIRE)) sfx(S_CLINK); } }
  if (a->flags & F_BOSS) { boss_hit(i, dmg, ang, how); return; }
  if (a->kind == K_SLAG) { if (how & H_FIRE) return; if (how & H_COLD) dmg += 2; }
  else if (a->flags & F_HID) { a->flags &= ~F_HID; a->st = 3; a->t = 30; }                /* found it */
  if (ward[i] && a->kind != K_PRIEST) { dmg = (dmg+3) >> 2; if (!(tick & 3)) fx_new(X_SPARK, ex[i], ey[i], 5, 0); }
  if ((a->flags & F_PLATE) && !(how & H_ALL) && !a->stun && a->cold < 91) {
    d = (ang-(a->dir << 3)-32) & 63;
    if (d < 13 || d > 51) { fx_new(X_SPARK, ex[i]-(SX(ang) >> 3), ey[i]-(SY(ang) >> 3), 5, 0); sfx(S_CLINK); return; }
    if (d > 19 && d < 45) dmg += dmg;
  }
  if (a->cold > 90 && !(how & (H_COLD | H_FIRE))) dmg += dmg;
  if (how & H_FIRE) { if (a->burn < 90) a->burn = 96; a->cold = 0; }
  if (how & H_COLD) { a->burn = 0; if (a->cold < 91) { a->cold += a->flags & F_HEAVY ? 3 : 8; if (a->cold > 90) { a->cold = 230; et[i] = 0; sfx(S_FREEZE); } } }
  if (how & H_ZAP) {
    if (!(a->flags & (F_HEAVY | F_BOSS))) { a->stun = 14; et[i] = 0; }
    a->shock = 3;
    if (!deep) { deep = 1; for (j = 0; j != NE; j++) if (j != i && er[j] && !en[j].shock && dist8(ex[i], ey[i], ex[j], ey[j]) < 40) { fx_new(X_ZAP, (ex[i]+ex[j]) >> 1, (ey[i]+ey[j]) >> 1, 5, ang_to(ex[i], ey[i], ex[j], ey[j])); alien_hit(j, (dmg >> 1)+1, ang, H_ZAP | H_ALL); break; } deep = 0; }
  }
  if ((how & H_PUSH) && !(a->flags & (F_HEAVY | F_BOSS))) { a->vx = SX(ang) >> 1; a->vy = SY(ang) >> 1; if (a->stun < 8) a->stun = how & H_ALL ? 24 : 8; et[i] = 0; }
  if (!(how & H_FIRE) || !(tick & 7)) { if (dmg > 2) sfx(S_HIT); a->flash = 2; a->at = 10; }
  a->hp -= dmg; if (a->hp <= 0) die(i, ang);
}

/* ---------------------------------------------------------------- moving about */
#define go() alien_go(e)
FN void keep_in(void) {
  u8 v = x; if (v < 14 || v > 242) { e->x = v < 14 ? 0x0E00 : 0xF200; if ((v < 128) == (e->vx < 0)) e->vx = -e->vx; }
  v = y; if (v < 14 || v > 212) { e->y = v < 14 || v > 234 ? 0x0E00 : 0xD400; if ((v < 128) == (e->vy < 0)) e->vy = -e->vy; }
}
FN void head(u8 a, u8 sp) { e->vx = mul6(SX(a), sp); e->vy = mul6(SY(a), sp); }
FN void face(u8 a) { e->dir = ((a+4) >> 3) & 7; }
/* the way to the prey: straight if nothing is in between, else along the flow map */
FN u8 way(void) { u8 c, f; if (hitwall) det[ei] = 9; if (det[ei]) det[ei]--; else if (e->c) return pa; c = (y & 0xF0) | (x >> 4); f = flow[c]; if (f > 7) return pa; return ang_to(x, y, ((c & 15) << 4)+8+SX(f << 3)/4, (c & 0xF0)+10+SY(f << 3)/4); }
#define NEXT(s, n) { e->st = s; e->t = n; }

void shoot(u8 k, u8 sx, u8 sy, u8 ang, u8 v) BANKED { u8 i; shot *s = sh; for (i = 0; i != NS; i++, s++) if (!s->k) { s->k = k; s->x = (u16)sx << 8; s->y = (u16)sy << 8; s->vx = mul6(SX(ang), v); s->vy = mul6(SY(ang), v); s->t = 200; return; } }
FN void fan(u8 n, u8 step, u8 v) { u8 a = pa-((n-1)*step >> 1); while (n) { shoot(1, x, y-6, a, v); a += step; n--; } }

/* ways of moving that many share */
FN void stroll(u8 s) { u8 a = way(); head(a, s); face(a); }
FN void circle(u8 near, u8 far, u8 s) { u8 a = pa; if (!e->c) { stroll(s); return; } if (pd < near) a += 32; else if (pd < far) a += e->b & 1 ? 16 : -16; head(a, s); face(pa); if (hitwall) e->b++; }
FN void turn1(void) { u8 a = (((pa+4) >> 3)-e->dir) & 7; if (a) e->dir = (a < 4 ? e->dir+1 : e->dir-1) & 7; }
FN void halt(void) { e->vx = e->vy = 0; }
FN void show(void) { e->flags &= ~F_HID; er[ei] = e->r; ex[ei] = x; ey[ei] = y-(e->r >> 1); e->shown = 255; }
FN void hide(void) { e->flags |= F_HID; er[ei] = 0; }
FN void hurt_me(u8 dmg, u8 how) { copy32(e, en+ei); alien_hit(ei, dmg, 0, how); copy32(en+ei, e); }
FN void ringof(u8 n, u8 off, u8 v) { u8 st = 64/n; while (n) { n--; shoot(1, x, y-6, off, v); off += st; } }
FN u8 free_c(u8 c) { return c < 224 && c > 15 && !(cm[c] & ~C_SLOW); }
FN void place(u8 c) { x = (c << 4)+8; y = (c & 0xF0)+10; e->x = (u16)x << 8; e->y = (u16)y << 8; ex[ei] = x; ey[ei] = y-(e->r >> 1); }

static const i8 nx_[4] = { 15, -15, 0, 0 }, ny_[4] = { 4, 4, 15, -15 };
static const u8 mv_[4] = { 1, 0, 1, 0 };                     /* states 0 and 2 move: walking and striking; 1 and 3 stand: winding up and getting over it */
FN void ai(void) {
  u8 a, i, c, s = kd[e->kind-1].sp; if (hard) s += s >> 2;
  e->t = e->t > 4 ? e->t-4 : 0;
  switch (e->kind) {
    case K_MITE:
      if (e->st == 0) { if (1) { a = way()+(SX((tick << 1)+e->b) >> 4); head(a, s); face(a); } if (pd < 26 && !e->t && e->c) { NEXT(1, 12); face(pa); } }
      else if (e->st == 1) { if (!e->t) { NEXT(2, 14); head(pa, 38); } }
      else { if (!e->t) NEXT(0, 40); }
      break;
    case K_HOUND:
      if (e->st == 0) { if (1) { a = way(); if (e->c && pd < 90) a += e->b & 1 ? 9 : -9; head(a, s); face(a); } if (pd < 76 && e->c && !e->t) { NEXT(1, 20); sfx(S_POUNCE); } }
      else if (e->st == 1) { face(pa); if (!e->t) { NEXT(2, 17); head(pa, 48); } }
      else if (e->st == 2) { if (!e->t || hitwall) NEXT(3, 26); }
      else if (!e->t) { e->b++; NEXT(0, 50+(rnd() & 31)); }
      break;
    case K_SPITTER:
      if (e->st == 0) { if (!(((tick >> 2)+ei) & 1)) { a = way(); if (e->c) { face(pa); if (pd < 58) a += 32; else if (pd < 96) a += e->b & 1 ? 16 : -16; } else face(a); head(a, s); } if (hitwall) e->b++; if (pd < 130 && e->c && !e->t) NEXT(1, 26); }
      else if (e->st == 1) { face(pa); if (!e->t) { fan(hard ? 5 : 3, 5, 22); sfx(S_SPIT); NEXT(2, 16); } }
      else if (!e->t) { e->b++; NEXT(0, 80+(rnd() & 63)); }
      break;
    case K_RAM:
      if (e->st == 0) { if (!(((tick >> 2)+ei) & 3)) { a = ((way()+4) >> 3) & 7; if (a != e->dir) e->dir = ((a-e->dir) & 7) < 4 ? (e->dir+1) & 7 : (e->dir-1) & 7; head(e->dir << 3, s); } if (!e->t && e->c && pd < 120 && (((pa+4) >> 3) & 7) == e->dir) { NEXT(1, 34); e->a = pa; sfx(S_ROAR); } }
      else if (e->st == 1) { if (!e->t) { NEXT(2, 70); head(e->a, 44); } }
      else if (e->st == 2) { if (!(e->t & 4)) { quake(1); fx_new(X_SMOKE, x, y, 10, 0); } if (hitwall) { e->stun = 100; quake(7); sfx(S_STOMP); NEXT(0, 60); } else if (!e->t) NEXT(0, 50); }
      break;
    case K_SNAPPER:                                       /* claws in front, soft behind: goes round sideways, and the claws get stuck after a snap */
      if (e->st == 0) { if (tick & 4) turn1(); if (pd > 64 || !e->c) { a = way(); head(a, s); if (!e->c) face(a); } else { head(pa+(e->b & 1 ? 15 : -15), s); if (hitwall) e->b++; } if (pd < 46 && e->c && !e->t && !((((pa+4) >> 3)-e->dir) & 7)) NEXT(1, 20); }
      else if (e->st == 1) { if (!e->t) { NEXT(2, 14); head(pa, 44); sfx(S_POUNCE); } }
      else if (e->st == 2) { if (!e->t || hitwall) { NEXT(3, 34); e->flags &= ~F_PLATE; } }
      else if (!e->t) { e->b++; e->flags |= F_PLATE; NEXT(0, 50); }
      break;
    case K_EEL:                                           /* under water it can't be seen or hit; it comes up to spit */
      halt();
      if (e->st == 0) {
        hide(); if (e->t) break;
        for (i = 10; i; i--) { c = rnd(); if (c < 224 && (cm[c] & (C_WALK | C_SHOT)) == C_WALK) { u8 q = dist8((c << 4)+8, (c & 0xF0)+10, px, py); if (q > 22 && q < 100) { place(c); show(); fx_new(X_RING, x, y-4, 10, 0); NEXT(1, 24); face(ang_to(x, y, px, py)); sfx(S_FROST); break; } } }
      }
      else if (e->st == 1) { face(pa); if (!e->t) { fan(hard ? 5 : 3, 6, 26); sfx(S_SPIT); NEXT(2, 14); } }
      else if (e->st == 2) { if (!e->t) NEXT(3, 56); }
      else if (!e->t) { hide(); fx_new(X_RING, x, y-4, 10, 0); NEXT(0, 40+(rnd() & 31)); }
      break;
    case K_WASP:
      if (e->st == 0) { circle(44, 84, s); a = SX((tick << 1)+e->b) >> 3; e->vy += (i8)a; if (!e->t && pd < 120) NEXT(1, 14); }
      else if (e->st == 1) { face(pa); if (!e->t) { NEXT(2, 26); head(pa, 54); sfx(S_POUNCE); } }
      else if (e->st == 2) { if (!e->t) { e->b++; NEXT(0, 44+(rnd() & 31)); } }
      break;
    case K_LEAPER:                                        /* over walls and pits, and nothing touches it in the air */
      if (e->st == 0) { stroll(s); if (!e->t && pd < 136) { NEXT(1, 24); face(pa); } }
      else if (e->st == 1) { face(pa); if (!e->t) {
        u8 tx = px, ty = py;                                  /* no room to land last time (someone stands in a doorway): somewhere free nearby */
        if (!er[ei]) for (i = 40; i; i--) { c = rnd(); if (free_c(c) && dist8((c << 4)+8, (c & 0xF0)+10, x, y) < 90) { tx = (c << 4)+8; ty = (c & 0xF0)+10; break; } }
        NEXT(2, 32); er[ei] = 0; e->flags |= F_FLY; e->vx = ((i16)tx-x)/2; e->b = (u8)(i8)(((i16)ty-y)/2); e->a = 0; sfx(S_POUNCE); fx_new(X_SMOKE, x, y, 10, 0); } }
      if (e->st == 2) {
        if (e->t) { e->vy = (i8)e->b-28+(e->a << 3); e->a++; }
        else { e->flags &= ~F_FLY; if (!free_c((y & 0xF0) | (x >> 4))) { NEXT(1, 4); break; } show(); NEXT(3, 30); quake(2); sfx(S_STOMP); fx_new(X_SMOKE, x-6, y, 10, 0); fx_new(X_SMOKE, x+6, y, 12, 0); }
      }
      else if (e->st == 3 && !e->t) NEXT(0, 40+(rnd() & 31));
      break;
    case K_HUSK:                                          /* slow, many, and quick in the dark */
      if (dark) s += s+4;
      if (e->st == 0) { a = way()+(SX(tick+e->b) >> 4); head(a, s); face(a); if (pd < 26 && !e->t) NEXT(1, 18); }
      else if (e->st == 1) { face(pa); if (!e->t) { NEXT(2, 12); head(pa, 28); } }
      else if (e->st == 2) { if (!e->t) NEXT(3, 24); }
      else if (!e->t) NEXT(0, 16);
      break;
    case K_STALKER:                                       /* only a shimmer until it strikes, and it comes from behind */
      if (e->st == 0) { e->flags |= F_HID; a = way(); if (e->c && pd < 120) { i = (prey->gun-pa) & 63; if (i > 20 && i < 44) a += i < 32 ? 13 : -13; } head(a, s); face(a); if (pd < 48 && e->c && !e->t) { NEXT(1, 20); e->flags &= ~F_HID; sfx(S_SHRIEK); } }
      else if (e->st == 1) { face(pa); if (!e->t) { NEXT(2, 16); head(pa, 52); } }
      else if (e->st == 2) { if (!e->t || hitwall) NEXT(3, 44); }
      else if (!e->t) NEXT(0, 70);
      break;
    case K_BLOOMER:                                       /* rooted; shut, little gets through but a blast */
      halt();
      if (e->st == 0) { e->flags |= F_GHOST; if (!e->t && pd < 150) NEXT(1, 28); }
      else if (e->st == 1) { if (!e->t) { e->flags &= ~F_GHOST; e->a = hard ? 4 : 3; NEXT(2, 4); } }
      else if (e->st == 2 && !e->t) { if (e->a) { e->a--; ringof(8, e->b, 20); e->b += 5; sfx(S_SPIT); e->t = e->a ? 26 : 60; } else NEXT(0, 80); }
      break;
    case K_PUFFER:                                        /* drifts at you and bursts; the burst hurts everyone */
      if (e->st == 0) { a = pa+(SX((tick >> 1)+e->b) >> 3); head(a, s); face(pa); if (pd < 22) { NEXT(1, 24); sfx(S_FROST); } }
      else if (e->st == 1) { e->flash = 1; if (!e->t) hurt_me(255, H_ALL); }
      break;
    case K_SLAG:                                          /* everything it walks on burns for a while */
      stroll(s); if (!e->t) { shoot(2, x, y-7, 0, 0); e->t = 24; } break;
    case K_BORER:                                         /* digs to you, shakes the ground, comes up */
      if (e->st == 0) { hide(); e->flags |= F_FLY; head(pa, s); if (tick & 4) fx_new(X_SMOKE, x, y, 12, 0); if ((pd < 12 || !e->t) && free_c((y & 0xF0) | (x >> 4))) { NEXT(1, 28); e->flags &= ~F_FLY; sfx(S_STOMP); } }
      else if (e->st == 1) { quake(1); fx_new(X_BIT, x+(vrnd() & 7)-4, y-2, 6, 0); if (!e->t) { show(); face(pa); halt(); NEXT(2, 14); ringof(hard ? 8 : 6, pa, 22); splat(x, y); sfx(S_BIGGORE); quake(4); } }
      else if (e->st == 2) { if (!e->t) NEXT(3, 66); }
      else if (!e->t) { fx_new(X_SMOKE, x-5, y, 12, 0); fx_new(X_SMOKE, x+5, y, 12, 0); hide(); NEXT(0, 110); }
      break;
    case K_GUARD:                                         /* keeps away, walks sideways, three shots at a time */
      if (e->st == 0) { circle(58, 112, s); if (!e->t && e->c && pd < 150) NEXT(1, 24); }
      else if (e->st == 1) { face(pa); if (!e->t) { NEXT(2, 4); e->a = 3; halt(); } }
      else if (e->st == 2 && !e->t) { if (e->a) { e->a--; face(pa); shoot(1, x+(SX(pa) >> 3), y-9+(SY(pa) >> 4), pa+(rnd() & 3)-1, 42); sfx(S_RIFLE); e->t = 9; } else { e->b += rnd(); NEXT(0, 60+(rnd() & 63)); } }
      break;
    case K_SHIELDER:                                      /* the shield comes down when it shoots */
      if (e->st == 0) { if (!(((tick >> 2)+ei) & 3)) turn1(); if (e->c) head(e->dir << 3, s); else stroll(s); if (!e->t && e->c && pd < 116 && !((((pa+4) >> 3)-e->dir) & 7)) { NEXT(1, 26); e->flags &= ~F_PLATE; } }
      else if (e->st == 1) { if (!e->t) { NEXT(2, 4); e->a = 3; halt(); } }
      else if (e->st == 2 && !e->t) { if (e->a) { e->a--; fan(3, 5, 30); sfx(S_BREACH); e->t = 20; } else { e->flags |= F_PLATE; NEXT(0, 90); } }
      break;
    case K_DRONE:                                         /* draws its line first: step off it */
      if (e->st == 0) { circle(54, 96, s); if (!e->t && e->c && pd < 150) { NEXT(1, 44); e->a = pa; sfx(S_LOCK); } }
      else if (e->st == 1) {
        if (e->t > 20) { e->a = pa; face(pa); }
        for (i = 2; i; i--) { a = 12+(vrnd() & 63); fx_new(X_SPARK, x+mul6(SX(e->a), a), y-8+mul6(SY(e->a), a), 3, 0); }
        if (!e->t) { NEXT(2, 12); halt(); for (i = 0; i != 3; i++) shoot(1, x+(SX(e->a) >> 3)*i, y-8+(SY(e->a) >> 3)*i, e->a, 84); sfx(S_RAIL); }
      }
      else if (e->st == 2 && !e->t) { e->b++; NEXT(0, 70+(rnd() & 31)); }
      break;
    case K_PRIEST:                                        /* nothing near it dies while it sings */
      if (!(((tick >> 2)+ei) & 7)) for (i = 0; i != NE; i++) if (i != ei && er[i] && !(en[i].flags & F_BOSS) && dist8(x, y, ex[i], ey[i]) < 66) { ward[i] = 12; if (vrnd() & 1) fx_new(X_ZAP, (x+ex[i]) >> 1, (y-10+ey[i]) >> 1, 5, ang_to(x, y-10, ex[i], ey[i])); }
      if (e->st == 0) {
        circle(84, 130, s);
        if (pd < 44 && !(e->tag & 128) && !e->a) { for (i = 12; i; i--) { c = rnd(); if (free_c(c)) { u8 q = dist8((c << 4)+8, (c & 0xF0)+10, px, py); if (q > 80 && q < 150) { fx_new(X_RING, x, y-8, 12, 0); place(c); fx_new(X_RING, x, y-8, 12, 0); sfx(S_PHASE); e->a = 40; break; } } } }
        if (e->a) e->a--; if (!e->t && e->c) NEXT(1, 26);
      }
      else if (e->st == 1) { face(pa); if (!e->t) { fan(hard ? 4 : 2, 9, 18); sfx(S_SPIT); halt(); NEXT(2, 14); } }
      else if (e->st == 2 && !e->t) NEXT(0, 90+(rnd() & 31));
      break;
    case K_BRUTE:                                         /* near: the fists; far: it runs you down */
      if (e->st == 0) {
        if (!(((tick >> 2)+ei) & 3)) { a = ((way()+4) >> 3) & 7; if (a != e->dir) e->dir = ((a-e->dir) & 7) < 4 ? (e->dir+1) & 7 : (e->dir-1) & 7; head(e->dir << 3, s); }
        if (!e->t && e->c) { if (pd < 48) { NEXT(1, 34); e->a = 255; sfx(S_ROAR); } else if (pd < 130 && (((pa+4) >> 3) & 7) == e->dir) { NEXT(1, 40); e->a = pa; sfx(S_ROAR); } }
      }
      else if (e->st == 1) { if (!e->t) { if (e->a == 255) { halt(); NEXT(2, 16); ringof(hard ? 16 : 12, e->b++, 24); quake(7); sfx(S_STOMP); fx_new(X_RING, x, y-2, 14, 0); splat(x-14, y); splat(x+14, y); if (pd < 34) marine_hurt(prey == pl ? 0 : 1, 2, pa); } else { NEXT(2, 54); head(e->a, 40); } } }
      else if (e->st == 2) { if (e->a != 255 && !(e->t & 4)) { quake(1); fx_new(X_SMOKE, x, y, 10, 0); } if (hitwall && e->a != 255) { e->stun = 80; quake(7); sfx(S_STOMP); NEXT(0, 60); } else if (!e->t) NEXT(3, 40); }
      else if (!e->t) NEXT(0, 40);
      break;
    case K_NEST:                                          /* makes more of them until it is gone */
      halt();
      if (e->st == 0 && !e->t && en_n < 9) NEXT(1, 30);
      if (e->st == 1 && !e->t) { s = nest_k[rndn(3)]; for (i = 0; i != 5; i++) { a = x+nx_[(i+e->b) & 3]; c = y+ny_[(i+e->b) & 3]; if (i == 4) { a = x; c = y; } if (free_c((c & 0xF0) | (a >> 4))) break; } if (i != 5) alien_new(s, a, c); e->b++; sfx(S_SPAWN); NEXT(2, 12); }
      if (e->st == 2 && !e->t) NEXT(0, hard ? 110 : 170);
      break;
    case K_SAPPER:                                        /* runs, blinks, blows up, and takes its friends along */
      if (e->st == 0) { a = way()+(SX((tick << 1)+e->b) >> 3); head(a, s); face(a); if (pd < 24) { NEXT(1, 22); sfx(S_ALARM); } }
      else if (e->st == 1) { if (e->t & 4) e->flash = 1; if (!e->t) hurt_me(255, H_ALL); }
      break;
  }
}

/* everyone moves every frame; each alien thinks every fourth frame and looks what it touches two tick later */
FN void think(void) {
  if (e->flash) e->flash--;
  if (e->st == 250) { if (e->t > 4) { e->t -= 4; if (e->t & 4) fx_new(X_SMOKE, x+(vrnd() & 7)-4, y, 10, 0); } else { e->st = 0; e->t = 10+(rnd() & 15); er[ei] = e->r; ex[ei] = x; ey[ei] = y-(e->r >> 1); } return; }
  prey = pl+lead; if (co) { prey = pl; if (pl[0].act >= A_DOWN || (pl[1].act < A_DOWN && dist8(x, y, PXH(pl+1), PYH(pl+1)) < dist8(x, y, PXH(pl), PYH(pl)))) prey = pl+1; }
  px = PXH(prey); py = PYH(prey); if (e->shock) e->shock--; if (ward[ei]) ward[ei]--; e->want = 0; et[ei] = 0;
  if (e->burn) { e->burn -= 4; if (!(e->burn & 12)) { if (e->burn & 16) fx_new(X_STEAM, x, y-8, 8, 1); hurt_me(2, H_FIRE | H_ALL); if (!e->kind) return; } }
  if (e->cold) { if (e->cold > 92) { e->cold -= 2; return; } e->cold = e->cold > 90 || e->cold < 2 ? 0 : e->cold-2; }
  if (e->stun) { e->stun = e->stun > 4 ? e->stun-4 : 0; if (e->flags & F_HEAVY) e->vx = e->vy = 0; else { e->vx /= 2; e->vy /= 2; e->want = 1; } return; }
  pd = dist8(x, y, px, py); pa = ang_to(x, y, px, py); hitwall = e->d; e->d = 0;
  if (!((u8)((tick >> 2)+(ei >> 2)) & 3)) {
    u8 k = (y & 0xF0) | (x >> 4); e->c = see(x, y, px, py);
    if ((cm[k] & C_WALK) && !(e->flags & (F_FLY | F_HID)) && e->kind != K_EEL) { u8 i; static const u8 nb[4] = { 1, 255, 16, 240 }; for (i = 0; i != 4; i++) if (free_c(k+nb[i])) { place(k+nb[i]); break; } }      /* it stands in something */
  }
  ai(); if (!e->kind) return; if (e->flags & F_FLY) keep_in();
  if (mv_[e->st & 3]) e->want = e->cold ? 2 : 1;
  if (!e->stun && er[ei] && kd[e->kind-1].dmg) et[ei] = e->r;
}
/* the picture and colours it needs */
static const u8 z_b[5] = { 2, 4, 8, 12, 16 };           /* blocks a picture */
FN void look(void) {
  u8 f, n, a, q; u16 src; const far_t *p;
  if ((e->flags & F_HID) && (er[ei] == 0 || (((tick >> 2)+ei) & 7))) { e->at = 0; return; }
  n = e->sz ? 6 : 4;
  if (e->stun || e->cold > 90) f = n+2; else if (e->st == 1) f = n; else if (e->st == 2) f = n+1;
  else { a = e->vx; if (a & 128) a = -a; q = e->vy; if (q & 128) q = -q; q = e->an+((a+q) << 1); f = q >> 4; if (f >= n) { q -= n << 4; f -= n; if (f >= n) { f = 0; q = 0; } } e->an = q; }
  q = e->dir; if (q) f += n == 6 ? (q << 3)+q : (q << 3)-q;
  if (f != e->shown) {
    n = z_b[e->sz];
    if (vq_left > n+20) {
      p = alien_art+e->kind-1; a = p->bank; src = (u16)p->p;
      if (n > 8) { a += f >> 6; src += (u16)(f & 63) << 8; } else if (n == 2) src += (u16)f << 5; else if (n == 4) src += (u16)f << 6; else src += (u16)f << 7;
      vq(a, src, 0x8001+((u16)e->tile << 4), n); e->shown = f;
    } else if (e->shown == 255) return;
  }
  a = e->pal | 8; if (e->flash) a = 10; else if (e->cold > 90 || e->shock) a = 12; else if (e->burn & 8) a = 11; else if (ward[ei] & 4) a = 12;
  if (e->st == 250 && e->t > 5) a = 0;
  e->at = a;
}
#undef e
void apart(u8 i, u8 j) { alien *a = en+i; i8 sx, sy; if (a->flags & F_HEAVY) return; sx = a->vx; sy = a->vy; j = ang_to(ex[j], ey[j], ex[i], ey[i]); a->vx = SX(j); a->vy = SY(j); alien_go(a); a->vx = sx; a->vy = sy; }
void bite(u8 i, u8 m) { marine_hurt(m, en[i].kind == K_GIANT ? 1+hard : kd[en[i].kind-1].dmg, ang_to(ex[i], ey[i], PXH(pl+m), PYH(pl+m)-3)); }
/* a burst whose turn has come: 0 a charge, 1 spores */
FN void burst_next(void) {
  u8 i, r, bx = bqx[0], by = bqy[0], k = bqk[0]; bqn--; for (i = 0; i != bqn; i++) { bqx[i] = bqx[i+1]; bqy[i] = bqy[i+1]; bqk[i] = bqk[i+1]; }
  if (!k) { blast(bx, by, 30, 40, 0); r = 30; }
  else { x = bx; y = by+6; ringof(8, rnd(), 16); fx_new(X_RING, bx, by, 14, 0); sfx(S_BIGGORE); r = 24; for (i = 0; i != NE; i++) if (er[i] && dist8(bx, by, ex[i], ey[i]) < 40) alien_hit(i, 18, ang_to(bx, by, ex[i], ey[i]), H_ALL | H_PUSH); }
  for (i = 0; i != 2; i++) if (dist8(bx, by, PXH(pl+i), PYH(pl+i)-6) < r) marine_hurt(i, 1, ang_to(bx, by, PXH(pl+i), PYH(pl+i)-6));
}
void aliens_clear(void) BANKED { u8 i; for (i = 0; i != NE; i++) if (en[i].kind) { if (en[i].kind != K_GIANT) cell_free(en[i].cell, z_n[en[i].sz]); en[i].kind = 0; er[i] = et[i] = 0; } en_n = bqn = 0; }
void aliens_step(void) BANKED {
  u8 i; alien *p; marine *q = pl;
  if (bqn) { if (bqt) bqt--; else { bqt = 4; burst_next(); } }
  aliens_move();
  for (ei = tick & 3, p = en+ei; ei < NE; ei += 4, p += 4) if (p->kind && p->kind != K_GIANT) { copy32(p, &E); x = E.x >> 8; y = E.y >> 8; think(); if (E.kind) { look(); copy32(&E, p); } }
  for (i = 4; i != 8; i += 2, q++) { box[i] = PXH(q); box[i+1] = q->act < A_DOWN && !q->inv ? PYH(q)-3 : 0; }
  aliens_touch();
}

void shots_step(void) BANKED {
  u8 i, j, a, b; shot *s = sh; marine *q = pl;
  for (i = 0; i != 2; i++, q++) { box[i << 1] = PXH(q); box[(i << 1)+1] = q->act == A_RUN && !q->inv ? PYH(q)-8 : 240; }
  shots_fly(); if (!sh_ev) return;
  for (i = 0; i != NS; i++, s++) if (s->k & 0xE0) {
    a = s->x >> 8; b = s->y >> 8;
    if (s->k & 0x80) fx_new(X_SPARK, a, b, 5, 1); else { j = s->k & 0x40 ? 0 : 1; marine_hurt(j, 1, ang_to(a, b, PXH(pl+j), PYH(pl+j)-8)); }
    s->k = 0;
  }
}
