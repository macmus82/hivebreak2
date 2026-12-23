#pragma bank 10
#include "hb.h"
#include "snd.h"
#include "boss.h"
/* The giants of the foundry, the tower, the cable and the Cradle. */
#define FAR_X(a, b) ((a) > (b) ? (a)-(b) : (b)-(a))
FN u8 stride2(u8 base) {                                      /* see boss2.c */
  u8 r; if (hold) { hold--; return 0; } if (MOVING) return 0;
  if (!t) { if (side) bo_x++; else bo_x--; return 1; }
  r = i_++ & 3; t--; if (!(r & 1) && i_ != 1) { if (side) bo_x++; else bo_x--; } if (r & 1) { quake(2); sfx(S_STOMP); } bo_f = base+r; return 0;
}
FN u8 go2(u8 x0, u8 x1, u8 near, u8 most) {
  u8 d = FAR_X(px, bx), n; if (d < near) return 0; side = px > bx; n = side ? x1-bo_x : bo_x-x0; d >>= 3; if (n > d) n = d; if (n > most) n = most; if (!n) return 0;
  st = B_MOVE; t = n << 1; i_ = 0; hold = 0; bo_m = !side; return 1;
}
FN void anger2(void) { if (!rage && bo_hp < bo_max >> 1) { rage = 1; sfx(S_HUGE); quake(12); flash(6, 20); } }

/* ---------------------------------------------------------------- 6: the Smelter. Slow and heavy; its fire is behind a door, and the door opens when it burns */
#define SM(a) SMELTER_##a
static const u8 s_rise[] = { SM(DIE)+4,40, SM(DIE)+3,12, SM(DIE)+2,12, SM(DIE)+1,10, SM(DIE),10, SM(STUN),12, SM(VENT)+3,40, SM(IDLE),6, 255 };
static const u8 s_idle[] = { SM(IDLE),7, SM(IDLE)+1,7, SM(IDLE)+2,7, SM(IDLE)+3,7, 255 };
static const u8 s_slam[] = { SM(SLAM),10, SM(SLAM)+1,30, SM(SLAM)+2,3, SM(SLAM)+3,34, SM(SLAM)+4,8, 255 };
static const u8 s_vent[] = { SM(VENT),12, SM(VENT)+1,12, SM(VENT)+2,18, SM(VENT)+3,18, SM(VENT)+2,18, SM(VENT)+3,18, SM(VENT)+2,30, SM(VENT)+1,8, 255 };
static const u8 s_throw[] = { SM(THROW),22, SM(THROW)+1,16, SM(THROW),14, SM(THROW)+1,16, 255 };
static const u8 s_stun[] = { SM(STUN),12, SM(STUN)+1,12, SM(STUN)+2,12, SM(STUN),12, SM(STUN)+1,12, SM(STUN)+2,12, SM(STUN),12, SM(STUN)+1,12, SM(VENT)+1,10, 255 };
static const u8 s_die[] = { SM(STUN),24, SM(STUN)+1,20, SM(DIE),22, SM(DIE)+1,22, SM(DIE)+2,24, SM(DIE)+3,24, SM(DIE)+4,60, 255 };
static const u8 ps_shut[6] = { 0,2,1,1,1,1 }, ps_open[6] = { 4,3,2,1,1,1 };
FN void s_rest(void) { soft(ps_shut); begin(B_IDLE, s_idle); }
FN void smelter(void) {
  u8 r, x, y;
  HURT(s_stun, s_die) if (st == B_STUN) soft(ps_open);
  if (st == B_DIE) { finish(); return; }
  if (st == B_MOVE) { if (stride2(SM(WALK))) s_rest(); return; }
  if (i_ == 254) begin(B_RISE, s_rise);
  r = roll();
  switch (st) {
    case B_RISE: if (r == 1) quake(5); if (r == 1 && i_ == 6) { sfx(S_HUGE); quake(16); flash(3, 8); } if (r == 2) { ghost(0); s_rest(); } break;
    case B_IDLE:
      if (r != 2) break; anger2(); r = rnd(); mood++;
      if (mood > 2) { mood = 0; begin(B_B, s_vent); sfx(S_ALARM); break; }
      if (r < 150 && go2(SMELTER_X0, SMELTER_X1, 34, 5)) break;
      if (FAR_X(px, bx) < 70 && py > by-30 && r < 200) { bo_m = px > bx; begin(B_A, s_slam); sfx(S_WARN); } else { bo_m = rnd() & 1; begin(B_C, s_throw); } break;
    case B_A:                                                 /* the hammer: a ring, and fire that runs on through the floor */
      if (r == 1 && i_ == 2) {
        x = bx+(bo_m ? 40 : (u8)-40); y = by+20; quake(14); sfx(S_SLAM); fx_new(X_BOOM, x, y, 0, 0); burst(x, y, rage ? 14 : 9, 22, rnd() & 7); near_hit(x, y, 30, 2);
        r = ang_to(x, y, px, py); mark(x+(SX(r) >> 1), y+(SY(r) >> 1), 14, 2); mark(x+SX(r), y+SY(r), 26, 2); if (rage) mark(x+SX(r)+(SX(r) >> 1), y+SY(r)+(SY(r) >> 1), 38, 2); r = 0;
      }
      if (r == 2) s_rest(); break;
    case B_B:                                                 /* the door is open: fire comes out, shots go in */
      if (r == 1 && i_ == 2) { soft(ps_open); sfx(S_FLAME); flash(3, 6); }
      if (i_ > 1 && i_ < 6 && !(tick & 3)) { x = ex[0]; y = ey[0]+4; shoot(1, x, y, ang_to(x, y, px, py)+(SX(t << 1) >> 2), 32); t++; if (!(t & 3)) sfx(S_FLAME); if (rage && !(t & 1)) shoot(1, x, y, rnd() & 63, 24); }
      if (r == 1 && i_ == 7) soft(ps_shut); if (r == 2) s_rest(); break;
    case B_C: if (r == 1 && (i_ == 1 || i_ == 3)) { sfx(S_LOB); mark(px, py, 48, 2); mark(px+(rnd() & 63)-32, py+(rnd() & 31)-16, 58, 2); if (rage) mark(px+(rnd() & 63)-32, py+(rnd() & 63)-32, 66, 2); } if (r == 2) s_rest(); break;
    case B_STUN: if (r == 2) { mood = 0; s_rest(); } break;
  }
}

