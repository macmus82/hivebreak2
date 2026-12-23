#include "hb.h"
#include "snd.h"
/* Sound. The wave channel plays a stream from the cartridge, 32 samples 256 times a second: the drums, basses and choirs of the
   song, or for a moment an explosion, a roar or the suit's voice, while the song runs on silently underneath.
   Tone channel 1 has the tune; channel 2 the harmony, and sounds; channel 4 cymbals, and sounds. */
u16 mtick; u8 st_on, st_bank; u16 st_p, st_n; u8 nx_on, nx_bank; u16 nx_p, nx_n; u8 fx_bank; u16 fx_p, fx_n; u8 wav_on;      /* st_, nx_: five bytes in this order after the flag */
u8 song_now, mus_on = 1, sfx_on = 1;
#define NQ 6
u8 sq_[NQ], sq_w, sq_r;                                /* sounds asked for */
static const u8 *t_p, *z_p, *tp0; static u8 t_w, t_pr, z_w, z_pr, x_pr;      /* tone and noise sounds: place, frames left, importance */
typedef struct { const u8 *p; u8 n, note, v, f, ar, trig; u16 fr; } voice_t;
static voice_t c1, c2, c4;
static const u8 *so; static u8 so_b, s_R, s_n, s_loop, s_i; static u16 s_row, s_rows;

