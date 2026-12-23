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
  a->cell = c; a->sz = q->sz; a->pal = q->pal; a->r = q->r; a->flags = q->flags; a->shown = 255; a->tile = c << 1; a->st = 250; a->t = 26; a->b = rnd(); er[i] = et[i] = 0; en_n++;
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
  if (a->cold > 90) { bullet *b = bu; u8 k = 0; sfx(S_SHATTER); for (n = 0; n != NB && k < 6; n++, b++) if (!b->k) { b->k = B_SHARD; b->x = (u16)bx << 8; b->y = (u16)by << 8; b->vx = SX(k*11+5); b->vy = SY(k*11+5); b->t = 14; b->dmg = 12; b->own = cur; b->hits = 1; b->last = i; b->a = k*11+5; b->tile = T_SHARD; b->at = 4; b->ev = 0; k++; } }
  if (combo < 99) combo++; combo_t = 150; hud_new = 1; drop(bx, by); gone(i);
}

void alien_hit(u8 i, u8 dmg, u8 ang, u8 how) BANKED {
  alien *a = en+i; u8 d, j;
  if (!er[i] || (a->flags & F_GHOST)) return;
  if (a->flags & F_BOSS) { boss_hit(i, dmg, ang, how); return; }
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
FN void keep_in(void) { if ((u8)(e->x >> 8) < 14 || (u8)(e->x >> 8) > 242) { e->x -= (i16)e->vx << 5; e->vx = -e->vx; } if ((u8)(e->y >> 8) < 14 || (u8)(e->y >> 8) > 212) { e->y -= (i16)e->vy << 5; e->vy = -e->vy; } }
FN void head(u8 a, u8 sp) { e->vx = mul6(SX(a), sp); e->vy = mul6(SY(a), sp); }
FN void face(u8 a) { e->dir = ((a+4) >> 3) & 7; }
/* the way to the prey: straight if nothing is in between, else along the flow map */
FN u8 way(void) { u8 c, f; if (e->c) return pa; c = (y & 0xF0) | (x >> 4); f = flow[c]; if (f > 7) return pa; return ang_to(x, y, ((c & 15) << 4)+8+SX(f << 3)/4, (c & 0xF0)+10+SY(f << 3)/4); }
#define NEXT(s, n) { e->st = s; e->t = n; }

void shoot(u8 k, u8 sx, u8 sy, u8 ang, u8 v) BANKED { u8 i; shot *s = sh; for (i = 0; i != NS; i++, s++) if (!s->k) { s->k = k; s->x = (u16)sx << 8; s->y = (u16)sy << 8; s->vx = mul6(SX(ang), v); s->vy = mul6(SY(ang), v); s->t = 200; return; } }
FN void fan(u8 n, u8 step, u8 v) { u8 a = pa-((n-1)*step >> 1); while (n) { shoot(1, x, y-6, a, v); a += step; n--; } }

static const u8 mv_[4] = { 1, 0, 1, 0 };                     /* states 0 and 2 move: walking and striking; 1 and 3 stand: winding up and getting over it */
FN void ai(void) {
  u8 a, s = kd[e->kind-1].sp; if (hard) s += s >> 2;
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
  }
}

/* everyone moves every frame; each alien thinks every fourth frame and looks what it touches two tick later */
FN void think(void) {
  if (e->flash) e->flash--;
  if (e->st == 250) { if (e->t > 4) { e->t -= 4; if (e->t & 4) fx_new(X_SMOKE, x+(vrnd() & 7)-4, y, 10, 0); } else { e->st = 0; e->t = 10+(rnd() & 15); er[ei] = e->r; ex[ei] = x; ey[ei] = y-(e->r >> 1); } return; }
  prey = pl+cur; if (co) { prey = pl; if (pl[0].act >= A_DOWN || (pl[1].act < A_DOWN && dist8(x, y, PXH(pl+1), PYH(pl+1)) < dist8(x, y, PXH(pl), PYH(pl)))) prey = pl+1; }
  px = PXH(prey); py = PYH(prey); if (e->shock) e->shock--; e->want = 0; et[ei] = 0;
  if (e->burn) { e->burn -= 4; if (!(e->burn & 12)) { if (e->burn & 16) fx_new(X_STEAM, x, y-8, 8, 1); copy32(e, en+ei); alien_hit(ei, 2, 0, H_FIRE | H_ALL); copy32(en+ei, e); if (!e->kind) return; } }
  if (e->cold) { if (e->cold > 92) { e->cold -= 2; return; } e->cold = e->cold > 90 || e->cold < 2 ? 0 : e->cold-2; }
  if (e->stun) { e->stun = e->stun > 4 ? e->stun-4 : 0; if (e->flags & F_HEAVY) e->vx = e->vy = 0; else { e->vx /= 2; e->vy /= 2; e->want = 1; } return; }
  pd = dist8(x, y, px, py); pa = ang_to(x, y, px, py); hitwall = e->d; e->d = 0;
  if (!((u8)((tick >> 2)+(ei >> 2)) & 3)) e->c = see(x, y, px, py);
  ai(); if (e->flags & F_FLY) keep_in();
  if (mv_[e->st & 3]) e->want = e->cold ? 2 : 1;
  if (!e->stun) et[ei] = e->r;
}
/* the picture and colours it needs */
static const u8 z_b[5] = { 2, 4, 8, 12, 16 };           /* blocks a picture */
FN void look(void) {
  u8 f, n, a, q; u16 src; const far_t *p;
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
  a = e->pal | 8; if (e->flash) a = 10; else if (e->cold > 90 || e->shock) a = 12; else if (e->burn & 8) a = 11;
  if (e->st == 250 && e->t > 5) a = 0;
  e->at = a;
}
#undef e
void apart(u8 i, u8 j) { alien *a = en+i; i8 sx, sy; if (a->flags & F_HEAVY) return; sx = a->vx; sy = a->vy; j = ang_to(ex[j], ey[j], ex[i], ey[i]); a->vx = SX(j); a->vy = SY(j); alien_go(a); a->vx = sx; a->vy = sy; }
void bite(u8 i, u8 m) { marine_hurt(m, en[i].kind == K_GIANT ? 2 : kd[en[i].kind-1].dmg, ang_to(ex[i], ey[i], PXH(pl+m), PYH(pl+m)-3)); }
void aliens_step(void) BANKED {
  u8 i; alien *p; marine *q = pl;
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
