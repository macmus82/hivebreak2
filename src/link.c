#include "hb.h"
#include "snd.h"
#include "ui.h"
/* The cable. This file never leaves the first bank.
   Two streams of 3-bit pieces run in the background, one each way. A byte on the wire is a piece with its running label
   (0-3), or "nothing new"; only 33 of the 256 bytes mean anything, chosen by tools/link_codes.py so that no single bit that
   arrives wrong, or not at all, turns one into another that would be believed. A transfer goes both ways
   at once: when both sides offer the same label, both now have each other's piece and move on. Who is offered an old label
   sends its last piece once more. One console, the clock, sends a byte at every timer tick, 512 a second; its timer
   interrupt starts it (src/sound.c). A byte takes half a millisecond, so the other console has 1.4 ms to get ready again,
   longer than it is ever busy.

   On top of that both consoles play the same game: every frame each one sends its pad, and a pad counts one frame after it
   was read, on both. Three pieces a frame: eight bits of pad and one bit of a note about the state of the game, so every
   eight frames they know whether they still agree. When the cable goes, each player goes on alone. */
u8 lk_on, lk_clock, lk_half, lk_why; volatile u8 lk_bad;                 /* lk_why: 1 no answer, 2 the two games differ */
static volatile u8 tq[16], tq_w, tq_r, rq[16], rq_w, rq_r; static u8 lk_label, lk_has, lk_cur, lk_prev, lk_sent;
static u8 lk_mine, lk_n, lk_note, lk_got, lk_said, lk_old, lk_lost;
#define IDLE 32
static const u8 code[33] = { 0x72,0x92,0x3C,0x8F,0x43,0xB5,0x6E,0x54,0xF8,0xDB,0xE9,0x31,0x27,0xCC,0xA2,0x0A,0x83,0x36,0xBF,0x40,0x7B,0x3A,0xD5,0x9C,0xAE,0xE7,0x19,0x4D,0xDE,0x17,0x88,0xE0,0x04 };
static const u8 dec[256] = { 255,255,255,255,32,255,255,255,255,255,15,255,255,255,255,255,255,255,255,255,255,255,255,29,255,26,255,255,255,255,255,255,255,255,255,255,255,255,255,12,255,255,255,255,255,255,255,255,255,11,255,255,255,255,17,255,255,255,21,255,2,255,255,255,19,255,255,4,255,255,255,255,255,255,255,255,255,27,255,255,255,255,255,255,7,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,6,255,255,255,0,255,255,255,255,255,255,255,255,20,255,255,255,255,255,255,255,16,255,255,255,255,30,255,255,255,255,255,255,3,255,255,1,255,255,255,255,255,255,255,255,255,23,255,255,255,255,255,14,255,255,255,255,255,255,255,255,255,255,255,24,255,255,255,255,255,255,5,255,255,255,255,255,255,255,255,255,18,255,255,255,255,255,255,255,255,255,255,255,255,13,255,255,255,255,255,255,255,255,22,255,255,255,255,255,9,255,255,28,255,31,255,255,255,255,255,255,25,255,10,255,255,255,255,255,255,255,255,255,255,255,255,255,255,8,255,255,255,255,255,255,255 };
#define CALL 0xB4                                               /* "anyone there?" and "yes": not in the table */
#define YES  0x4B

/* 512 times a second, so by hand:
     l = label of what came in
     same label as mine:  if I offered mine too, both have both: keep the piece, next label
     the label before it: if I did not repeat my last piece just now, do (it missed that one)
     then offer the next piece, or "nothing new"                                                       */