/* 256 times a second */
void tim_isr(void) __naked NONBANKED {
  __asm
    push af
    push hl
    ld a, (_lk_clock)      ; this console gives the clock for the cable: a byte at every tick, the music at every other
    or a
    jr z, 0$
    ldh a, (_SC_REG + 0)
    bit 7, a
    jr nz, 10$
    ld a, #0x81
    ldh (_SC_REG + 0), a
10$:
    ld hl, #_lk_half
    ld a, (hl)
    xor a, #1
    ld (hl), a
    jr z, 0$
    pop hl
    pop af
    reti
0$:
    push bc
    push de
    ldh a, (_SVBK_REG + 0)
    push af
    ld a, #1
    ldh (_SVBK_REG + 0), a
    ld d, #0
    ld hl, #_mtick
    inc (hl)
    jr nz, 1$
    inc hl
    inc (hl)
1$:
    ld a, (_st_on)
    or a
    jr z, 4$
    ld a, (_st_bank)
    ld d, a
    ld hl, #_st_p
    ld a, (hl)
    ld c, a
    add a, #16
    ld (hl+), a
    ld b, (hl)
    jr nc, 2$
    inc (hl)
    bit 7, (hl)
    jr z, 2$
    ld (hl), #0x40
    ld hl, #_st_bank
    inc (hl)
2$:
    ld hl, #_st_n
    ld a, (hl)
    sub a, #1
    ld (hl+), a
    ld a, (hl)
    sbc a, #0
    ld (hl-), a
    or a, (hl)
    jr nz, 4$
    ld a, (_nx_on)         ; the next stretch follows without a gap
    ld (_st_on), a
    ld a, (_nx_bank)
    ld (_st_bank), a
    ld hl, #_nx_p
    ld a, (hl+)
    ld (_st_p), a
    ld a, (hl)
    ld (_st_p + 1), a
    ld hl, #_nx_n
    ld a, (hl+)
    ld (_st_n), a
    ld a, (hl)
    ld (_st_n + 1), a
4$:
    ld hl, #_fx_n
    ld a, (hl+)
    or a, (hl)
    jr z, 6$
    ld a, (hl-)
    ld b, a
    ld a, (hl)
    sub a, #1
    ld (hl+), a
    ld a, b
    sbc a, #0
    ld (hl), a
    ld a, (_fx_bank)
    ld d, a
    ld hl, #_fx_p
    ld a, (hl)
    ld c, a
    add a, #16
    ld (hl+), a
    ld b, (hl)
    jr nc, 6$
    inc (hl)
6$:
    ld a, d
    or a
    jr nz, 7$
    ld hl, #_wav_on
    or a, (hl)
    jr z, 9$
    ld (hl), #0
    xor a
    ldh (_NR30_REG + 0), a
    jr 9$
7$:
    ld (#0x2000), a
    ld h, b
    ld l, c
    ld a, #1
    ld (_wav_on), a
    ldh a, (_NR51_REG + 0)
    ld b, a
    and a, #0xBB
    ldh (_NR51_REG + 0), a
    xor a
    ldh (_NR30_REG + 0), a
    ld c, #0x30
    .rept 16
    ld a, (hl+)
    ldh (c), a
    inc c
    .endm
    ld a, #0x80
    ldh (_NR30_REG + 0), a
    ld a, #0x87
    ldh (_NR34_REG + 0), a
    ld a, b
    ldh (_NR51_REG + 0), a
    ldh a, (__current_bank)
    ld (#0x2000), a
9$:
    pop af
    ldh (_SVBK_REG + 0), a
    pop de
    pop bc
    pop hl
    pop af
    reti
  __endasm;
}
void sio_isr(void) __naked NONBANKED;
/* both here: the linker shifts vectors that come from different files */
ISR_VECTOR(VECTOR_TIMER, tim_isr)
ISR_VECTOR(VECTOR_SERIAL, sio_isr)

void sfx(u8 n) NONBANKED { u8 w = sq_w+1; if (w == NQ) w = 0; if (w == sq_r || !sfx_on) return; sq_[sq_w] = n; sq_w = w; }
void snd_init(void) NONBANKED { NR52_REG = 0x80; NR51_REG = 0xFF; NR50_REG = 0x77; NR10_REG = 8; NR12_REG = NR22_REG = NR42_REG = 0; NR14_REG = NR24_REG = NR44_REG = 0x80; NR30_REG = 0; NR32_REG = 0x20; NR33_REG = 0; }

/* a part of the song: its stream, and the notes of three channels */
static const u8 *sec_at(u8 i) NONBANKED { const u8 *q = so+4+s_n; i = so[4+i]; while (i) { q += 11; i--; } return q; }
static void sec_notes(const u8 *q) NONBANKED {
  c1.p = so+(q[5] | (u16)q[6] << 8); c2.p = so+(q[7] | (u16)q[8] << 8); c4.p = so+(q[9] | (u16)q[10] << 8); c1.n = c2.n = c4.n = 0;
  s_rows = 0; { u16 n = q[3] | (u16)q[4] << 8; while (n >= s_R) { n -= s_R; s_rows++; } }
}
static void sec_next(void) NONBANKED {                      /* tells the interrupt what comes after this part */
  u8 i = s_i+1; const u8 *q; if (i == s_n) { if (s_loop == 255) { nx_on = 0; return; } i = s_loop; }
  q = sec_at(i); nx_bank = q[0]; nx_p = q[1] | (u16)q[2] << 8; nx_n = q[3] | (u16)q[4] << 8; nx_on = 1;
}
void song(u8 n) NONBANKED {
  u8 b = _current_bank; const u8 *q; if (n == song_now) return;
  __critical { st_on = nx_on = 0; } song_now = 0; NR12_REG = 0; NR14_REG = 0x80; if (!t_p) { NR22_REG = 0; NR24_REG = 0x80; }
  if (!n || !mus_on) { song_now = 0; return; }
  so_b = song_t[n-1].bank; so = song_t[n-1].p; SWITCH_ROM(so_b);
  s_R = so[0]; s_n = so[1]; s_loop = so[2]; s_i = 0; q = sec_at(0); sec_notes(q); c1.v = c2.v = 0; c1.note = c2.note = 0; sec_next();
  __critical { st_bank = q[0]; st_p = q[1] | (u16)q[2] << 8; st_n = q[3] | (u16)q[4] << 8; mtick = 0; s_row = 0; st_on = 1; song_now = n; }
  SWITCH_ROM(b);
}

/* cymbals: loudness, colour */
static const u8 hat_v[7] = { 0, 0x51, 0x62, 0x91, 0x31, 0xA5, 0x2B }, hat_c[7] = { 0, 0x02, 0x01, 0x33, 0x10, 0x12, 0x57 };
static void take(voice_t *c) NONBANKED {
  u8 k; while (1) { k = *c->p++; if (k == 255) { c->n = 255; c->note = 0; c->trig = 2; c->p--; return; } if (k < 0xC0) break; c->v = k & 0x3F; }
  c->note = k; c->n = *c->p++; c->trig = k ? 1 : 2; c->f = 0;
}
static void row(void) NONBANKED {
  if (!s_rows) { if (++s_i == s_n) { if (s_loop == 255) { song_now = 0; return; } s_i = s_loop; } sec_notes(sec_at(s_i)); sec_next(); }
  s_rows--;
  if (!c1.n) take(&c1); c1.n--; if (!c2.n) take(&c2); c2.n--;
  if (!c4.n) { u8 k = *c4.p++; if (k == 255) { c4.p--; c4.n = 255; k = 0; } else c4.n = *c4.p++; if (k && !z_p) { NR42_REG = hat_v[k]; NR43_REG = hat_c[k]; NR44_REG = 0x80; } } c4.n--;
}
static const i8 vib[8] = { 0, 1, 2, 1, 0, -1, -2, -1 };
/* what both tune channels do every frame: second colour, broken chords, trembling. Leaves the pitch in fr */
static u8 v_new, v_duty, v_env;
static u8 shape(voice_t *c) NONBANKED {
  const u8 *v = voices[c->v]; u8 k = c->f, n = c->note-1; u16 f;
  v_new = c->trig; c->trig = 0; if (!c->note) return v_new; 
  v_duty = v[6] && k >= v[6] ? v[5] : v[0]; v_env = v[1]; if (k < 250) c->f = k+1;
  if (v[2]) { const u8 *a = arps[v[2]]; n += a[(k >> 1) & 3]; }
  if (n > 83) n = 83; f = note_f[n];
  if (v[3] && k > v[4]) { i8 d = vib[(k >> 1) & 7]; if (v[3] > 2) d += d; if (v[3] > 3) d += d; f += d; }
  c->fr = f; return 1;
}
void snd_tick(void) NONBANKED {
  u8 b = _current_bank, k;
  if (sq_r != sq_w) {                                          /* sounds asked for: the more important ones win */
    SWITCH_ROM(B_SFX);
    while (sq_r != sq_w) {
      const u8 *q; k = sq_[sq_r]; if (++sq_r == NQ) sq_r = 0; q = (const u8 *)A_SFX+(u16)k*6; k = q[0];
      if (q[1] && (!(fx_n) || k >= x_pr)) { const u8 *s = (const u8 *)A_SFX+(u16)N_SND*6+(u16)(q[1]-1)*5; x_pr = k; __critical { fx_bank = s[0]; fx_p = s[1] | (u16)s[2] << 8; fx_n = s[3] | (u16)s[4] << 8; } }
      if (q[3] && (!t_p || k >= t_pr)) { t_p = (const u8 *)(q[2] | (u16)q[3] << 8); t_w = 0; t_pr = k; NR22_REG = 0; }
      if (q[5] && (!z_p || k >= z_pr)) { z_p = (const u8 *)(q[4] | (u16)q[5] << 8); z_w = 0; z_pr = k; }
    }
  }
  if (t_p || z_p) {
    SWITCH_ROM(B_SFX);
    if (t_p) { if (t_w) t_w--; if (!t_w) { t_w = *t_p++; if (!t_w) { t_p = 0; NR22_REG = 0; NR24_REG = 0x80; c2.trig = c2.note ? 3 : 2; } else { NR21_REG = *t_p++; NR22_REG = *t_p++; NR23_REG = *t_p++; NR24_REG = *t_p++; } } }
    if (z_p) { if (z_w) z_w--; if (!z_w) { z_w = *z_p++; if (!z_w) { z_p = 0; NR42_REG = 0; NR44_REG = 0x80; } else { k = *z_p++; if (z_p[1]) NR42_REG = k; NR43_REG = *z_p++; k = *z_p++; if (k) NR44_REG = k; } } }
  }
  if (song_now) {
    SWITCH_ROM(so_b);
    while (song_now && (i16)(mtick-s_row) >= 0) { s_row += s_R; row(); }
    if (shape(&c1)) {
      if (v_new & 2) { if (!c1.note) { NR12_REG = 0; NR14_REG = 0x80; } }
      if (c1.note) { NR11_REG = v_duty; if (v_new) NR12_REG = v_env; NR13_REG = (u8)c1.fr; NR14_REG = (c1.fr >> 8) | (v_new ? 0x80 : 0); }
    }
    if (shape(&c2) && !t_p) {
      if (v_new & 2) { NR22_REG = 0; NR24_REG = 0x80; }
      if (c2.note && v_new != 2) { NR21_REG = v_duty; if (v_new == 1) NR22_REG = v_env; NR23_REG = (u8)c2.fr; NR24_REG = (c2.fr >> 8) | (v_new == 1 ? 0x80 : 0); }
    }
  }
  SWITCH_ROM(b);
}
