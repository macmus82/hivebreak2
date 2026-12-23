#pragma bank 9
#include "hb.h"
#include "snd.h"
#include "boss.h"
/* The giants of the docks, the night train, the hospital and the glasshouse. */
#define FAR_X(a, b) ((a) > (b) ? (a)-(b) : (b)-(a))
/* walking: four pictures of four pixels each, the canvas moves with every second one. 1 when it is over */
FN u8 stride(u8 base) {
  u8 r; if (hold) { hold--; return 0; } if (MOVING) return 0;
  if (!t) { if (side) bo_x++; else bo_x--; return 1; }
  r = i_++ & 3; t--; if (!(r & 1) && i_ != 1) { if (side) bo_x++; else bo_x--; } bo_m = !side; bo_f = base+r; return 0;
}
/* begins to walk towards the prey, as far as there is room; 0 when it is near enough or can't */
FN u8 go(u8 x0, u8 x1, u8 near, u8 most) {
  u8 d = FAR_X(px, bx), n; if (d < near) return 0; side = px > bx; n = side ? x1-bo_x : bo_x-x0; d >>= 3; if (n > d) n = d; if (n > most) n = most; if (!n) return 0;
  st = B_MOVE; t = n << 1; i_ = 0; hold = 0; return 1;
}
FN void anger(void) { if (!rage && bo_hp < bo_max >> 1) { rage = 1; sfx(S_HUGE); quake(12); flash(6, 20); } }

/* ---------------------------------------------------------------- 2: the Undertow. It stays in the water: it dives, comes up elsewhere, and beats waves over the pier */
#define U(a) UNDERTOW_##a
static const u8 u_rise[] = { 0,40, U(RISE),10, U(RISE)+1,8, U(RISE)+2,8, U(SPIT)+1,40, U(IDLE),6, 255 };
static const u8 u_idle[] = { U(IDLE),7, U(IDLE)+1,7, U(IDLE)+2,7, U(IDLE)+3,7, 255 };
static const u8 u_spit[] = { U(SPIT),14, U(SPIT)+1,34, U(SPIT)+2,8, U(SPIT)+1,34, U(SPIT),10, 255 };
static const u8 u_slap[] = { U(SLAP),8, U(SLAP)+1,24, U(SLAP)+2,3, U(SLAP)+3,34, U(SLAP),6, 255 };
static const u8 u_dive[] = { U(RISE)+2,4, U(RISE)+1,4, U(RISE),4, 0,30, U(RISE),16, U(RISE)+1,3, U(RISE)+2,3, U(SPIT)+1,24, U(SPIT),6, 255 };
static const u8 u_stun[] = { U(STUN),10, U(STUN)+1,10, U(STUN)+2,10, U(STUN),10, U(STUN)+1,10, U(STUN)+2,10, U(STUN),10, U(STUN)+1,10, U(STUN)+2,10, U(RISE)+2,8, 255 };
static const u8 u_die[] = { U(STUN),24, U(STUN)+1,16, U(DIE),20, U(DIE)+1,24, U(DIE)+2,24, U(DIE)+3,40, 0,40, 255 };
static const u8 pu_shut[6] = { 2,0,2,1,1,1 }, pu_open[6] = { 4,0,2,2,2,1 };
FN void u_rest(void) { soft(pu_shut); begin(B_IDLE, u_idle); }
FN void wave(void) { u8 i, h = rndn(10); for (i = 0; i != 12; i++) if ((u8)(i-h) > 2) shoot(1, 40+(i << 4), 138, 0, rage ? 26 : 21); sfx(S_SLAM); quake(8); }
FN void undertow(void) {
  u8 r, x, y;
  HURT(u_stun, u_die) if (st == B_STUN) soft(pu_open);
  if (st == B_DIE) { finish(); return; }
  if (st == B_MOVE) { if (stride(U(SWIM))) u_rest(); return; }
  if (i_ == 254) begin(B_RISE, u_rise);
  r = roll();
  switch (st) {
    case B_RISE: if (r == 1 && i_ == 1) sfx(S_WARN); if (r == 1 && i_ == 4) { sfx(S_HUGE); quake(16); } if (r == 2) { ghost(0); u_rest(); } break;
    case B_IDLE:
      if (r != 2) break; anger();
      if (mood < 2 && go(UNDERTOW_X0, UNDERTOW_X1, 28, 4)) { mood++; break; }
      x = rnd(); if (mood > 2 && x < 120) { mood = 0; begin(B_C, u_dive); sfx(S_SPIT); }
      else if (x < 170) { mood++; soft(pu_open); begin(B_A, u_spit); sfx(S_ROAR); } else { mood++; bo_m = px > bx; begin(B_B, u_slap); sfx(S_WARN); } break;
    case B_A:
      if ((i_ == 1 || i_ == 3) && !(tick & 7)) { x = ex[0]; y = ey[0]+8; r = ang_to(x, y, px, py-8)+(SX(t << 2) >> 3); shoot(1, x, y, r, 30); if (rage || (t & 1)) { shoot(1, x, y, r+9, 26); shoot(1, x, y, r-9, 26); } t++; if (t & 1) sfx(S_SPIT); }
      if (r == 2) u_rest(); break;
    case B_B: if (r == 1 && i_ == 2) wave(); if (rage && i_ == 3 && hold == 6) wave(); if (r == 2) u_rest(); break;
    case B_C:
      if (r == 1 && i_ == 3) { bo_x = UNDERTOW_X0+rndn(UNDERTOW_X1-UNDERTOW_X0+1); bo_y = UNDERTOW_Y0+(rnd() & 1); if (en_n < (rage ? 4 : 2)) alien_new(K_SNAPPER, px < 128 ? 224 : 32, 176); }
      if (r == 1 && i_ == 4) sfx(S_WARN);
      if (r == 1 && i_ == 7) { soft(pu_open); quake(12); sfx(S_HUGE); burst(ex[1], ey[1]+16, rage ? 20 : 14, 24, rnd() & 3); }
      if (r == 2) u_rest(); break;
    case B_STUN: if (r == 2) { mood = 3; u_rest(); } break;
  }
}

