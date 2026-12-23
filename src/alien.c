#pragma bank 4
#include "hb.h"
#include "snd.h"
/* What the aliens do, and what is done to them. */
alien en[NE]; u8 en_n; shot sh[NS]; u8 sh_n;
static alien *e; static u8 ei, x, y, px, py, pd, pa;         /* the alien being moved, where it is, and its prey */
static marine *prey;

typedef struct { u8 hp, r, sz, sp, flags, dmg, pal; } kind_t;
enum { Z_S, Z_M, Z_T, Z_L, Z_X };
static const u8 z_n[5] = { 1, 2, 4, 6, 8 };
static const kind_t kd[N_KINDS] = {
  /* mite    */ { 5, 7, Z_S, 15, 0, 1, 5 },
  /* hound   */ { 22, 9, Z_M, 20, 0, 1, 6 },
  /* spitter */ { 20, 9, Z_M, 11, 0, 1, 7 },
  /* ram     */ { 110, 13, Z_L, 9, F_PLATE | F_HEAVY, 2, 5 },
};

u8 alien_new(u8 kind, u8 ax, u8 ay) BANKED {
  u8 i, c; const kind_t *q = kd+kind-1; alien *a = en;
  for (i = 0; i != NE && a->kind; i++) a++;
  if (i == NE) return 255;
  c = cell_get(z_n[q->sz]); if (c == 255) return 255;
  memset(a, 0, sizeof(alien)); a->kind = kind; a->x = (u16)ax << 8; a->y = (u16)ay << 8; a->hp = q->hp; if (hard) a->hp += a->hp >> 2; if (co) a->hp += a->hp >> 1;
  a->cell = c; a->sz = q->sz; a->pal = q->pal; a->r = q->r; a->flags = q->flags; a->shown = 255; a->st = 250; a->t = 26; a->b = rnd(); er[i] = 0; en_n++;
  return i;
}
static void gone(u8 i) { alien *a = en+i; cell_free(a->cell, z_n[a->sz]); a->kind = 0; er[i] = 0; en_n--; }

static void drop(u8 a, u8 b) {
  u8 i, r = rnd(); item *q = it;
  if (r > 40) return;
  for (i = 0; i != NP; i++, q++) if (!q->k) { q->k = r < 9 ? I_MED : I_CORE; q->x = a; q->y = b+5; q->t = 255; q->a = 0; return; }
}
static u8 deep;
static void die(u8 i, u8 ang) {
  alien *a = en+i; u8 bx = ex[i], by = ey[i], n;
  if (a->flags & F_MACH) { fx_new(X_BOOM, bx, by, 0, 0); sfx(S_BOOM); splat(bx, by+4); }
  else {
    fx_new(X_GORE, bx, by, 12, a->pal); splat(bx, by+4); splat(bx+(SX(ang) >> 3), by+4+(SY(ang) >> 3)); if (a->sz > Z_M) { splat(bx-9, by+8); splat(bx+9, by); splat(bx, by-6); fx_new(X_GORE, bx-8, by+4, 14, a->pal); fx_new(X_GORE, bx+8, by-4, 16, a->pal); quake(4); }
    sfx(a->sz > Z_M ? S_BIGGORE : S_GORE);
  }
  if (a->cold > 90) { bullet *b = bu; u8 k = 0; sfx(S_SHATTER); for (n = 0; n != NB && k < 6; n++, b++) if (!b->k) { b->k = B_SHARD; b->x = (u16)bx << 8; b->y = (u16)by << 8; b->vx = SX(k*11+5); b->vy = SY(k*11+5); b->t = 14; b->dmg = 12; b->own = cur; b->hits = 1; b->last = i; b->a = k*11+5; k++; } }
  if (combo < 99) combo++; combo_t = 150; hud_new = 1; drop(bx, by); gone(i);
}

void alien_hit(u8 i, u8 dmg, u8 ang, u8 how) BANKED {
  alien *a = en+i; u8 d, j;
  if (!er[i] || (a->flags & F_GHOST)) return;
  if ((a->flags & F_PLATE) && !(how & H_ALL) && !a->stun && a->cold < 91) {
    d = (ang-(a->dir << 3)-32) & 63;
    if (d < 13 || d > 51) { fx_new(X_SPARK, ex[i]-(SX(ang) >> 3), ey[i]-(SY(ang) >> 3), 5, 0); sfx(S_CLINK); return; }
    if (d > 19 && d < 45) dmg += dmg;
  }
  if (a->cold > 90 && !(how & (H_COLD | H_FIRE))) dmg += dmg;
  if (how & H_FIRE) { if (a->burn < 90) a->burn = 96; a->cold = 0; }
  if (how & H_COLD) { a->burn = 0; if (a->cold < 91) { a->cold += a->flags & F_HEAVY ? 3 : 8; if (a->cold > 90) { a->cold = 230; sfx(S_FREEZE); } } }
  if (how & H_ZAP) {
    if (!(a->flags & (F_HEAVY | F_BOSS))) a->stun = 14;
    a->shock = 10;
    if (!deep) { deep = 1; for (j = 0; j != NE; j++) if (j != i && er[j] && !en[j].shock && dist8(ex[i], ey[i], ex[j], ey[j]) < 40) { fx_new(X_ZAP, (ex[i]+ex[j]) >> 1, (ey[i]+ey[j]) >> 1, 5, ang_to(ex[i], ey[i], ex[j], ey[j])); alien_hit(j, (dmg >> 1)+1, ang, H_ZAP | H_ALL); break; } deep = 0; }
  }
  if ((how & H_PUSH) && !(a->flags & (F_HEAVY | F_BOSS))) { a->vx = SX(ang) >> 1; a->vy = SY(ang) >> 1; if (a->stun < 8) a->stun = how & H_ALL ? 24 : 8; }
  if (!(how & H_FIRE) || !(frames & 7)) { if (dmg > 2) sfx(S_HIT); a->flash = 3; }
  a->hp -= dmg; if (a->hp <= 0) die(i, ang);
}