/* ---------------------------------------------------------------- 7: Hale's walker. Guns, rockets, a jump; knock it to its knees and the canopy opens */
#define WK(a) WALKER_##a
static const u8 w_rise[] = { 0,40, WK(JUMP)+2,1, WK(LAND),20, WK(LAND)+1,12, WK(IDLE),10, WK(POD)+1,30, WK(IDLE),6, 255 };
static const u8 w_idle[] = { WK(IDLE),8, WK(IDLE)+1,8, WK(IDLE)+2,8, 255 };
static const u8 w_gat[] = { WK(IDLE),18, WK(GAT),3, WK(GAT)+1,3, WK(GAT),3, WK(GAT)+1,3, WK(GAT),3, WK(GAT)+1,3, WK(GAT),3, WK(GAT)+1,3, WK(GAT),3, WK(GAT)+1,3, WK(GAT),3, WK(GAT)+1,3, WK(IDLE),14, 255 };
static const u8 w_pod[] = { WK(POD),12, WK(POD)+1,60, WK(POD),8, 255 };
static const u8 w_jump[] = { WK(JUMP),20, WK(JUMP)+1,2, WK(JUMP)+2,3, 0,30, WK(JUMP)+2,1, WK(LAND),14, WK(LAND)+1,12, 255 };
static const u8 w_stun[] = { WK(LAND),8, WK(STUN),14, WK(STUN)+1,14, WK(STUN)+2,14, WK(STUN)+1,14, WK(STUN)+2,14, WK(STUN)+1,14, WK(STUN)+2,14, WK(STUN),12, WK(LAND)+1,8, 255 };
static const u8 w_die[] = { WK(STUN)+1,30, WK(STUN)+2,20, WK(DIE),22, WK(DIE)+1,22, WK(DIE)+2,24, WK(DIE)+3,24, WK(DIE)+4,60, 255 };
static const u8 pw_shut[6] = { 1,1,2,2,1,1 }, pw_open[6] = { 4,2,2,2,1,1 };
FN void w_rest(void) { soft(pw_shut); begin(B_IDLE, w_idle); }
FN void walker(void) {
  u8 r, x, y;
  HURT(w_stun, w_die) if (st == B_STUN) soft(pw_open);
  if (st == B_DIE) { finish(); return; }
  if (st == B_MOVE) { if (stride2(WK(WALK))) w_rest(); return; }
  if (i_ == 254) begin(B_RISE, w_rise);
  r = roll();
  switch (st) {
    case B_RISE: if (r == 1 && i_ == 2) { sfx(S_SLAM); quake(16); } if (r == 1 && i_ == 5) sfx(S_ALARM); if (r == 2) { ghost(0); w_rest(); } break;
    case B_IDLE:
      if (r != 2) break; anger2(); r = rnd(); mood++;
      if (rage && en_n < 2 && r < 60) alien_new(K_DRONE, bx, by-20);
      if (mood > 3) { mood = 0; begin(B_C, w_jump); break; }
      if (r < 110 && go2(WALKER_X0, WALKER_X1, 24, 5)) break;
      if (r < 190) { bo_m = px > bx; begin(B_A, w_gat); sfx(S_WARN); side = rnd() & 1; } else { begin(B_B, w_pod); sfx(S_LOCK); } break;
    case B_A:                                                 /* the gun sweeps past the prey: run the other way */
      if (r == 1 && i_ == 1) t = ang_to(ex[2], ey[2], px, py-8)+(side ? 11 : (u8)-11);
      if (i_ > 0 && i_ < 13 && !(tick & 3)) { x = ex[2]; y = ey[2]+6; shoot(1, x, y, t, 48); if (!(tick & 7)) { if (side) t--; else t++; if (rage && !(tick & 15)) shoot(1, x, y, t+32, 40); } sfx(S_RIFLE); }
      if (r == 2) w_rest(); break;
    case B_B: if (i_ == 1 && hold && !(hold % 12)) { sfx(S_ROCKET); fx_new(X_SMOKE, ex[3], ey[3]-8, 12, 0); mark(px+(hold & 4 ? SX(hold) >> 1 : 0), py+(hold & 4 ? SY(hold) >> 2 : 0), rage ? 34 : 42, 0); } if (r == 2) w_rest(); break;
    case B_C:
      b_air = i_ > 0 && i_ < 5; if (r == 1 && i_ == 1) sfx(S_ROCKET);
      if (r == 1 && i_ == 3) { put_at(px, py-10); mark(px, py, 32, 4); }
      if (r == 1 && i_ == 5) { quake(16); sfx(S_SLAM); burst(bx, by, rage ? 18 : 12, 24, rnd() & 3); near_hit(bx, by, 38, 2); }
      if (r == 2) w_rest(); break;
    case B_STUN: if (r == 2) { mood = 0; w_rest(); } break;
  }
}

