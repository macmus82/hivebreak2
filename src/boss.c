#pragma bank 8
#include "hb.h"
#include "snd.h"
/* The giants. Their pictures are laid into the room's map, first out of sight and then in one go; what they do is below. */
u8 bo_on, bo_f, bo_x, bo_y, bo_sf, bo_sx, bo_sy; i16 bo_hp, bo_max;      /* wanted picture and place (in tiles); the ones on the screen */
static u8 fs, ph, k, n, nf, nx, ny, buf, r0, head[19], who; static const u8 *fa;
static const far_t *film; static const u8 *film_n;
static u8 st, t, i_, hold, side, flashing, hurt, rage, mood; static const u8 *seq; static u16 pain;
static u8 bx, by, px, py;                                       /* the giant's middle on the ground; the prey */
u8 boss_bar;

/* where the giant can be hit follows the picture that can be seen */
FN void parts(void) {
  u8 i; u8 *p = head+1; alien *e = en;
  for (i = 0; i != 6; i++, p += 3, e++) if (e->kind == K_GIANT) { ex[i] = (bo_sx << 3)+p[0]; ey[i] = (bo_sy << 3)+p[1]; er[i] = p[2]; e->x = (u16)ex[i] << 8; e->y = (u16)ey[i] << 8; et[i] = i == 1 ? 0 : p[2] > 4 ? p[2]-2 : 0; }
}
void film_step(void) BANKED {
  u8 c;
  if (!fs) {
    if (bo_f == bo_sf && bo_x == bo_sx && bo_y == bo_sy) return;
    nf = bo_f; nx = bo_x; ny = bo_y; fi_b = film[nf].bank; fa = film[nf].p; n = film_n[nf]; copy_far(fi_b, fa+((u16)n << 4), head, 19);
    fi_p = (u16)fa+((u16)n << 4)+19; k = 0; ph = 0; buf ^= 8; r0 = bo_sy < ny ? bo_sy : ny; if (r0 > 11) r0 = 11; fs = 1;
  }
  if (fs == 1) {
    c = vq_left > 34 ? vq_left-28 : 0; if (c > 46) c = 46; if (c > n-k) c = n-k;
    if (c) { vq(fi_b, (u16)fa+((u16)k << 4), (0x9000+((u16)k << 4)) | (buf ? 1 : 0), c); k += c; }
    if (ph == 0) wcopy(MT+((u16)r0 << 5), BMT, 34); else if (ph == 1) wcopy(MA+((u16)r0 << 5), BMA, 34); else if (ph == 2) { fi_x = nx; fi_r = ny-r0; fi_h = 15; fi_or = buf; film_lay(); }
    if (ph < 3) ph++; if (k == n && ph == 3) fs = 2; return;
  }
  if (vq_left < 74) return;
  vq(1, BMT, (0x9800+((u16)r0 << 5)) | 2, 34); vq(1, BMA, (0x9800+((u16)r0 << 5)) | 3, 34); bo_sf = nf; bo_sx = nx; bo_sy = ny; fs = 0; parts();
}

/* ---------------------------------------------------------------- sequences: picture, frames it stays; 255 ends, 254 starts again */
#define H(a) HARROWER_##a
static const u8 q_rise[] = { H(DIE)+4,30, H(DIE)+3,12, H(DIE)+2,10, H(DIE)+1,8, H(DIE),8, H(SPIT),6, H(SPIT)+2,50, H(IDLE),6, 255 };
static const u8 q_idle[] = { H(IDLE),6, H(IDLE)+1,6, H(IDLE)+2,6, H(IDLE)+3,6, 255 };
static const u8 q_slamL[] = { H(SLAML),8, H(SLAML)+1,26, H(SLAML)+2,4, H(SLAML)+3,5, H(SLAML)+4,44, H(SLAML)+5,8, 255 };
static const u8 q_slamR[] = { H(SLAMR),8, H(SLAMR)+1,26, H(SLAMR)+2,4, H(SLAMR)+3,5, H(SLAMR)+4,44, H(SLAMR)+5,8, 255 };
static const u8 q_spit[] = { H(SPIT),8, H(SPIT)+1,8, H(SPIT)+2,20, H(SPIT)+3,14, H(SPIT)+2,14, H(SPIT)+3,14, H(SPIT)+2,14, H(SPIT),8, 255 };
static const u8 q_stun[] = { H(DIE),6, H(STUN),10, H(STUN)+1,10, H(STUN)+2,10, H(STUN),10, H(STUN)+1,10, H(STUN)+2,10, H(STUN),10, H(STUN)+1,10, H(STUN)+2,10, H(STUN),10, H(STUN)+1,10, H(STUN)+2,10, H(DIE),8, H(SPIT),8, 255 };
static const u8 q_die[] = { H(STUN),20, H(DIE),20, H(DIE)+1,24, H(DIE)+2,24, H(DIE)+3,24, H(DIE)+4,60, 255 };
enum { B_RISE, B_IDLE, B_SIDE, B_FWD, B_BACK, B_SLAM, B_SPIT, B_STUN, B_DIE, B_GONE };
FN void begin(u8 s, const u8 *q) { st = s; seq = q; i_ = 255; hold = 0; t = 0; }
/* goes on to the next picture when it is time and the last one is on the screen. 1: a new one has begun, 2: over */
FN u8 roll(void) { if (hold) { hold--; return 0; } if (fs || bo_f != bo_sf) return 0; i_++; if (seq[i_ << 1] == 255) return 2; bo_f = seq[i_ << 1]; hold = seq[(i_ << 1)+1]; return 1; }
FN void walk(u8 s, u8 d, u8 steps) { st = s; side = d; t = steps; i_ = 0; hold = 0; }