/* ---------------------------------------------------------------- 3: the Chaser. It leaps off the roof and comes through like a train */
#define CH(a) CHASER_##a
static const u8 c_rise[] = { 0,50, CH(LAND),16, CH(LAND)+1,8, CH(WHIP)+1,34, CH(IDLE),6, 255 };
static const u8 c_idle[] = { CH(IDLE),6, CH(IDLE)+1,6, CH(IDLE)+2,6, CH(IDLE)+3,6, 255 };
static const u8 c_leap[] = { CH(CROUCH),8, CH(CROUCH)+1,16, CH(LEAP),2, CH(LEAP)+1,3, 0,34, CH(LEAP)+1,1, CH(LAND),16, CH(LAND)+1,10, 255 };
static const u8 c_off[] = { CH(CROUCH),6, CH(CROUCH)+1,10, CH(LEAP),2, CH(LEAP)+1,3, 0,12, 255 };
static const u8 c_whip[] = { CH(WHIP),14, CH(WHIP)+1,4, CH(WHIP)+2,8, CH(WHIP),10, CH(WHIP)+1,4, CH(WHIP)+2,8, 255 };
static const u8 c_tired[] = { CH(LEAP)+1,1, CH(LAND),10, CH(STUN),12, CH(STUN)+1,12, CH(STUN)+2,12, CH(STUN),12, CH(STUN)+1,12, CH(LAND)+1,8, 255 };
static const u8 c_stun[] = { CH(STUN),10, CH(STUN)+1,10, CH(STUN)+2,10, CH(STUN),10, CH(STUN)+1,10, CH(STUN)+2,10, CH(STUN),10, CH(STUN)+1,10, CH(STUN)+2,10, CH(LAND)+1,8, 255 };
static const u8 c_die[] = { CH(STUN),24, CH(DIE),20, CH(DIE)+1,20, CH(DIE)+2,24, CH(DIE)+3,24, CH(DIE)+4,60, 255 };
static const u8 pc_shut[6] = { 1,2,2,2,1,1 }, pc_open[6] = { 3,3,3,4,2,1 };
FN void c_rest(void) { soft(pc_shut); bo_m = px < bx; begin(B_IDLE, c_idle); }
FN void lane(void) { u8 i; put_at(128, py-4); side = rnd() & 1; bo_m = !side; bo_x = side ? CHASER_X0 : CHASER_X1; st = B_D; hold = rage ? 24 : 32; i_ = 0; for (i = 0; i != 5; i++) mark(40+i*44, (bo_y << 3)+CHASER_CY-4, hold+6, 4); sfx(S_WARN); }
FN void chaser(void) {
  u8 r;
  HURT(c_stun, c_die) if (st == B_STUN) soft(pc_open);
  if (st == B_DIE) { finish(); return; }
  if (st == B_D) { if (hold) { hold--; return; } st = B_E; sfx(S_ROAR); quake(10); }      /* the lane has been shown: here it comes */
  if (st == B_E) {
    if (MOVING) return;
    if (i_ == 3) { bo_f = 0; if (--t) { lane(); return; } put_at(px < 128 ? 168 : 88, 112); bo_f = CH(LEAP)+1; soft(pc_open); begin(B_A, c_tired); return; }
    bo_f = CH(RUN)+i_*2; bo_x = side ? CHASER_X0+i_*3 : CHASER_X1-i_*3; i_++; sfx(S_STOMP); return;
  }
  if (i_ == 254) begin(B_RISE, c_rise);
  r = roll();
  switch (st) {
    case B_RISE: if (r == 1 && i_ == 1) { sfx(S_SLAM); quake(16); } if (r == 1 && i_ == 3) sfx(S_HUGE); if (r == 2) { ghost(0); c_rest(); } break;
    case B_IDLE:
      if (r != 2) break; anger(); r = rnd(); mood++;
      if (mood > 2 && r < 140) { mood = 0; begin(B_MOVE, c_off); sfx(S_ROAR); }
      else if (r < 180) begin(B_B, c_leap); else { begin(B_C, c_whip); bo_m = px < bx; } break;
    case B_MOVE: b_air = i_ > 1; if (r == 2) { b_air = 0; t = rage ? 4 : 3; lane(); } break;
    case B_B:                                                 /* a leap: the mark follows the prey until just before it lands */
      b_air = i_ > 1 && i_ < 6;
      if (r == 1 && i_ == 4) { put_at(px, py-14); mark(px, py, 34, 4); bo_m = rnd() & 1; }
      if (r == 1 && i_ == 6) { b_air = 0; quake(14); sfx(S_SLAM); burst(bx, by, rage ? 16 : 10, 24, rnd() & 7); near_hit(bx, by, 40, 2); }
      if (r == 2) { if (rage && !(rnd() & 1)) begin(B_B, c_leap); else c_rest(); } break;
    case B_C: if (r == 1 && (i_ == 1 || i_ == 4)) { spray(ex[4], ey[4], rage ? 7 : 5, 5, 34); sfx(S_SPIT); } if (r == 2) c_rest(); break;
    case B_A: if (r == 1 && i_ == 1) { sfx(S_SLAM); quake(12); } if (r == 2) c_rest(); break;      /* out of breath: now */
    case B_STUN: if (r == 2) c_rest(); break;
  }
}