void sio_isr(void) __naked NONBANKED {
  __asm
    push af
    ldh a, (_SB_REG + 0)   ; most of the time: nothing new there, and nothing new here
    cp #0x04
    jr nz, 1$
    ld a, (_lk_has)
    or a
    jr nz, 1$
    push hl
    ld a, (_tq_r)
    ld hl, #_tq_w
    cp a, (hl)
    pop hl
    jr nz, 1$
    ld a, #255
    ld (_lk_sent), a
    ld a, #0x04
    ldh (_SB_REG + 0), a
    ld a, (_lk_clock)
    or a
    jr nz, 2$
    ld a, #0x80
    ldh (_SC_REG + 0), a
2$:
    pop af
    reti
1$:
    push bc
    push de
    push hl
    ldh a, (_SB_REG + 0)
    ld e, a
    ld d, #0
    ld hl, #_dec
    add hl, de
    ld a, (hl)
    cp #32
    jr z, 4$
    jr nc, 11$
    ld c, a                ; label * 8 + piece
    rrca
    rrca
    rrca
    and a, #3
    ld b, a
    ld a, (_lk_label)
    cp b
    jr nz, 3$
    ld a, (_lk_sent)
    cp b
    jr nz, 4$
    ld a, (_rq_w)
    ld e, a
    ld hl, #_rq
    add hl, de
    ld a, c
    and a, #7
    ld (hl), a
    ld a, e
    inc a
    and a, #15
    ld (_rq_w), a
    ld a, b
    inc a
    and a, #3
    ld (_lk_label), a
    xor a
    ld (_lk_has), a
    ld a, (_lk_cur)
    ld (_lk_prev), a
    jr 4$
3$:
    ld e, a
    ld a, b
    inc a
    and a, #3
    cp e
    jr nz, 4$
    ld a, (_lk_sent)
    cp b
    jr z, 4$
    ld c, #1               ; once more
    jr 5$
11$:                       ; a damaged one
    ld hl, #_lk_bad
    inc (hl)
    ld a, (_lk_clock)
    or a
    jr nz, 4$
    ldh (_SC_REG + 0), a   ; out of step with the bits: let the rest of that byte pass
    ld a, #160
12$:
    nop
    nop
    nop
    nop
    dec a
    jr nz, 12$
4$:
    ld c, #0
5$:
    ld a, (_lk_has)
    or a
    jr nz, 6$
    ld a, (_tq_r)
    ld e, a
    ld a, (_tq_w)
    cp e
    jr z, 6$
    ld d, #0
    ld hl, #_tq
    add hl, de
    ld a, (_lk_label)
    add a, a
    add a, a
    add a, a
    or a, (hl)
    ld d, a
    ld a, e
    inc a
    and a, #15
    ld (_tq_r), a
    ld e, d
    ld d, #0
    ld hl, #_code
    add hl, de
    ld a, (hl)
    ld (_lk_cur), a
    ld a, #1
    ld (_lk_has), a
6$:
    bit 0, c
    jr z, 7$
    ld a, (_lk_prev)
    ldh (_SB_REG + 0), a
    ld a, (_lk_label)
    dec a
    and a, #3
    jr 9$
7$:
    ld a, (_lk_has)
    or a
    jr z, 8$
    ld a, (_lk_cur)
    ldh (_SB_REG + 0), a
    ld a, (_lk_label)
    jr 9$
8$:
    ld a, #0x04            ; nothing new: code[32]
    ldh (_SB_REG + 0), a
    ld a, #255
9$:
    ld (_lk_sent), a
    ld a, (_lk_clock)
    or a
    jr nz, 10$
    ld a, #0x80
    ldh (_SC_REG + 0), a
10$:
    pop hl
    pop de
    pop bc
    pop af
    reti
  __endasm;
}

/* a byte and one bit more */
FN void push(u8 v, u8 x) NONBANKED { tq[tq_w] = v & 7; tq_w = (tq_w+1) & 15; v >>= 3; tq[tq_w] = v & 7; tq_w = (tq_w+1) & 15; v >>= 3; if (x) v |= 4; tq[tq_w] = v; tq_w = (tq_w+1) & 15; }
static u8 got_x;
FN u8 pop(void) NONBANKED {
  u8 t0 = frames, v, i;
  while (((rq_w-rq_r) & 15) < 3) if (lk_lost || (u8)(frames-t0) > 150) { lk_lost = 1; return 0; }
  v = rq[rq_r]; rq_r = (rq_r+1) & 15; v |= rq[rq_r] << 3; rq_r = (rq_r+1) & 15; i = rq[rq_r]; rq_r = (rq_r+1) & 15; v |= i << 6; got_x = i & 4;
  return v;
}
static u8 swap_(u8 v) NONBANKED { push(v, 0); return pop(); }