/* ---------------------------------------------------------------- 8: the Climber. It goes up out of sight and its shadow hunts */
#define CL(a) CLIMBER_##a
static const u8 l_rise[] = { 0,20, CL(SHADOW),30, CL(SHADOW)+1,16, CL(JUMP)+2,1, CL(LAND),18, CL(LAND)+1,10, CL(SPIT)+1,30, CL(IDLE),6, 255 };
static const u8 l_idle[] = { CL(IDLE),6, CL(IDLE)+1,6, CL(IDLE)+2,6, 255 };
static const u8 l_jump[] = { CL(JUMP),16, CL(JUMP)+1,2, CL(JUMP)+2,3, 0,16, CL(SHADOW),44, CL(SHADOW)+1,20, CL(JUMP)+2,1, CL(LAND),24, CL(LAND)+1,14, 255 };
static const u8 l_spit[] = { CL(SPIT),10, CL(SPIT)+1,16, CL(SPIT)+2,8, CL(SPIT)+1,14, CL(SPIT)+2,8, CL(SPIT)+1,14, CL(SPIT)+2,12, 255 };
static const u8 l_stab[] = { CL(STAB),26, CL(STAB)+1,4, CL(STAB)+2,16, 255 };
static const u8 l_stun[] = { CL(STUN),11, CL(STUN)+1,11, CL(STUN)+2,11, CL(STUN),11, CL(STUN)+1,11, CL(STUN)+2,11, CL(STUN),11, CL(STUN)+1,11, CL(STUN)+2,11, CL(LAND)+1,8, 255 };
static const u8 l_die[] = { CL(STUN),24, CL(STUN)+1,20, CL(DIE),24, CL(DIE)+1,24, CL(DIE)+2,24, CL(DIE)+3,70, 255 };
static const u8 pl_shut[6] = { 2,1,2,1,1,1 }, pl_open[6] = { 4,3,3,2,2,1 };
FN void l_rest(void) { soft(pl_shut); begin(B_IDLE, l_idle); }
FN void climber(void) {
  u8 r;
  HURT(l_stun, l_die) if (st == B_STUN) soft(pl_open);
  if (st == B_DIE) { finish(); return; }
  if (st == B_MOVE) { if (stride2(CL(WALK))) l_rest(); return; }
  if (i_ == 254) begin(B_RISE, l_rise);
  r = roll();
  switch (st) {
    case B_RISE: if (r == 1 && i_ == 4) { sfx(S_SLAM); quake(18); } if (r == 1 && i_ == 6) sfx(S_HUGE); if (r == 2) { ghost(0); l_rest(); } break;
    case B_IDLE:
      if (r != 2) break; anger2(); r = rnd(); mood++;
      if (mood > 2 && r < 160) { mood = 0; t = 0; begin(B_A, l_jump); break; }
      if (dist8(px, py, bx, by+20) < 54) { begin(B_C, l_stab); sfx(S_WARN); break; }
      if (r < 90 && go2(CLIMBER_X0, CLIMBER_X1, 24, 5)) break;
      begin(B_B, l_spit); break;
    case B_A:
      b_air = i_ > 0 && i_ < 7; if (r == 1 && i_ == 1) sfx(S_POUNCE);
      if (i_ == 3 && r == 1) put_at(px, py-6);
      if (i_ == 4 && hold > 2 && !(tick & 7) && !fs) { u8 ox = bo_x, oy = bo_y; put_at(px, py-6); bo_x = bo_x > ox ? ox+1 : bo_x < ox ? ox-1 : ox; bo_y = bo_y > oy ? oy+1 : bo_y < oy ? oy-1 : oy; }      /* the shadow follows, a little slower than a run */
      if (r == 1 && i_ == 5) sfx(S_WARN);
      if (r == 1 && i_ == 7) { quake(18); sfx(S_SLAM); burst(bx, by, rage ? 14 : 10, 22, rnd() & 3); near_hit(bx, by, 36, 2); }
      if (r == 2) { if (rage && !side) { side = 1; begin(B_A, l_jump); } else { side = 0; l_rest(); } } break;
    case B_B: if (r == 1 && (i_ == 2 || i_ == 4 || i_ == 6)) { spray(ex[0], ey[0]+8, rage ? 6 : i_ == 4 ? 3 : 4, 8, 21+i_); sfx(S_SPIT); } if (r == 2) l_rest(); break;
    case B_C: if (r == 1 && i_ == 1) { sfx(S_EDGE); quake(5); near_hit(bx-28, by+26, 30, 2); near_hit(bx+28, by+26, 30, 2); near_hit(bx, by+22, 24, 2); if (rage) spray(bx, by+16, 5, 8, 36); } if (r == 2) l_rest(); break;
    case B_STUN: if (r == 2) l_rest(); break;
  }
}

