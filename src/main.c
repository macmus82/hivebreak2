#include "hb.h"
#include "snd.h"
#include "ui.h"
/* HIVEBREAK 2. This file never leaves the first bank: interrupts, copies, small helpers. */
u8 __at(0xC000) oam[160]; u8 __at(0xC100) vqb[256]; u8 __at(0xC200) bgp[64]; u8 __at(0xC240) obp[64]; u8 __at(0xC280) hudb[64]; u8 __at(0xC2C0) mqb[64];
u8 __at(0xC300) cm[256]; u8 __at(0xC400) ex[16]; u8 __at(0xC410) ey[16]; u8 __at(0xC420) er[16];
volatile u8 ready, frames; u8 tick, vq_n, vq_h, vq_left, mq_n, pal_new, hud_new, hud_go, scx, scy, wy, lcdc_v, late; u8 on;
u8 *fd_p; u8 fd_t, fd_a, fd_bank; u16 rs, vrs; u8 pad[2], pad0[2], hit[2], let[2]; u8 co, me;
static u8 save_b;
void play(void) BANKED;

const u8 rl_at[N_WPN] = { 2,  1,  2,  3,  3,  2,  2,  2,  3,  1,  3,  1 };      /* read from two banks */
const i8 sn64[80] = { 0,6,12,19,24,30,36,41,45,49,53,56,59,61,63,64,64,64,63,61,59,56,53,49,45,41,36,30,24,19,12,6,0,-6,-12,-19,-24,-30,-36,-41,-45,-49,-53,-56,-59,-61,-63,-64,-64,-64,-63,-61,-59,-56,-53,-49,-45,-41,-36,-30,-24,-19,-12,-6,0,6,12,19,24,30,36,41,45,49,53,56,59,61,63,64 };

/* ---------------------------------------------------------------- the blank
   Nothing is worked out here. The game hands over a finished list (ready = 1) and this performs it. Every piece is
   started only while the screen line says there is time; what is left over is done in the next blank, and until then the
   game waits. Interrupts stay on, so the sample player and the cable are never late. */