/* from here on alone. In the middle of a room the partner becomes the one who waits */
void link_stop(void) NONBANKED {
  marine *o = pl+(cur^1);
  set_interrupts(VBL_IFLAG | TIM_IFLAG); SC_REG = 0; lk_on = lk_clock = 0; TMA_REG = 128;
  pad[0] = pad[me]; pad0[0] = pad0[me]; hit[0] = hit[1] = let[0] = let[1] = pad[1] = pad0[1] = 0; me = 0;
  if (co) { co = 0; pl[0].in = pl[1].in = 0; if (o->act != A_OUT) { o->act = A_OUT; o->t = o->step = 0; } lead = cur; if (lk_lost) { lk_why = lk_lost; say(Y_WAITING, 200); } }
}
/* once a frame while waiting. 1: there is someone */
u8 link_try(void) NONBANKED {
  u8 v, i;
  if (!(SC_REG & 0x80)) { v = SB_REG; if (v == CALL) { me = 1; lk_clock = 0; goto met; } SB_REG = YES; SC_REG = 0x80; }
  vrs ^= DIV_REG; if (vrnd() & 7) return 0;                       /* the two must not call at the same time for ever */
  SC_REG = 0; SB_REG = CALL; SC_REG = 0x81; for (i = 0; i != 255 && (SC_REG & 0x80); i++) ; for (i = 0; i != 255 && (SC_REG & 0x80); i++) ;
  if (!(SC_REG & 0x80) && SB_REG == YES) { me = 0; lk_clock = 1; goto met; }
  SC_REG = 0; SB_REG = YES; SC_REG = 0x80; return 0;
met:
  tq_w = tq_r = rq_w = rq_r = 0; lk_label = 0; lk_has = lk_lost = lk_bad = lk_half = 0; lk_cur = lk_prev = SB_REG = code[IDLE]; lk_sent = 255;
  if (lk_clock) { lk_clock = 0; SC_REG = 0; wait(8); IF_REG &= ~SIO_IFLAG; TMA_REG = 192; lk_clock = 1; } else { IF_REG &= ~SIO_IFLAG; SC_REG = 0x80; }
  set_interrupts(VBL_IFLAG | TIM_IFLAG | SIO_IFLAG); lk_on = 0;
  v = swap_(0xB2); if (lk_lost || v != 0xB2) { link_stop(); return 0; }                                             /* the same game on the other side? */
  rs ^= vrs ^ ((u16)DIV_REG << 8); if (!rs) rs = 1;
  v = swap_((u8)rs); if (me) rs = (rs & 0xFF00) | v; v = swap_(rs >> 8); if (me) rs = (rs & 0xFF) | (u16)v << 8;
  { u8 *p = (u8 *)&sv; for (i = sizeof sv; i; i--) { v = swap_(*p); if (me) *p = v; p++; } }                       /* the first player's saved game for two */
  if (lk_lost) { link_stop(); return 0; }
  lk_mine = 0; lk_n = lk_note = lk_got = lk_said = lk_old = 0; push(0, 0); tick = 0; pad[0] = pad[1] = pad0[0] = pad0[1] = 0; lk_on = 1; co = 1; return 1;
}
/* k: my pad. Leaves both pads of this frame in o_[] */
static u8 o_[2];
FN void link_pads(u8 k) NONBANKED {
  push(k, lk_note & 1); o_[me^1] = pop(); o_[me] = lk_mine; lk_mine = k;      /* what comes in now was sent one frame ago */
  lk_got = lk_got >> 1 | (got_x ? 128 : 0); lk_note >>= 1; lk_n = (lk_n+1) & 7;
  if (lk_n == 1) { if (lk_got != lk_old && !lk_lost) lk_lost = 2; }
  if (!lk_n) { lk_old = lk_said; lk_said = lk_note = (u8)rs ^ (u8)pl[0].x ^ (u8)(pl[1].y >> 4) ^ pl[0].hp ^ tick; }
}
void pads(void) NONBANKED {
  u8 k = joypad(), i;
  if (lk_on) { link_pads(k); if (lk_lost) { link_stop(); return; } for (i = 0; i != 2; i++) { k = o_[i]; pad0[i] = pad[i]; pad[i] = k; hit[i] = k & ~pad0[i]; let[i] = pad0[i] & ~k; } return; }
  pad0[0] = pad[0]; pad[0] = k; hit[0] = k & ~pad0[0]; let[0] = pad0[0] & ~k;
}

/* two guns on one alien: twice the damage. xt: when each marine last hit it, 0 = long ago */
static u8 xt[2][NE], xn;
u8 cross(u8 i, u8 own, u8 dmg) NONBANKED {
  u8 a; if (!co) return dmg;
  a = xt[own^1][i]; xt[own][i] = tick | 1; if (!a || (u8)(tick-a) > 30) return dmg;
  if (!(tick & 3)) fx_new(X_ZAP, ex[i], ey[i]-4, 4, 0); return dmg > 127 ? 255 : dmg+dmg;
}
void cross_age(void) NONBANKED { u8 i = tick & 15; if ((u8)(tick-xt[0][i]) > 30) xt[0][i] = 0; if ((u8)(tick-xt[1][i]) > 30) xt[1][i] = 0; }
void cross_new(u8 i) NONBANKED { xt[0][i] = xt[1][i] = 0; }