/* ---------------------------------------------------------------- moving about */
static u8 hitwall;
static void go(void) {
  u16 n; u8 c, q = e->r >> 1; hitwall = 0;
  if (e->vx) { n = e->x+((i16)e->vx << 4); c = n >> 8; c = e->vx > 0 ? c+q : c-q; if (cm[(y & 0xF0) | (c >> 4)] & C_WALK && !(e->flags & F_FLY)) hitwall = 1; else e->x = n; }
  if (e->vy) { n = e->y+((i16)e->vy << 4); c = n >> 8; c = e->vy > 0 ? c+2 : c-4; if (cm[(c & 0xF0) | (x >> 4)] & C_WALK && !(e->flags & F_FLY)) hitwall |= 2; else e->y = n; }
  if (e->flags & F_FLY) { if ((e->x >> 8) < 14 || (e->x >> 8) > 242) e->x -= (i16)e->vx << 5; if ((e->y >> 8) < 14 || (e->y >> 8) > 212) e->y -= (i16)e->vy << 5; }
}
static void head(u8 a, u8 sp) { e->vx = mul6(SX(a), sp); e->vy = mul6(SY(a), sp); }
static void face(u8 a) { e->dir = ((a+4) >> 3) & 7; }
/* the way to the prey: straight if nothing is in between, else along the flow map */
static u8 way(void) { u8 c, f; if (e->c) return pa; c = (y & 0xF0) | (x >> 4); f = flow[c]; if (f > 7) return pa; return ang_to(x, y, ((c & 15) << 4)+8+SX(f << 3)/4, (c & 0xF0)+10+SY(f << 3)/4); }
#define NEXT(s, n) { e->st = s; e->t = n; }

void shoot(u8 k, u8 sx, u8 sy, u8 ang, u8 v) BANKED { u8 i; shot *s = sh; for (i = 0; i != NS; i++, s++) if (!s->k) { s->k = k; s->x = (u16)sx << 8; s->y = (u16)sy << 8; s->vx = mul6(SX(ang), v); s->vy = mul6(SY(ang), v); s->t = 200; return; } }
static void fan(u8 n, u8 step, u8 v) { u8 a = pa-((n-1)*step >> 1); while (n) { shoot(1, x, y-6, a, v); a += step; n--; } }

static void ai(void) {
  u8 a, s = kd[e->kind-1].sp; if (hard) s += s >> 2;
  if (e->t) e->t--;
  switch (e->kind) {
    case K_MITE:
      if (e->st == 0) { if (!((frames+ei) & 3)) { a = way()+(SX((frames << 1)+e->b) >> 4); head(a, s); face(a); } go(); if (pd < 26 && !e->t && e->c) { NEXT(1, 12); face(pa); } }
      else if (e->st == 1) { if (!e->t) { NEXT(2, 14); head(pa, 38); } }
      else { go(); if (!e->t) NEXT(0, 40); }
      break;
    case K_HOUND:
      if (e->st == 0) { if (!((frames+ei) & 3)) { a = way(); if (e->c && pd < 90) a += e->b & 1 ? 9 : -9; head(a, s); face(a); } go(); if (pd < 76 && e->c && !e->t) { NEXT(1, 20); sfx(S_POUNCE); } }
      else if (e->st == 1) { face(pa); if (!e->t) { NEXT(2, 17); head(pa, 48); } }
      else if (e->st == 2) { go(); if (!e->t || hitwall) NEXT(3, 26); }
      else if (!e->t) { e->b++; NEXT(0, 50+(rnd() & 31)); }
      break;
    case K_SPITTER:
      if (e->st == 0) { if (!((frames+ei) & 7)) { a = way(); if (e->c) { face(pa); if (pd < 58) a += 32; else if (pd < 96) a += e->b & 1 ? 16 : -16; } else face(a); head(a, s); } go(); if (hitwall) e->b++; if (pd < 130 && e->c && !e->t) NEXT(1, 26); }
      else if (e->st == 1) { face(pa); if (!e->t) { fan(hard ? 5 : 3, 5, 22); sfx(S_SPIT); NEXT(2, 16); } }
      else if (!e->t) { e->b++; NEXT(0, 80+(rnd() & 63)); }
      break;
    case K_RAM:
      if (e->st == 0) { if (!((frames+ei) & 15)) { a = ((way()+4) >> 3) & 7; if (a != e->dir) e->dir = ((a-e->dir) & 7) < 4 ? (e->dir+1) & 7 : (e->dir-1) & 7; head(e->dir << 3, s); } go(); if (!e->t && e->c && pd < 120 && (((pa+4) >> 3) & 7) == e->dir) { NEXT(1, 34); e->a = pa; sfx(S_ROAR); } }
      else if (e->st == 1) { if (!e->t) { NEXT(2, 70); head(e->a, 44); } }
      else if (e->st == 2) { go(); if (!(e->t & 7)) { quake(1); fx_new(X_SMOKE, x, y, 10, 0); } if (hitwall) { e->stun = 100; quake(7); sfx(S_STOMP); NEXT(0, 60); } else if (!e->t) NEXT(0, 50); }
      break;
  }
}