FN void burst(u8 x, u8 y, u8 num, u8 v, u8 a) { u8 s = 64/num; while (num) { shoot(1, x, y, a, v); a += s; num--; } }
void boss_start(u8 w) BANKED {
  u8 i; alien *e = en; who = w; film = film_harrower; film_n = film_harrower_n; bo_on = 1; bo_sf = 255; bo_x = 6; bo_y = 4; bo_sx = 6; bo_sy = 4; fs = 0; buf = 8;
  bo_max = hard ? 2200 : 1700; if (co) bo_max += bo_max >> 1; bo_hp = bo_max; pain = 0; rage = 0; hurt = 0; mood = 0;
  for (i = 0; i != 6; i++, e++) { memset(e, 0, sizeof(alien)); e->kind = K_GIANT; e->flags = F_BOSS | F_HEAVY | F_GHOST; er[i] = 0; }
  begin(B_RISE, q_rise); bo_f = q_rise[0]; boss_bar = 44; hud_new = 1;
}
FN void ghost(u8 on) { u8 i; for (i = 0; i != 6; i++) en[i].flags = on ? F_BOSS | F_HEAVY | F_GHOST : F_BOSS | F_HEAVY; }
FN u8 open_(void) { return st == B_SPIT || st == B_STUN; }
void boss_hit(u8 p, u8 dmg, u8 ang, u8 how) BANKED {
  u8 b;
  if (st == B_DIE || st == B_GONE || st == B_RISE) return;
  if (how & H_BLAST) dmg >>= 1;                                /* a blast reaches several parts at once */
  if (p == 2 || p == 3) { if (!(how & H_ALL)) { if (!(frames & 3)) fx_new(X_SPARK, ex[p]-(SX(ang) >> 2), ey[p]-(SY(ang) >> 2), 5, 0); sfx(S_CLINK); return; } dmg >>= 1; }
  else if (p < 2) { if (open_()) dmg += dmg; else dmg = (dmg+1) >> 1; }
  else { if (st == B_SLAM) { dmg += dmg >> 1; pain += dmg; } pain += dmg; }
  if (!dmg) dmg = 1;
  if (!(how & H_FIRE) || !(frames & 7)) { sfx(S_HIT); if (!flashing) flashing = 3; }
  bo_hp -= dmg; if (bo_hp < 0) bo_hp = 0;
  b = (u16)((u16)bo_hp*11 >> 2)/(u8)((u16)bo_max >> 4); if (b > 44) b = 44; if (!b && bo_hp) b = 1; if (b != boss_bar) { boss_bar = b; hud_new = 1; }
  if (!bo_hp) { ghost(1); begin(B_DIE, q_die); song(0); sfx(S_SHRIEK); quake(20); flash(3, 6); slow_t = 60; }
  else if (pain > 260 && st != B_STUN) { pain = 0; begin(B_STUN, q_stun); sfx(S_SHRIEK); quake(10); flash(3, 4); }
}
FN void choose(void) {
  u8 dx = px > bx ? px-bx : bx-px, r = rnd();
  if (!rage && bo_hp < bo_max >> 1) { rage = 1; sfx(S_HUGE); quake(12); flash(6, 20); begin(B_SPIT, q_spit); return; }
  if (mood && dx < 56) { mood--; if (r < 100 && py > by+70 && bo_y < 8) { walk(B_FWD, 0, 8); return; } begin(B_SLAM, px < bx ? q_slamL : q_slamR); return; }
  if (dx > 24) { side = px > bx; if ((side && bo_x < 11) || (!side && bo_x > 2)) { mood = 2; walk(B_SIDE, side, 8); return; } }
  if (r < 90 || !mood) { mood = 2; begin(B_SPIT, q_spit); sfx(S_ROAR); } else begin(B_SLAM, px < bx ? q_slamL : q_slamR);
}
void boss_step(void) BANKED {
  u8 r, x, y; marine *q = pl+cur;
  if (!bo_on) return;
  if (co) { u8 o = pl[0].act >= A_DOWN || (pl[1].act < A_DOWN && dist8(bx, by, PXH(pl+1), PYH(pl+1)) < dist8(bx, by, PXH(pl), PYH(pl))); q = pl+o; }
  px = PXH(q); py = PYH(q); bx = (bo_sx << 3)+72; by = (bo_sy << 3)+60;
  if (flashing) { flashing--; if (flashing == 2) { copy_far(room_bank, (u8 *)0x6C10, bgp+24, 32); pal_new |= P_BG; } else if (!flashing) { copy_far(room_bank, (u8 *)(0x6300+((u16)light_st << 6)+24), bgp+24, 32); pal_new |= P_BG; } }
  if (st > B_RISE && st < B_STUN && !(frames & (rage ? 31 : 63))) { x = ex[1]; y = ey[1]; shoot(1, x, y, ang_to(x, y, px, py-8), 34); fx_new(X_MUZ, x, y, 3, 0); sfx(S_RIFLE); }      /* the wreck's gun still works */
  if (rage && en_n < 3 && !(frames & 255)) alien_new(K_MITE, bx, by+36);
  if (st == B_SIDE || st == B_FWD || st == B_BACK) {           /* eight pictures of four pixels; every fourth one the canvas moves two tiles */
    if (hold) { hold--; return; } if (fs || bo_f != bo_sf || bo_x != bo_sx || bo_y != bo_sy) return;
    if (!t) { if (st == B_FWD) { begin(B_SLAM, px < bx ? q_slamL : q_slamR); return; } if (bo_y > 5) { walk(B_BACK, 0, 8); return; } begin(B_IDLE, q_idle); return; }
    r = 8-t; t--; if (!(t & 3)) { quake(2); sfx(S_STOMP); }
    if (st == B_SIDE) { if (side) { if (r == 4) bo_x += 2; bo_f = H(SIDE)+r; } else { if (r == 0 || r == 4) bo_x -= 2; bo_f = H(SIDE)+7-r; } if (!t && side) bo_x += 0; }
    else if (st == B_FWD) { if (r == 4) bo_y += 2; bo_f = H(FWD)+r; } else { if (r == 0 || r == 4) bo_y -= 2; bo_f = H(FWD)+7-r; }
    if (!t) { if (st == B_SIDE && side) { bo_x += 2; bo_f = H(IDLE); } else if (st == B_FWD) { bo_y += 2; bo_f = H(IDLE); } }
    hold = rage ? 0 : 1; return;
  }
  r = roll();
  switch (st) {
    case B_RISE: if (r == 1) { quake(6); fx_new(X_SMOKE, bx+(vrnd() & 63)-32, by+(vrnd() & 15), 16, 0); if (i_ == 1) sfx(S_BIGBOOM); if (i_ == 6) { sfx(S_HUGE); quake(16); flash(3, 4); } } if (r == 2) { ghost(0); begin(B_IDLE, q_idle); } break;
    case B_IDLE: if (r == 2) choose(); break;
    case B_SLAM:
      if (r == 1 && i_ == 1) { sfx(S_WARN); }
      if (r == 1 && i_ == 3) { x = ex[4]; y = ey[4]+12; if (seq == q_slamR) { x = ex[5]; y = ey[5]+18; } burst(x, y, rage ? 16 : 10, 22, rnd() & 7); quake(12); sfx(S_SLAM); fx_new(X_BOOM, x, y, 0, 0); if (dist8(x, y, px, py) < 26) marine_hurt(q-pl, 2, ang_to(x, y, px, py)); }
      if (r == 2) begin(B_IDLE, q_idle); break;
    case B_SPIT:
      if (i_ > 1 && i_ < 7 && !(frames & (rage ? 7 : 11))) { x = ex[0]; y = ey[0]+8; r = ang_to(x, y, px, py)+(SX(t << 2) >> 2); shoot(1, x, y, r, 26); if (rage) shoot(1, x, y, r+12, 22), shoot(1, x, y, r-12, 22); t += 3; if (!(t & 7)) sfx(S_SPIT); }
      if (r == 2) begin(B_IDLE, q_idle); break;
    case B_STUN: if (r == 2) { mood = 0; begin(B_IDLE, q_idle); } if (!(frames & 15)) fx_new(X_STEAM, ex[1]+(vrnd() & 15)-8, ey[1], 20, 1); break;
    case B_DIE:
      if (!(frames & 7)) { fx_new(X_BOOM, bx+(vrnd() & 63)-32, by-40+(vrnd() & 63), 0, 0); sfx(S_BOOM); quake(6); }
      if (r == 2) { u8 i; sfx(S_BIGBOOM); quake(30); flash(3, 10); for (i = 0; i != 6; i++) { en[i].kind = 0; er[i] = et[i] = 0; } st = B_GONE; boss_bar = 0; hud_new = 1; bo_on = 0; say("HARROWER", 200); }
      break;
  }
}