/* ---------------------------------------------------------------- 4: the Matron. Needles, slashes, eggs; when she is hurt she puts out the light */
#define MN(a) MATRON_##a
static const u8 m_rise[] = { 0,40, MN(DIE)+2,10, MN(DIE)+1,8, MN(DIE),8, MN(IDLE),8, MN(THROW)+1,40, 255 };
static const u8 m_idle[] = { MN(IDLE),7, MN(IDLE)+1,7, MN(IDLE)+2,7, MN(IDLE)+3,7, 255 };
static const u8 m_throw[] = { MN(THROW),10, MN(THROW)+1,14, MN(THROW)+2,4, MN(THROW)+3,10, MN(THROW),6, MN(THROW)+1,10, MN(THROW)+2,4, MN(THROW)+3,12, 255 };
static const u8 m_birth[] = { MN(BIRTH),12, MN(BIRTH)+1,14, MN(BIRTH)+2,26, MN(BIRTH)+3,16, 255 };
static const u8 m_slash[] = { MN(SLASH),20, MN(SLASH)+1,4, MN(SLASH)+2,18, 255 };
static const u8 m_vanish[] = { MN(THROW)+1,20, 0,60, MN(SLASH),18, MN(SLASH)+1,4, MN(SLASH)+2,22, 255 };
static const u8 m_stun[] = { MN(STUN),10, MN(STUN)+1,10, MN(STUN)+2,10, MN(STUN),10, MN(STUN)+1,10, MN(STUN)+2,10, MN(STUN),10, MN(STUN)+1,10, MN(STUN)+2,10, MN(STUN),10, 255 };
static const u8 m_die[] = { MN(STUN),20, MN(STUN)+1,20, MN(DIE),20, MN(DIE)+1,24, MN(DIE)+2,24, MN(DIE)+3,24, MN(DIE)+4,60, 255 };
static const u8 pm_shut[6] = { 2,2,1,1,1,1 }, pm_open[6] = { 4,3,2,2,2,1 };
FN void m_rest(void) { soft(pm_shut); begin(B_IDLE, m_idle); }
FN void cut(void) { sfx(S_EDGE); near_hit(bx+(bo_m ? 26 : -26), by+20, 40, 2); near_hit(bx, by+24, 34, 1); spray(bx, by+16, rage ? 7 : 5, 6, 40); }
FN void matron(void) {
  u8 r;
  HURT(m_stun, m_die) if (st == B_STUN || st == B_DIE) { soft(pm_open); dark = 0; }
  if (st == B_DIE) { finish(); return; }
  if (st == B_MOVE) { if (stride(MN(GLIDE))) m_rest(); return; }
  if (i_ == 254) begin(B_RISE, m_rise);
  r = roll();
  switch (st) {
    case B_RISE: if (r == 1 && i_ == 1) { sfx(S_ALARM); quake(8); } if (r == 1 && i_ == 5) { sfx(S_SHRIEK); flash(7, 20); } if (r == 2) { ghost(0); m_rest(); } break;
    case B_IDLE:
      if (r != 2) break; anger(); dark = 0; r = rnd(); mood++;
      if (rage && mood > 3) { mood = 0; begin(B_D, m_vanish); sfx(S_ALARM); break; }
      if (dist8(px, py, bx, by+20) < 58) { bo_m = px > bx; begin(B_C, m_slash); sfx(S_WARN); break; }
      if (r < 110 && go(MATRON_X0, MATRON_X1, 26, 5)) break;
      if (r < 190 || en_n > 4) begin(B_A, m_throw); else { soft(pm_open); begin(B_B, m_birth); sfx(S_ROAR); } break;
    case B_A: if (r == 1 && (i_ == 2 || i_ == 6)) { spray(bx, by-10, rage ? 9 : 6, i_ == 2 ? 5 : 4, 38); sfx(S_EDGE); } if (r == 2) m_rest(); break;
    case B_B: if (r == 1 && i_ == 3) { u8 n = rage ? 3 : 2; quake(6); sfx(S_BIGGORE); burst(ex[0], ey[0], 8, 18, rnd() & 7); while (n) { n--; mark(ex[0]+(n == 1 ? 44 : n ? 0 : (u8)-44), ey[0]+(n > 1 ? 40 : 22), 26, 3); } } if (r == 2) m_rest(); break;
    case B_C: if (r == 1 && i_ == 1) cut(); if (r == 2) m_rest(); break;
    case B_D:                                                 /* the lamp goes out; she is somewhere near */
      if (r == 1 && i_ == 1) { dark = 1; put_at(px+(px < 128 ? 34 : (u8)-34), py < 90 ? py+10 : py-34); bo_m = px > 128; }
      if (r == 1 && i_ == 2) { sfx(S_WARN); dark = 0; flash(7, 8); }
      if (r == 1 && i_ == 3) cut(); if (r == 2) m_rest(); break;
    case B_STUN: if (r == 2) m_rest(); break;
  }
}

