#pragma once
/* What the giants share. A giant has a place (in tiles), a picture, a list of pictures it is playing, and for each place
   where it can be hit how well a hit works there: 0 plate, 1 half, 2 full, 3 half as much again, 4 double. */
extern u8 who, b_st, b_i, b_hold, b_t, b_side, b_air, rage, mood, bx, by, px, py, fs, pm[6], bev, bo_m, bo_sm; extern marine *prey;
extern u8 __at(0xD000) seqr[64];
#define st b_st
#define i_ b_i
#define hold b_hold
#define t b_t
#define side b_side
enum { B_RISE, B_IDLE, B_MOVE, B_A, B_B, B_C, B_D, B_E, B_STUN, B_DIE, B_GONE };
static void begin(u8 s, const u8 *q) { u8 *d = seqr; st = s; i_ = 255; hold = 0; t = 0; do { *d++ = *q; } while (*q++ != 255); }
static void soft(const u8 *q) { memcpy(pm, q, 6); }
#define MOVING (fs || bo_f != bo_sf || bo_x != bo_sx || bo_y != bo_sy || bo_m != bo_sm)
u8 roll(void) BANKED;                                         /* goes on to the next picture when it is time. 1: a new one has begun, 2: over */
void burst(u8 x, u8 y, u8 num, u8 v, u8 a) BANKED;            /* a ring of shots */
void gap(u8 x, u8 y, u8 v, u8 a) BANKED;                      /* the same with a hole in it at angle a */
void spray(u8 x, u8 y, u8 num, u8 step, u8 v) BANKED;         /* a fan towards the prey */
void near_hit(u8 x, u8 y, u8 r, u8 dmg) BANKED;               /* hurts whoever stands there */
void ghost(u8 on) BANKED;
void finish(void) BANKED;                                     /* the last pictures */
void put_at(u8 x, u8 y) BANKED;                               /* the wanted place, so that its middle is there */
void giants_a(void) BANKED; void giants_b(void) BANKED;
#define HURT(stun, die) if (bev) { u8 v_ = bev; bev = 0; b_air = 0; if (v_ == 2) begin(B_DIE, die); else begin(B_STUN, stun); }