/* ---------------------------------------------------------------- 9: the Caller. It sings rings with a way through, and calls back what you have already killed */
#define CA(a) CALLER_##a
static const u8 k_rise[] = { CA(SHUT),40, CA(SHUT)+1,30, CA(IDLE),20, CA(SING),10, CA(SING)+2,60, CA(IDLE),6, 255 };
static const u8 k_idle[] = { CA(IDLE),8, CA(IDLE)+1,8, CA(IDLE)+2,8, CA(IDLE)+3,8, 255 };
static const u8 k_sing[] = { CA(SING),14, CA(SING)+1,14, CA(SING)+2,14, CA(SING)+3,14, CA(SING),14, CA(SING)+1,14, CA(SING)+2,14, CA(SING)+3,14, CA(SING)+2,14, CA(IDLE),30, 255 };
static const u8 k_gaze[] = { CA(IDLE)+1,20, CA(SING)+1,18, CA(SING),18, CA(SING)+1,18, CA(SING),18, CA(IDLE),20, 255 };
static const u8 k_call[] = { CA(SHUT),14, CA(SHUT)+1,14, CA(SHUT)+2,14, CA(SHUT)+1,14, 255 };
static const u8 k_stun[] = { CA(STUN),12, CA(STUN)+1,12, CA(STUN)+2,12, CA(STUN),12, CA(STUN)+1,12, CA(STUN)+2,12, CA(STUN),12, CA(STUN)+1,12, CA(STUN)+2,12, CA(STUN),12, 255 };
static const u8 k_die[] = { CA(STUN),24, CA(STUN)+1,20, CA(DIE),24, CA(DIE)+1,24, CA(DIE)+2,24, CA(DIE)+3,24, CA(DIE)+4,50, 0,30, 255 };
static const u8 pk_shut[6] = { 0,1,2,2,1,1 }, pk_half[6] = { 2,2,2,2,1,1 }, pk_open[6] = { 4,2,2,2,1,1 };
static const u8 echo[8] = { K_HOUND, K_LEAPER, K_STALKER, K_SNAPPER, K_DRONE, K_SLAG, K_RAM, K_GUARD };      /* one from every place */
FN void k_rest(void) { soft(pk_half); begin(B_IDLE, k_idle); }
FN void caller(void) {
  u8 r, x, y;
  HURT(k_stun, k_die) if (st == B_STUN) soft(pk_open);
  if (st == B_DIE) { finish(); return; }
  if (i_ == 254) begin(B_RISE, k_rise);
  r = roll(); x = ex[0]; y = ey[0];
  switch (st) {
    case B_RISE: if (r == 1 && i_ == 3) { sfx(S_HUGE); flash(7, 40); quake(14); } if (r == 2) { ghost(0); k_rest(); } break;
    case B_IDLE:
      if (r != 2) break; anger2(); r = rnd(); mood++;
      if (mood > 2 && en_n < 2) { mood = 0; soft(pk_shut); begin(B_B, k_call); sfx(S_ALARM); }
      else if (r < 150) { soft(pk_open); begin(B_A, k_sing); sfx(S_ROAR); side = rnd() & 63; } else { begin(B_C, k_gaze); sfx(S_LOCK); } break;
    case B_A: if (r == 1 && i_ < 9 && !(i_ & 1)) { side += (rnd() & 1 ? 9 : (u8)-9); gap(x, y, rage ? 26 : 22, ang_to(x, y, px, py)+(i_ & 2 ? 6 : (u8)-6)+(rnd() & 7)-4); sfx(S_BALL); flash(7, 4); } if (r == 2) k_rest(); break;
    case B_C: if (r == 1 && i_ > 0 && i_ < 5) { t = ang_to(x, y, px, py-8); sfx(S_RAIL); for (r = 0; r != 4; r++) shoot(1, x+(SX(t) >> 3)*r, y+(SY(t) >> 3)*r, t, 70); if (rage) { shoot(1, x, y, t+7, 50); shoot(1, x, y, t-7, 50); } r = 0; } if (r == 2) k_rest(); break;
    case B_B:                                                 /* its eye stays shut until the echoes are gone */
      if (r == 1 && i_ == 1 && !t) { t = 1; alien_new(echo[rnd() & 7], ex[2], ey[2]+22); alien_new(echo[rnd() & 7], ex[3], ey[3]+22); if (rage) alien_new(K_MITE, bx, by+40); sfx(S_SPAWN); }
      if (r == 2) { if (en_n && t < 12) { r = t+1; begin(B_B, k_call); t = r; if (rage) burst(bx, by, 8, 18, rnd() & 7); } else { soft(pk_open); begin(B_A, k_sing); sfx(S_ROAR); } } break;
    case B_STUN: if (r == 2) k_rest(); break;
  }
}