void aliens_step(void) BANKED {
  u8 i, j, d;
  for (e = en, i = 0; i != NE; i++, e++) {
    if (!e->kind) continue;
    ei = i; x = e->x >> 8; y = e->y >> 8;
    if (e->flash) e->flash--;
    if (e->st == 250) { if (!--e->t) { e->st = 0; e->t = 20+(rnd() & 31); er[i] = e->r; ex[i] = x; ey[i] = y-(e->r >> 1); } else if (!(e->t & 7)) fx_new(X_SMOKE, x+(vrnd() & 7)-4, y, 10, 0); continue; }
    prey = pl+cur; if (co) { prey = pl; if (pl[0].act >= A_DOWN || (pl[1].act < A_DOWN && dist8(x, y, PXH(pl+1), PYH(pl+1)) < dist8(x, y, PXH(pl), PYH(pl)))) prey = pl+1; }
    px = PXH(prey); py = PYH(prey);
    if (e->burn) { e->burn--; if (!(e->burn & 15)) { if (e->burn & 16) fx_new(X_STEAM, x, y-8, 8, 1); alien_hit(i, 2, 0, H_FIRE | H_ALL); if (!e->kind) continue; } }
    if (e->cold) { e->cold--; if (e->cold == 91) e->cold = 0; if (e->cold > 90) { ex[i] = x; continue; } if (frames & 1) { ex[i] = x; continue; } }
    if (e->stun) { e->stun--; if ((e->vx | e->vy) && !(e->flags & F_HEAVY)) { go(); e->vx -= e->vx/8; e->vy -= e->vy/8; } }
    else {
      pd = dist8(x, y, px, py); pa = ang_to(x, y, px, py);
      if (!((frames+i) & 15)) e->c = see(x, y, px, py);
      ai();
      /* keep apart: one neighbour a frame */
      j = (i+(frames & 15)) & 15; if (j != i && er[j] && !(e->flags & F_HEAVY)) { d = e->r; if ((u8)(ex[j]-x+d) < d+d && (u8)(en[j].y/256-y+d) < d+d) { u8 q = ang_to(ex[j], en[j].y >> 8, x, y); i8 sx = e->vx, sy = e->vy; e->vx = SX(q) >> 1; e->vy = SY(q) >> 1; go(); e->vx = sx; e->vy = sy; } }
    }
    x = e->x >> 8; y = e->y >> 8; ex[i] = x; ey[i] = y-(e->r >> 1);
    if (!e->stun) for (j = 0; j != 2; j++) { marine *q = pl+j; if (q->act < A_DOWN && !q->inv && (u8)(PXH(q)-x+e->r+1) < (e->r << 1)+2 && (u8)(PYH(q)-3-ey[i]+e->r) < (e->r << 1)) marine_hurt(j, kd[e->kind-1].dmg, pa); }
  }
}

void shots_step(void) BANKED {
  u8 i, j, a, b; shot *s = sh; marine *q;
  for (i = 0; i != NS; i++, s++) {
    if (!s->k) continue;
    if (!--s->t) { s->k = 0; continue; }
    s->x += (i16)s->vx << 4; s->y += (i16)s->vy << 4; a = s->x >> 8; b = s->y >> 8;
    if (cm[((b+6) & 0xF0) | (a >> 4)] & C_SHOT) { s->k = 0; fx_new(X_SPARK, a, b, 5, 1); continue; }
    for (j = 0, q = pl; j != 2; j++, q++) if (q->act < A_DOWN && (u8)(PXH(q)-a+5) < 10 && (u8)(PYH(q)-8-b+7) < 14) { if (q->act == A_DASH || q->inv) continue; s->k = 0; marine_hurt(j, 1, ang_to(a, b, PXH(q), PYH(q)-8)); break; }
  }
}