/* ---------------------------------------------------------------- 5: the Bloom. It can't move and needn't: roots, seeds, and a heart it only shows while it sings */
#define BL(a) BLOOM_##a
static const u8 b_rise[] = { BL(SHUT),30, BL(SHUT)+1,30, BL(OPEN),10, BL(OPEN)+1,8, BL(SPIT)+1,40, BL(OPEN)+1,6, BL(OPEN),6, 255 };
static const u8 b_shut[] = { BL(SHUT),12, BL(SHUT)+1,12, BL(SHUT)+2,12, 255 };
static const u8 b_whip[] = { BL(WHIP),12, BL(WHIP)+1,14, BL(WHIP)+2,3, BL(WHIP)+3,24, 255 };
static const u8 b_open[] = { BL(OPEN),7, BL(OPEN)+1,7, BL(SPIT),8, BL(SPIT)+1,60, BL(SPIT),8, BL(SPIT)+1,60, BL(WIDE),12, BL(WIDE)+1,12, BL(WIDE)+2,12, BL(WIDE),12, BL(WIDE)+1,12, BL(OPEN)+1,7, BL(OPEN),7, 255 };
static const u8 b_stun[] = { BL(STUN),11, BL(STUN)+1,11, BL(STUN)+2,11, BL(STUN),11, BL(STUN)+1,11, BL(STUN)+2,11, BL(STUN),11, BL(STUN)+1,11, BL(STUN)+2,11, BL(OPEN)+1,7, BL(OPEN),7, 255 };
static const u8 b_die[] = { BL(STUN),20, BL(STUN)+1,20, BL(DIE),22, BL(DIE)+1,22, BL(DIE)+2,24, BL(DIE)+3,24, BL(DIE)+4,60, 255 };
static const u8 pb_shut[6] = { 0,1,1,3,3,1 }, pb_open[6] = { 4,2,2,2,2,1 };
FN void b_rest(void) { soft(pb_shut); begin(B_IDLE, b_shut); }
FN void roots(void) { u8 i = t++; if (!(i & 15)) { i >>= 4; if (i < (rage ? 7 : 5)) { mark(px+(i & 1 ? SX((i << 4)+(tick & 63)) >> 1 : 0), py+(i & 1 ? SY((i << 4)+(tick & 63)) >> 1 : 0), 36, 1); sfx(S_PLANT); } } }
FN void bloom(void) {
  u8 r, x, y;
  HURT(b_stun, b_die) if (st == B_STUN) soft(pb_open);
  if (st == B_DIE) { finish(); return; }
  if (i_ == 254) begin(B_RISE, b_rise);
  r = roll();
  switch (st) {
    case B_RISE: if (r == 1 && i_ == 4) { sfx(S_HUGE); quake(14); flash(6, 10); } if (r == 2) { ghost(0); b_rest(); } break;
    case B_IDLE:
      if (r != 2) break; anger(); r = rnd(); mood++;
      if (mood > 2) { mood = 0; begin(B_C, b_open); sfx(S_ROAR); } else if (r < 128) { begin(B_A, b_shut); } else { bo_m = px > bx; begin(B_B, b_whip); sfx(S_WARN); } break;
    case B_A: roots(); if (r == 2) { if (t < 100) { x = t; begin(B_A, b_shut); t = x; } else b_rest(); } break;
    case B_B:
      if (r == 1 && i_ == 2) { x = ex[3]; y = ey[3]+6; sfx(S_SLAM); quake(8); burst(x, y, rage ? 14 : 9, 28, rnd() & 7); near_hit(x, y, 30, 2); spray(bx, by, 3, 8, 24); }
      if (r == 2) b_rest(); break;
    case B_C:                                                 /* the song: arms of seeds that turn */
      if (r == 1 && i_ == 2) soft(pb_open);
      if ((i_ == 3 || i_ == 5) && !(tick & 7)) { x = ex[0]; y = ey[0]; t += i_ == 3 ? 5 : (u8)-5; for (r = 0; r < (rage ? 64 : 48); r += rage ? 16 : 21) shoot(1, x, y, t+r, 21); if (!(tick & 15)) sfx(S_SPIT); r = 0; }
      if (r == 1 && i_ == 6 && en_n < 3) { alien_new(K_PUFFER, 60, 100); alien_new(rage ? K_BLOOMER : K_PUFFER, 196, 100); }
      if (r == 1 && i_ == 12) soft(pb_shut);
      if (r == 2) b_rest(); break;
    case B_STUN: if (r == 2) { mood = 0; b_rest(); } break;
  }
}
void giants_a(void) BANKED { switch (who) { case 1: undertow(); break; case 2: chaser(); break; case 3: matron(); break; default: bloom(); } }
