#pragma bank 7
#include "hb.h"
#include "snd.h"
/* ---------------------------------------------------------------- everything the marines have in the air */
void blast(u8 bx, u8 by, u8 r, u8 dmg, u8 own) BANKED {
  u8 i, j, c; own;
  fx_new(X_BOOM, bx, by, 0, 0); flash(3, 3); quake(5); sfx(S_BOOM); splat(bx, by+6);
  for (i = 0; i != NE; i++) if (er[i] && dist8(bx, by, ex[i], ey[i]) < r+er[i]) alien_hit(i, dmg, ang_to(bx, by, ex[i], ey[i]), H_BLAST | H_PUSH | H_ALL);
  by -= 10; for (j = 3; j; j--) { bx -= 14; for (i = 3; i; i--) { c = (by & 0xF0) | (bx >> 4); if (cm[c] & C_PROP) prop_hit(c, dmg); bx += 14; } bx -= 28; by += 14; }
}
FN void saw_home(bullet *b) { marine *q = pl+b->own; u8 a = ang_to(b->x >> 8, b->y >> 8, PXH(q), PYH(q)-9); b->vx = mul6(SX(a), 80); b->vy = mul6(SY(a), 80); if (q->act >= A_DOWN) b->k = 0; }
/* what needs thinking: rockets, saws, balls, stuck charges, burning ground */
FN u8 spec_b(bullet *b, u8 i) {
  u8 j, c, f, bx = b->x >> 8, by = b->y >> 8, own = b->own;
  switch (b->k) {
    case B_ROD: if (!(tick & 7) && pl[own].wpn != W_ARC) b->k = 0; return 1;
    case B_PATCH:
      if (!--b->t) { b->k = 0; return 1; }
      if (!((b->t+i) & 7)) for (j = 0; j != NE; j++) if (er[j] && (u8)(ex[j]-bx+11) < 22 && (u8)(ey[j]-by+13) < 22 && !(en[j].flags & F_FLY)) alien_hit(j, 1, 0, H_FIRE | H_ALL);
      return 1;
    case B_STICK:                                         /* last: 255 in the air, 254 about to blow, 253 lying, else on that alien */
      if (b->last == 255) { b->x += (i16)b->vx << 4; b->y += (i16)b->vy << 4; by = (b->y >> 8)+6; c = (by & 0xF0) | ((u8)(b->x >> 8) >> 4); if (!--b->t || (cm[c] & C_SHOT)) { b->last = 253; b->t = 255; } else { j = scan(b->x >> 8, b->y >> 8); if (j != 255) { b->last = j; b->t = 255; } } return 1; }
      if (b->last < NE) { if (er[b->last]) { b->x = (u16)ex[b->last] << 8; b->y = (u16)ey[b->last] << 8; } else b->last = 253; }
      if (b->last == 254 && !--b->t) { b->k = 0; blast(bx, by, 24, b->dmg, own); }
      return 1;
    case B_ROCKET:
      j = b->last; if (j != 255 && !er[j]) b->last = 255; else if (j != 255 && !(b->t & 1)) { f = ang_to(bx, by, ex[j], ey[j]); c = (f-b->a) & 63; if (c) b->a = (c < 32 ? b->a+(c < 7 ? c : 7) : b->a-(64-c < 7 ? 64-c : 7)) & 63; b->vx = mul6(SX(b->a), 62); b->vy = mul6(SY(b->a), 62); }
      if (!(b->t & 3)) fx_new(X_SMOKE, bx, by, 8, 0); return 0;
    case B_SAW:
      if (b->t < 170) { marine *q = pl+own; if ((u8)(PXH(q)-bx+10) < 20 && (u8)(PYH(q)-9-by+10) < 20) { b->k = 0; if (q->streak < 5) q->streak++; sfx(S_CATCH); return 1; } if (b->t < 3) { b->t = 3; saw_home(b); } }
      return 0;
    case B_BALL:
      if (b->t & 1) {                                       /* a quarter of the shots at a time: each is steered in every eighth step, and slower at the end so that it stops in the middle */
        shot *s; j = (b->t >> 1) & 3; for (s = sh+j; j < NS; j += 4, s += 4) if (s->k && (c = dist8(bx, by, s->x >> 8, s->y >> 8)) < 60) { if (c < 7) { s->k = 0; continue; } f = ang_to(s->x >> 8, s->y >> 8, bx, by); c = c < 15 ? c << 1 : 30; s->vx = mul6(SX(f), c); s->vy = mul6(SY(f), c); }
      }
      else for (j = (b->t >> 1) & 1; j < NE; j += 2) if (er[j] && !(en[j].flags & (F_BOSS | F_HEAVY)) && dist8(bx, by, ex[j], ey[j]) < 58) { f = ang_to(ex[j], ey[j], bx, by); { u16 u = en[j].x+(i16)SX(f)*10, v = en[j].y+(i16)SY(f)*10; if ((en[j].flags & F_FLY) || !(cm[((u8)(v >> 8) & 0xF0) | ((u8)(u >> 8) >> 4)] & C_WALK)) { en[j].x = u; en[j].y = v; } }      /* not into walls */ if (!(b->t & 14)) alien_hit(j, 1, f, H_ALL); }
      return 0;
  }
  return 0;
}
FN void one(bullet *b, u8 i) {                             /* something special, or something happened to it */
  u8 j, c, f, bx, by, how, ev; u16 n;
  if (b->k > B_FROST) { bu_sp = 1; if (spec_b(b, i)) return; }
  ev = b->ev; if (!ev) { if (b->k == B_SAW) b->last = 255; return; }
  b->ev = 0; bx = b->x >> 8; by = b->y >> 8;
  if (!b->t && b->k == B_BALL) ev = 1;                  /* its last step touched a wall or an alien: it bursts all the same */
  if (ev == 1) {                                        /* its time is up */
    if (b->k == B_FLAME && !(rnd() & 7)) { b->k = B_PATCH; bu_sp = 1; b->tile = T_FLAME0; b->at = 3; b->t = 130; b->y += 0x500; return; }
    if (b->k == B_SAW) { b->t = 3; saw_home(b); return; }
    if (b->k == B_BALL) blast(bx, by, 34, b->dmg, 0); else if (b->k == B_ROCKET) blast(bx, by, 16, b->dmg, 0);
    b->k = 0; return;
  }
  if (ev == 2) {                                        /* a wall */
    c = ((by+6) & 0xF0) | (bx >> 4); f = cm[c]; if (f & C_PROP) prop_hit(c, b->dmg);
    if (b->k == B_SAW) { if (b->t > 3) { n = b->x-((i16)b->vx << 4); if (cm[((by+6) & 0xF0) | ((u8)(n >> 8) >> 4)] & C_SHOT) { b->vy = -b->vy; b->y += (i16)b->vy << 5; } else { b->vx = -b->vx; b->x += (i16)b->vx << 5; } sfx(S_CLINK); if (!--b->hits) b->t = 4; } return; }
    if (b->k == B_BALL) { b->x -= (i16)b->vx << 4; b->y -= (i16)b->vy << 4; b->vx = b->vy = 0; return; }
    if (b->k == B_ROCKET) blast(bx, by, 16, b->dmg, 0); else if (b->k < B_FLAME) fx_new(X_SPARK, bx, by, 5, 0);
    b->k = 0; return;
  }
  j = ev & 15; if (b->k == B_BALL) return; if (j == b->last && b->k != B_ROCKET) { if (!b->t) b->k = 0; return; }
  if (b->k == B_ROCKET) { b->k = 0; blast(bx, by, 16, b->dmg, 0); return; }
  how = b->k == B_FLAME ? H_FIRE : b->k == B_FROST ? H_COLD : b->k == B_SAW ? H_ALL : b->k == B_PELLET ? H_PUSH : 0;
  if (b->hits && b->k <= B_PELLET) how |= H_HAND;
  alien_hit(j, cross(j, b->own, b->dmg), b->k == B_SAW ? ang_to(bx, by, ex[j], ey[j]) : b->a, how);
  b->last = j; if (b->hits && b->t) { if (b->k != B_SAW) b->hits--; } else b->k = 0;
}
void bullets_step(void) BANKED {
  u8 l = 0, k; const u8 *q = (const u8 *)bu;                  /* bu lies at the start of a page, 16 bytes each */
  bullets_fly(); if (!bu_ev && !bu_sp) return; bu_sp = 0;
  do { k = q[l]; if (k && (k > B_FROST || q[(u8)(l | 15)])) one(bu+(l >> 4), l >> 4); l += 16; } while (l);
}