FN void vbl_isr(void) __naked NONBANKED {
  __asm
    ldh a, (_SVBK_REG + 0)
    push af
    ld a, #1
    ldh (_SVBK_REG + 0), a
    ld hl, #_frames
    inc (hl)
    ld a, (_ready)
    or a
    jp z, 90$
    ld a, #0xC0
    call 0xFFE0            ; sprite table, from high memory
    ei
    ld a, (_scx)
    ldh (_SCX_REG + 0), a
    ld a, (_scy)
    ldh (_SCY_REG + 0), a
    ld a, (_wy)
    ldh (_WY_REG + 0), a
    ld a, (_lcdc_v)
    ldh (_LCDC_REG + 0), a
    ld a, (_pal_new)
    or a
    jr z, 20$
    ld e, a
    bit 0, e
    jr z, 12$
    ld hl, #_bgp
    ld a, #0x80
    ldh (_BCPS_REG + 0), a
    ld c, #0x69
    call 80$
12$:
    bit 1, e
    jr z, 13$
    ld hl, #_obp
    ld a, #0x80
    ldh (_OCPS_REG + 0), a
    ld c, #0x6B
    call 80$
13$:
    xor a
    ld (_pal_new), a
20$:
    ld a, (_vq_n)          ; pictures
    or a
    jr z, 40$
    ld b, a
    ldh a, (__current_bank)
    ld (_save_b), a
    ld a, (_vq_h)
    ld l, a
    ld h, #0xC1
21$:
    ldh a, (_LY_REG + 0)
    cp #144
    jr c, 30$
    cp #152
    jr nc, 30$
    ld a, (hl+)
    ldh (__current_bank), a
    ld (#0x2000), a
    ld a, (hl+)
    ldh (_VBK_REG + 0), a
    ld a, (hl+)
    ldh (_HDMA1_REG + 0), a
    ld a, (hl+)
    ldh (_HDMA2_REG + 0), a
    ld a, (hl+)
    ldh (_HDMA3_REG + 0), a
    ld a, (hl+)
    ldh (_HDMA4_REG + 0), a
    ld a, (hl+)
    ldh (_SVBK_REG + 0), a
    ld a, (hl)
    ldh (_HDMA5_REG + 0), a
    inc l
    dec b
    jr nz, 21$
30$:
    ld a, #1
    ldh (_SVBK_REG + 0), a
    ld a, l
    ld (_vq_h), a
    ld a, b
    ld (_vq_n), a
    xor a
    ldh (_VBK_REG + 0), a
    ld a, (_save_b)
    ldh (__current_bank), a
    ld (#0x2000), a
    ld a, b
    or a
    jr nz, 90$             ; no time left: the rest next time
40$:
    ld a, (_mq_n)          ; changed places on the map
    or a
    jr z, 60$
    ld b, a
    ldh a, (_LY_REG + 0)
    cp #144
    jr c, 90$
    cp #151
    jr nc, 90$
    ld c, b
    ld hl, #_mqb
41$:
    ld a, (hl+)
    ld e, a
    ld a, (hl+)
    ld d, a
    ld a, (hl+)
    ld (de), a
    inc hl
    dec b
    jr nz, 41$
    ld a, #1
    ldh (_VBK_REG + 0), a
    ld hl, #_mqb
42$:
    ld a, (hl+)
    ld e, a
    ld a, (hl+)
    ld d, a
    inc hl
    ld a, (hl+)
    ld (de), a
    dec c
    jr nz, 42$
    xor a
    ldh (_VBK_REG + 0), a
    ld (_mq_n), a
60$:
    xor a
    ld (_ready), a
90$:
    ei
    call _vbl_tail
    pop af
    ldh (_SVBK_REG + 0), a
    ret
80$:                       ; 64 bytes of colour
    ld b, #8
81$:
    .rept 8
    ld a, (hl+)
    ldh (c), a
    .endm
    dec b
    jr nz, 81$
    ret
  __endasm;
}
void vbl_tail(void) NONBANKED { snd_tick(); }



/* ---------------------------------------------------------------- lists for the blank */
void vq(u8 bank, u16 src, u16 dst, u8 n) NONBANKED {
  u8 *p = vqb+(u8)(vq_h+(vq_n << 3));
  *p++ = bank; *p++ = dst & 1; *p++ = src >> 8; *p++ = (u8)src; *p++ = (dst >> 8) & 0x1F; *p++ = (u8)dst & 0xF0; *p++ = dst & 2 ? 2 : 1; *p = n-1;
  vq_n++; n += 3; vq_left = vq_left > n ? vq_left-n : 0;
}
void mq(u16 at, u8 t, u8 a) NONBANKED { u8 *p; if (mq_n >= 16) return; p = mqb+(mq_n << 2); *p++ = (u8)at; *p++ = at >> 8; *p++ = t; *p = a; mq_n++; vq_left = vq_left > 2 ? vq_left-2 : 0; }

static u8 last_f, soft;                               /* the last blank we waited for; steps since then that didn't wait */
void frame(void) NONBANKED {
  u8 *p = oam+(on << 2), f;
  while (on < 40) { *p = 0; p += 4; on++; }           /* put the unused ones away */
  on = 0;
  if (hud_go) { hud_go = 0; vq(1, (u16)hudb, 0x9C00, 2); vq(1, (u16)hudb+32, 0x9C20, 2); }
  ready = 1;
  while (ready) { __asm__("halt\nnop"); }
  vq_h = 0; vq_n = 0; f = frames; late = f-last_f-1-soft; last_f = f; soft = 0;
  vq_left = 88;
  pads(); tick++;
}
/* the end of a step without a picture. What is queued can wait for the next step's picture while there is room for that
   one's too; then go straight on, so the time this step didn't use helps the next. (Boss films need theirs at once.) */
void half(void) NONBANKED {
  if (vq_left < 40 || mq_n > 4) { on = 40; frame(); return; }
  soft++; pads(); tick++;
}
void wait(u8 n) NONBANKED { while (n--) frame(); }

/* ---------------------------------------------------------------- small things */
void copy_far(u8 bank, const void *src, void *dst, u16 n) NONBANKED { u8 b = _current_bank; SWITCH_ROM(bank); memcpy(dst, src, n); SWITCH_ROM(b); }
u8 peek_far(u8 bank, u16 src) NONBANKED { u8 b = _current_bank, v; SWITCH_ROM(bank); v = *(const u8 *)src; SWITCH_ROM(b); return v; }
u8 rnd(void) NONBANKED { rs ^= rs << 7; rs ^= rs >> 9; rs ^= rs << 8; return (u8)rs; }
u8 vrnd(void) NONBANKED { vrs ^= vrs << 7; vrs ^= vrs >> 9; vrs ^= vrs << 8; return (u8)vrs; }
u8 rndn(u8 n) NONBANKED { return (u8)(((u16)rnd()*n) >> 8); }
i8 mul6(i8 s, u8 k) NONBANKED { return s < 0 ? -(i8)(((u16)(u8)-s*k) >> 6) : (i8)(((u16)(u8)s*k) >> 6); }
/* angle by the longer and the shorter side, both brought under 16 */
static const u8 atn[256] = { 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,0,5,8,8,8,8,8,8,8,8,8,8,8,8,8,8,0,3,6,8,8,8,8,8,8,8,8,8,8,8,8,8,0,2,5,7,8,8,8,8,8,8,8,8,8,8,8,8,0,2,4,6,7,8,8,8,8,8,8,8,8,8,8,8,0,2,3,5,6,7,8,8,8,8,8,8,8,8,8,8,0,1,3,4,5,6,7,8,8,8,8,8,8,8,8,8,0,1,2,4,5,6,7,7,8,8,8,8,8,8,8,8,0,1,2,3,4,5,6,7,7,8,8,8,8,8,8,8,0,1,2,3,4,5,6,6,7,7,8,8,8,8,8,8,0,1,2,3,4,4,5,6,6,7,8,8,8,8,8,8,0,1,2,2,3,4,5,5,6,7,7,8,8,8,8,8,0,1,2,2,3,4,4,5,6,6,7,7,8,8,8,8,0,1,1,2,3,3,4,5,5,6,6,7,7,8,8,8,0,1,1,2,3,3,4,4,5,6,6,6,7,7,8,8 };
u8 ang_to(u8 x0, u8 y0, u8 x1, u8 y1) NONBANKED {
  u8 ax, ay, q = 0, r;
  if (x1 >= x0) { ax = x1-x0; q |= 1; } else ax = x0-x1;
  if (y1 >= y0) ay = y1-y0; else { ay = y0-y1; q |= 2; }
  while ((ax | ay) & 0xF0) { ax >>= 1; ay >>= 1; }
  if (ax < ay) r = atn[(u8)(ay << 4) | ax]; else r = 16-atn[(u8)(ax << 4) | ay];
  if (q & 2) r = 32-r;                                /* measured from south towards west */
  return q & 1 ? (64-r) & 63 : r;
}
u8 dist8(u8 x0, u8 y0, u8 x1, u8 y1) NONBANKED { u8 a = x0 > x1 ? x0-x1 : x1-x0, b = y0 > y1 ? y0-y1 : y1-y0; u16 d = a > b ? (u16)a+(b >> 1)-(b >> 3) : (u16)b+(a >> 1)-(a >> 3); return d > 255 ? 255 : (u8)d; }

void spr(u8 y, u8 x, u8 t, u8 a) NONBANKED { u8 *p; if (on >= 40) return; p = oam+(on << 2); *p++ = y; *p++ = x; *p++ = t; *p = a; on++; }
/* fd_p: count, then (y, x, palette) of each piece */
static u8 fd_y, fd_x;
void fig_draw(u8 y, u8 x) NONBANKED {
  fd_y = y; fd_x = x;
  __asm
    ld a, (_on)
    ld e, a
    ld hl, #_fd_p
    ld a, (hl+)
    ld h, (hl)
    ld l, a
    ld a, (hl+)
    ld b, a
    add a, e
    cp #41
    jr nc, 9$
    ld (_on), a
    ld a, e
    add a, a
    add a, a
    ld e, a
    ld d, #0xC0
    ld a, (_fd_t)
    ld c, a
1$:
    ld a, (_fd_y)
    add a, (hl)
    inc hl
    ld (de), a
    inc e
    ld a, (_fd_x)
    add a, (hl)
    inc hl
    ld (de), a
    inc e
    ld a, c
    ld (de), a
    add a, #2
    ld c, a
    inc e
    ld a, (_fd_a)
    xor a, (hl)
    inc hl
    ld (de), a
    inc e
    dec b
    jr nz, 1$
9$:
  __endasm;
}

u8 wall(u8 x, u8 y) NONBANKED { return cm[(y & 0xF0) | (x >> 4)]; }
/* A = x, E = y: the first alien whose box holds the point. ex, ey, er lie 16 apart in one page */
u8 scan(u8 x, u8 y) __naked NONBANKED {
  x; y;
  __asm
    ld b, a
    ld c, e
    ld hl, #_er
1$:
    ld a, (hl)
    or a
    jr z, 4$
    ld d, a
    res 5, l
    ld a, b
    sub a, (hl)
    jr nc, 2$
    cpl
    inc a
2$:
    cp a, d
    jr nc, 3$
    set 4, l
    ld a, c
    sub a, (hl)
    jr nc, 5$
    cpl
    inc a
5$:
    cp a, d
    jr nc, 3$
    ld a, l
    and a, #0x0F
    ret
3$:
    ld a, l
    and a, #0x0F
    or a, #0x20
    ld l, a
4$:
    inc l
    bit 4, l
    jr z, 1$
    ld a, #0xFF
    ret
  __endasm;
}
/* A, E: from; on the stack: to. Walks the line in 2 to 32 steps of at most 16 pixels: 1 when nothing solid is in between */
u8 see(u8 x0, u8 y0, u8 x1, u8 y1) __naked NONBANKED {
  x0; y0; x1; y1;
  __asm
    ld b, a
    ld d, e
    ldhl sp, #2
    ld a, (hl+)
    ld e, (hl)
    sub a, b
    ldh (0xC0), a
    ld h, a
    sbc a, a
    ldh (0xC1), a
    jr z, 1$
    ld a, h
    cpl
    inc a
    ld h, a
1$:
    ld a, e
    sub a, d
    ldh (0xC2), a
    ld l, a
    sbc a, a
    ldh (0xC3), a
    ld a, l
    jr z, 2$
    cpl
    inc a
2$:
    cp a, h
    jr nc, 3$
    ld a, h
3$:
    swap a
    and a, #0x0F
    ld c, #2
    ld e, #7
4$:
    jr z, 5$
    sla c
    dec e
    srl a
    jr 4$
5$:
    dec c
    ld a, c
    ldh (0xC7), a
    ldh a, (0xC2)
    ld l, a
    ldh a, (0xC3)
    ld h, a
    ld c, e
6$:
    add hl, hl
    dec c
    jr nz, 6$
    ld a, l
    ldh (0xC8), a
    ld a, h
    ldh (0xC9), a
    ldh a, (0xC0)
    ld l, a
    ldh a, (0xC1)
    ld h, a
7$:
    add hl, hl
    dec e
    jr nz, 7$
    ld a, b
    ld b, d
    ld c, #0x80
    ld d, h
    ld e, l
    ld h, a
    ld l, c
8$:
    add hl, de
    ldh a, (0xC8)
    add a, c
    ld c, a
    ldh a, (0xC9)
    adc a, b
    ld b, a
    ld a, h
    swap a
    xor a, b
    and a, #0x0F
    xor a, b
    push hl
    ld l, a
    ld h, #0xC3
    bit 1, (hl)
    pop hl
    jr nz, 9$
    ldh a, (0xC7)
    dec a
    ldh (0xC7), a
    jr nz, 8$
    inc a
    jr 10$
9$:
    xor a
10$:
    pop hl
    add sp, #2
    jp (hl)
  __endasm;
}
/* how much of this frame is gone, in screen lines. Only pictures may depend on it, never the game */
u8 spent(void) NONBANKED {                             /* screen lines since this step should have begun; 255: it is late */
  u8 l, d = frames-last_f; if (d < soft) return 0; if (d != soft) return 255; l = LY_REG; return l > 143 ? l-144 : l+10;
}
u8 big_n, bu_sp;
static const u8 fx_look[33] = { 0,0,0, T_MUZ,3,2, T_SPARK,3,0, T_GORE0,3,0x21, T_BIT0,3,0x21, T_FLAME1,0,0x80, T_RING,4,2, 0,0,0, 0,0,0, 0,0,0, T_FLAME1,2,0xC0 };
u8 fx_new(u8 k, u8 x, u8 y, u8 t, u8 a) NONBANKED {
  static u8 nx; u8 i = 0; effect *f = fx;
  while (i < NF && f->k) { f++; i++; }
  if (i == NF) { do { nx = nx+1 == NF ? 0 : nx+1; f = fx+nx; } while (f->k == X_BOOM && ++i < NF+3); if (f->k == X_BOOM) return 255; i = nx; }
  f->k = k; f->x = x; f->y = y; f->t = t; f->a = a;
  if (k == X_BOOM) big_n++;
  else if (k == X_ZAP) { a = ((a+4) >> 3) & 3; f->q = a == 3 ? 0x24 : 4; f->p = a ? a == 2 ? T_ZAP1 : T_BEAM2 : T_ZAP0; f->m = a & 1 ? 0 : 0x10; }
  else { const u8 *q = fx_look+(k << 1)+k; f->p = *q++; f->q = *q++; f->m = *q; if (k == X_GORE) f->q = a; else if (k == X_STEAM && a) { f->p = T_FLAME0; f->q = 3; } }
  return i;
}
void gain(u8 n) NONBANKED { if (charge == CH_FULL) return; if (n >= CH_FULL-charge) { charge = CH_FULL; sfx(S_FULL); say(Y_FULL, 150); } else charge += n; }
void fx_clear(void) NONBANKED { memset(fx, 0, sizeof(effect)*NF); big_n = 0; }
static u8 cells[48];                                  /* pieces of video memory for the aliens. The other 16 belong to the big blasts, which only this console draws */
u8 cell_get(u8 n) NONBANKED { u8 i, k = 0; for (i = 0; i != 48; i++) { k = cells[i] ? 0 : k+1; if (k == n) { k = i+1-n; while (n) { cells[i] = 1; i--; n--; } return k; } } return 255; }
void cell_free(u8 c, u8 n) NONBANKED { while (n) { cells[c] = 0; c++; n--; } }
void flash(u8 st, u8 t) NONBANKED { if (!(opt & O_FLASH) && st < 5) return; light_st = st; light_t = t; }
void quake(u8 n) NONBANKED { if (shake < n && (opt & O_SHAKE)) shake = n; }

/* the room's map, kept in work RAM bank 2. Only registers and the stack may be used while that bank is in */
u8 mt_get(u16 at) NONBANKED { u8 v; SVBK_REG = 2; v = *(volatile u8 *)at; SVBK_REG = 1; return v; }
void mt_set(u16 o, u8 t, u8 a) NONBANKED { SVBK_REG = 2; *(volatile u8 *)(MT+o) = t; *(volatile u8 *)(MA+o) = a; SVBK_REG = 1; }

static const u8 dma_code[] = { 0xE0, 0x46, 0x3E, 0x28, 0x3D, 0x20, 0xFD, 0xC9 };
void main(void) NONBANKED {
  u16 i; u8 *p;
  disable_interrupts(); DISPLAY_OFF; cpu_fast(); SVBK_REG = 1;
  rs = 0xACE1; vrs = 0x1D2B;
  for (p = (u8 *)0xC000, i = 0x900; i; i--) *p++ = 0;                      /* consoles start with rubbish in here */
  for (p = (u8 *)0xDA00, i = 0x300; i; i--) *p++ = 0;
  for (i = 0; i < 8; i++) ((u8 *)0xFFE0)[i] = dma_code[i];
  _shadow_OAM_base = 0;
  for (VBK_REG = 1; ; VBK_REG = 0) { for (p = (u8 *)0x8000, i = 0x2000; i; i--) *p++ = 0; if (!(VBK_REG & 1)) break; }
  for (i = 0; i < 64; i++) { BCPS_REG = i; BCPD_REG = 0; OCPS_REG = i; OCPD_REG = 0; }
  WX_REG = 7; wy = 144;
  lcdc_v = 0xE7;                                       /* window map at 9C00, tiles at 8800, tall sprites */
  SCX_REG = SCY_REG = 0; STAT_REG = 0;
  vq_left = 88; TMA_REG = 128; TIMA_REG = 128; TAC_REG = 7;      /* 256 a second in double speed */
  snd_init(); add_VBL(vbl_isr); set_interrupts(VBL_IFLAG | TIM_IFLAG); LCDC_REG = lcdc_v; enable_interrupts();
  SWITCH_ROM(1);
  play();
}