/* ---------------------------------------------------------------- and the Voice, which was inside. Fast, close, everywhere */
#define VO(a) VOICE_##a
static const u8 v_rise[] = { 0,30, VO(STUN),14, VO(STUN)+1,14, VO(IDLE),10, VO(CAST)+1,50, VO(IDLE),6, 255 };
static const u8 v_idle[] = { VO(IDLE),5, VO(IDLE)+1,5, VO(IDLE)+2,5, VO(IDLE)+3,5, 255 };
static const u8 v_cast[] = { VO(CAST),8, VO(CAST)+1,14, VO(CAST)+2,24, VO(CAST)+3,8, VO(CAST)+1,8, VO(CAST)+2,24, VO(CAST)+3,12, 255 };
static const u8 v_claw[] = { VO(CLAW),14, VO(CLAW)+1,16, VO(CLAW),6, VO(CLAW)+1,20, 255 };
static const u8 v_fade[] = { VO(CAST)+1,8, 0,22, VO(CAST)+1,10, VO(CAST)+2,16, 255 };
static const u8 v_stun[] = { VO(STUN),10, VO(STUN)+1,10, VO(STUN)+2,10, VO(STUN),10, VO(STUN)+1,10, VO(STUN)+2,10, VO(STUN),10, VO(STUN)+1,10, VO(STUN)+2,10, VO(CAST),8, 255 };
static const u8 v_die[] = { VO(STUN),30, VO(STUN)+1,20, VO(DIE),24, VO(DIE)+1,24, VO(DIE)+2,24, VO(DIE)+3,30, VO(DIE)+4,80, 255 };
static const u8 pv_shut[6] = { 3,2,1,1,1,1 }, pv_open[6] = { 4,4,2,2,2,1 };
FN void v_rest(void) { soft(pv_shut); begin(B_IDLE, v_idle); }
FN void voice(void) {
  u8 r;
  HURT(v_stun, v_die) if (st == B_STUN) soft(pv_open);
  if (st == B_DIE) { finish(); return; }
  if (st == B_MOVE) {                                         /* flies at you: a tile and a half with every picture */
    if (hold) { hold--; return; } if (MOVING) return;
    if (!t) { bo_m = px > bx; begin(B_C, v_claw); return; }
    r = bo_y; put_at(bx, py-26); if (bo_y > r) bo_y = r+1; else if (bo_y < r) bo_y = r-1;
    bo_x = r = (bo_sx); if (side) { if (r < VOICE_X1) bo_x = r+(r+1 < VOICE_X1 ? 2 : 1); else t = 1; } else if (r > VOICE_X0) bo_x = r-(r-1 > VOICE_X0 ? 2 : 1); else t = 1;
    bo_m = !side; bo_f = VO(DASH)+(t & 1); t--; if (t & 1) sfx(S_PHASE); return;
  }
  if (i_ == 254) begin(B_RISE, v_rise);
  r = roll();
  switch (st) {
    case B_RISE: if (r == 1 && i_ == 4) { sfx(S_SHRIEK); flash(7, 40); quake(12); } if (r == 2) { ghost(0); v_rest(); } break;
    case B_IDLE:
      if (r != 2) break; anger2(); r = rnd(); mood++; if (rage) flash(7, 12);
      if (mood > 3) { mood = 0; begin(B_B, v_fade); sfx(S_PHASE); break; }
      if (r < 110 && FAR_X(px, bx) > 20) { st = B_MOVE; side = px > bx; t = (FAR_X(px, bx) >> 4)+1; hold = 0; break; }
      if (dist8(px, py, bx, by) < 50) { bo_m = px > bx; begin(B_C, v_claw); sfx(S_WARN); } else { begin(B_A, v_cast); side = rnd() & 1; } break;
    case B_A:                                                 /* two arms of light, turning */
      if ((i_ == 2 || i_ == 5) && !(tick & 3)) { u8 a = side ? t : (u8)-t; if (!t) sfx(S_BALL); t += 3; shoot(1, ex[1], ey[1], a, 26); shoot(1, ex[1], ey[1], a+32, 26); if (rage) shoot(1, ex[1], ey[1], a+16, 22); }
      if (r == 1 && i_ == 4) spray(ex[1], ey[1], 5, 5, 40);
      if (r == 2) v_rest(); break;
    case B_B:                                                 /* gone, and back beside you with a ring */
      b_air = i_ == 1;
      if (r == 1 && i_ == 1) put_at(px+(rnd() & 1 ? 40 : (u8)-40), py-20);
      if (r == 1 && i_ == 3) { gap(bx, by-16, 24, ang_to(bx, by-16, px, py)+(rnd() & 7)-4); sfx(S_BALL); flash(7, 6); }
      if (r == 2) { if (rage && (rnd() & 1)) begin(B_B, v_fade); else v_rest(); } break;
    case B_C: if (r == 1 && (i_ == 1 || i_ == 3)) { sfx(S_EDGE); near_hit(bx+(bo_m ? 22 : (u8)-22), by+6, 34, 1); spray(bx, by, 3, 8, 36); } if (r == 2) v_rest(); break;
    case B_STUN: if (r == 2) v_rest(); break;
  }
}
void giants_b(void) BANKED { switch (who) { case 5: smelter(); break; case 6: walker(); break; case 7: climber(); break; case 8: caller(); break; default: voice(); } }
