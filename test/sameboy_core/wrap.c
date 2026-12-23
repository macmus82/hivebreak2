#include "gb.h"
#include <stdlib.h>
#include <string.h>
typedef struct { GB_gameboy_t gb; uint32_t px[160*144], shown[160*144]; int vbl; uint64_t cyc; bool bit; void *partner; int16_t *aud; int an, amax; unsigned nser; uint16_t lo, hi; } M;
static uint32_t rgb(GB_gameboy_t *gb, uint8_t r, uint8_t g, uint8_t b) { return r | g << 8 | b << 16 | 0xFF000000u; }
static void vb(GB_gameboy_t *gb, GB_vblank_type_t t) { M *m = GB_get_user_data(gb); m->vbl++; memcpy(m->shown, m->px, sizeof m->px); }
static void smp(GB_gameboy_t *gb, GB_sample_t *s) { M *m = GB_get_user_data(gb); if (m->aud && m->an < m->amax) { m->aud[m->an*2] = s->left; m->aud[m->an*2+1] = s->right; m->an++; } }
static void bs(GB_gameboy_t *gb, bool b) { ((M *)GB_get_user_data(gb))->bit = b; }
static unsigned noise, nr;
static bool be(GB_gameboy_t *gb) { M *m = GB_get_user_data(gb), *p = m->partner; bool r; if (!p) return true; m->nser++; r = GB_serial_get_data_bit(&p->gb); { bool o = m->bit; if (noise) { nr = nr*1103515245u+12345u; if ((nr >> 8) % 1000000 < noise) r = !r; nr = nr*1103515245u+12345u; if ((nr >> 8) % 1000000 < noise) o = !o; nr = nr*1103515245u+12345u; if ((nr >> 8) % 4000000 < noise) return r; } GB_serial_set_data_bit(&p->gb, o); } return r; }
/* a bad cable: so many bits in a million arrive wrong, a quarter as many never arrive */
void m_noise(unsigned n) { noise = n; nr = 7; }
static void quiet(GB_gameboy_t *gb, const char *s, GB_log_attributes a) { }
M *m_new(const char *boot, const char *rom, int rate) {
  M *m = calloc(1, sizeof(M)); GB_init(&m->gb, GB_MODEL_CGB_E); GB_set_user_data(&m->gb, m); GB_set_log_callback(&m->gb, quiet); if (GB_load_boot_rom(&m->gb, boot) || GB_load_rom(&m->gb, rom)) return 0;
  GB_set_pixels_output(&m->gb, m->px); GB_set_rgb_encode_callback(&m->gb, rgb); GB_set_vblank_callback(&m->gb, vb); GB_set_color_correction_mode(&m->gb, GB_COLOR_CORRECTION_DISABLED);
  GB_set_sample_rate(&m->gb, rate); GB_apu_set_sample_callback(&m->gb, smp); if (rate) GB_set_highpass_filter_mode(&m->gb, GB_HIGHPASS_ACCURATE); return m;
}
void m_link(M *a, M *b) { a->partner = b; b->partner = a; GB_set_serial_transfer_bit_start_callback(&a->gb, bs); GB_set_serial_transfer_bit_start_callback(&b->gb, bs); GB_set_serial_transfer_bit_end_callback(&a->gb, be); GB_set_serial_transfer_bit_end_callback(&b->gb, be); }
void m_cut(M *a, M *b) { a->partner = b->partner = 0; }
/* a part of a frame, to choose how two screens lie in time */
void m_part(M *m, int cyc) { while (cyc > 0) cyc -= GB_run(&m->gb); }
int m_line(M *m) { return m->gb.current_line; }
void m_run(M *m, int n) { int t = m->vbl+n; while (m->vbl < t) GB_run(&m->gb); }
/* both machines side by side in time. skew: the second one's crystal is that many parts per million off */
void m_run2(M *a, M *b, int n, int ppm) { int t = a->vbl+n; while (a->vbl < t) { if (a->cyc*1000000 <= b->cyc*(uint64_t)(1000000+ppm)) a->cyc += GB_run(&a->gb); else b->cyc += GB_run(&b->gb); if (a->cyc > 1000000000 && b->cyc > 1000000000) { a->cyc -= 1000000000; b->cyc = (uint64_t)((b->cyc*(double)(1000000+ppm)-1e15)/(1000000+ppm)); } } }
void m_key(M *m, int k, int d) { GB_set_key_state(&m->gb, k, d); }
uint8_t *m_ram(M *m) { size_t s; uint16_t b; return GB_get_direct_access(&m->gb, GB_DIRECT_ACCESS_RAM, &s, &b); }
uint8_t *m_dir(M *m, int w, int *n) { size_t s; uint16_t b; uint8_t *p = GB_get_direct_access(&m->gb, w, &s, &b); *n = s; return p; }
uint32_t *m_px(M *m) { return m->shown; }
unsigned m_ser(M *m) { return m->nser; }
int m_rd(M *m, int a) { return GB_safe_read_memory(&m->gb, a); }
void m_aud(M *m, int16_t *p, int max) { m->aud = p; m->an = 0; m->amax = max; }
int m_an(M *m) { return m->an; }
void m_idle(M *m, int lo, int hi) { m->lo = lo; m->hi = hi; }
int m_waits(M *m) { return m->gb.pc >= m->lo && m->gb.pc <= m->hi; }

/* The strict eye. A real console silently drops writes that come while the screen is being drawn; this counts them, and
   a few other things that never show in a picture. w[]: 0 dropped tile writes, 1 dropped palette writes, 2 dropped sprite
   writes, 3 the program counter of the last one, 4 its address, 5 deepest stack, 6 code run outside the cartridge,
   7 screen line at which the video work was done, at worst (144-153 is the blank), 8 most sprites on one line,
   9 lines with more than ten, 10 frames looked at, 11 frames the game took too long for, 12 tile blocks copied outside
   the blank, 13 video work that took longer than one blank, 14 bytes the copier wrote while the screen was being drawn (also in 0) */
typedef void (*hook_t)(void);
static unsigned w[16]; static unsigned hist[64]; static int at_snd = -1, at_hook = -1, at_vsync = -1; static hook_t hook; static unsigned v_last; static int busy; static unsigned dirt;
/* every write to the cartridge's own memory, in order: address << 8 | value */
static uint32_t *sv_b; static int sv_n, sv_max; void m_saves(uint32_t *b, int max) { sv_b = b; sv_n = 0; sv_max = max; } int m_savesn(void) { return sv_n; }
/* the last 256 places the program was at before it first went astray: bank << 16 | address */
static uint32_t tr[256]; static unsigned trn; uint32_t *m_trace(unsigned *n) { *n = trn; return tr; }
static void *watched;
void m_dma(GB_gameboy_t *gb, uint16_t a) { GB_display_sync(gb); if (gb->vram_write_blocked && GB_get_user_data(gb) == watched) { w[14]++; w[0]++; w[3] = gb->pc; w[4] = 0x8000+a; } }
static bool wr(GB_gameboy_t *gb, uint16_t a, uint8_t v) {
  int k = -1;
  if (a >= 0xA000 && a < 0xC000 && gb->mbc_ram_enable && sv_b && sv_n < sv_max) sv_b[sv_n++] = (uint32_t)a << 8 | v;
  if (a >= 0x8000 && a < 0xA000) { GB_display_sync(gb); if (gb->vram_write_blocked) k = 0; }
  else if (a == 0xFF69 || a == 0xFF6B) { GB_display_sync(gb); if (gb->cgb_palettes_blocked) k = 1; }
  else if (a >= 0xFE00 && a < 0xFEA0) { GB_display_sync(gb); if (gb->oam_write_blocked) k = 2; }
  else if (a == 0xFF55 && (gb->io_registers[GB_IO_LCDC] & 0x80) && gb->current_line < 144) w[12]++;
  if (k >= 0) { w[k]++; w[3] = gb->pc; w[4] = a; }
  return true;
}
/* changes made by a test, on each machine at the very same step of the game (when it is about to read the pads) */
typedef struct { M *m; int at, tick, k, n, done; int w[64][2]; } pk_t; static pk_t pk[2];
/* the memory of two linked machines at the end of every single step: a ring of 64. The game reads the pads between two steps */
typedef struct { M *m; int at, k; unsigned n; uint8_t t[64], r[64][0x2000]; } st_t; static st_t st[2];
static void steps(GB_gameboy_t *gb, uint16_t a) { int i; for (i = 0; i < 2; i++) if (st[i].m && a == st[i].at && &st[i].m->gb == gb) { st_t *s = st+i; size_t z; uint16_t b; memcpy(s->r[s->n & 63], GB_get_direct_access(gb, GB_DIRECT_ACCESS_RAM, &z, &b), 0x2000); s->t[s->n & 63] = GB_safe_read_memory(gb, s->k); s->n++; } }
unsigned m_stepn(int slot) { return st[slot].n; }
uint8_t *m_stepr(int slot, unsigned n, int *tick) { *tick = st[slot].t[n & 63]; return st[slot].r[n & 63]; }
static void pokes(GB_gameboy_t *gb, uint16_t a) {
  steps(gb, a);
  int i, j; for (i = 0; i < 2; i++) if (pk[i].n && a == pk[i].at && &pk[i].m->gb == gb && GB_safe_read_memory(gb, pk[i].k) == pk[i].tick) { size_t z; uint16_t b; uint8_t *r = GB_get_direct_access(gb, GB_DIRECT_ACCESS_RAM, &z, &b); for (j = 0; j < pk[i].n; j++) r[pk[i].w[j][0]-0xC000] = pk[i].w[j][1]; pk[i].n = 0; pk[i].done++; }
}
static void exp_(GB_gameboy_t *gb, uint16_t a, uint8_t op) { (void)op; pokes(gb, a); }
void m_poke(int slot, M *m, int at, int tick_at, int tick, int *w, int n, int own) { pk_t *p = pk+slot; p->m = m; p->at = at; p->k = tick_at; p->tick = tick; memcpy(p->w, w, n*8); p->n = n; if (!own) GB_set_execution_callback(&m->gb, exp_); }
void m_steps(int slot, M *m, int at, int tick_at) { st[slot].at = at; st[slot].k = tick_at; st[slot].n = 0; st[slot].m = m; GB_set_execution_callback(&m->gb, exp_); }
int m_poked(int slot) { return !pk[slot].n; }
static int tk_at; static uint8_t tk_old;
/* where the game counts its steps */
void m_tick(int a) { tk_at = a; }
static void ex(GB_gameboy_t *gb, uint16_t a, uint8_t op) {
  pokes(gb, a);
  if (gb->sp >= 0xC000 && gb->sp < 0xE000 && gb->sp < w[5]) w[5] = gb->sp;
  if (!w[6]) tr[trn++ & 255] = (uint32_t)gb->mbc_rom_bank << 16 | a;
  if ((a >= 0x8000 && a < 0xFF80) || op == 0xFF) w[6]++;
  if (dirt && a == 0x100) { size_t n; uint16_t b; uint8_t *p = GB_get_direct_access(gb, GB_DIRECT_ACCESS_RAM, &n, &b); for (; n; n--) { dirt = dirt*1103515245u+12345u; *p++ = dirt >> 16; } p = GB_get_direct_access(gb, GB_DIRECT_ACCESS_HRAM, &n, &b); for (; n; n--) { dirt = dirt*1103515245u+12345u; *p++ = dirt >> 16; } dirt = 0; }
  if (GB_get_user_data(gb) != watched) return;
  if (a == at_snd) { int l = gb->current_line; if (l < 144) { w[13]++; l += 154; } if (l > (int)w[7]) w[7] = l; }
  if (at_hook >= 0 && a == (at_hook & 0xFFFF) && (a < 0x4000 || gb->mbc_rom_bank == at_hook >> 16)) { M *m = GB_get_user_data(gb); { int ex_ = 0, q; if (tk_at) { uint8_t tk = GB_safe_read_memory(gb, tk_at); ex_ = (uint8_t)(tk-tk_old); tk_old = tk; ex_ = ex_ && ex_ < 4 ? ex_-1 : 0; } /* steps that went on without waiting for a picture */
    q = ((int)m->vbl-(int)v_last-1-ex_)*154+(gb->current_line+10)%154; if (busy && q < 0) q = 0; if (busy && q >= 0) hist[q/11 > 63 ? 63 : q/11]++; w[10]++; if (busy && (int)m->vbl-(int)v_last > 1+ex_) w[11] += m->vbl-v_last-1-ex_; } v_last = m->vbl; busy = 1; if (hook) hook(); }
}
/* how many sprites share a line, as the console counts them */
void m_lines(M *m) {
  int n[144] = { 0 }, i, y, t = 0; for (i = 0; i < 40; i++) { int o = m->gb.oam[i*4]-16; for (y = o; y < o+16; y++) if (y >= 0 && y < 144) n[y]++; }
  for (i = 0; i < 144; i++) { if (n[i] > (int)w[8]) w[8] = n[i]; if (n[i] > 10) t++; } w[9] += t;
}
/* how long each step of the game took, in pieces of 11 screen lines (14 pieces are one frame) */
unsigned *m_hist(void) { return hist; }
unsigned *m_watch(M *m, int snd, int hk, hook_t f) { watched = m; memset(w, 0, sizeof w); memset(hist, 0, sizeof hist); w[5] = 0xE000; at_snd = snd; at_hook = hk; hook = f; busy = 0; GB_set_write_memory_callback(&m->gb, wr); GB_set_execution_callback(&m->gb, ex); return w; }
/* a console wakes up with rubbish in its memory: fill it at the moment the game starts. Call before running */
void m_dirty(M *m, unsigned seed) { dirt = seed; GB_set_execution_callback(&m->gb, ex); size_t n; uint16_t b; uint8_t *p = GB_get_direct_access(&m->gb, GB_DIRECT_ACCESS_CART_RAM, &n, &b); unsigned r = seed; for (; n; n--) { r = r*1103515245u+12345u; *p++ = r >> 16; } }

/* where the time goes: cycles by place in the cartridge (bank*0x4000+offset). Only steps of the game that took longer than
   `over` cycles are counted (0: all). fr: where the main loop goes to wait */
static uint32_t *prof; static unsigned p_at, p_n, p_over, p_fr, p_sum, p_steps; static uint64_t p_t; static unsigned (*p_buf)[2];
static void pex(GB_gameboy_t *gb, uint16_t a, uint8_t op) {
  M *m = GB_get_user_data(gb); uint64_t t = m->cyc; (void)op;
  if (p_at < 0x400000 && p_n < 400000) { p_buf[p_n][0] = p_at; p_buf[p_n++][1] = (unsigned)(t-p_t); p_sum += (unsigned)(t-p_t); }
  p_t = t; p_at = a < 0x4000 ? a : a < 0x8000 ? gb->mbc_rom_bank*0x4000+(a & 0x3FFF) : 0x400000;
  if (a == p_fr) { if (p_sum > p_over) { unsigned i; for (i = 0; i < p_n; i++) prof[p_buf[i][0]] += p_buf[i][1]; p_steps++; } p_n = p_sum = 0; }
  else if (gb->io_registers[GB_IO_LY] == 144 && !p_n) p_sum = 0;
}
int m_prof(M *m, uint32_t *p, int n, int over, int fr) { int t = m->vbl+n; if (!p_buf) p_buf = malloc(400000*8); prof = p; p_at = 0x400000; m->cyc = 0; p_t = 0; p_over = over; p_fr = fr; p_n = p_sum = p_steps = 0; GB_set_execution_callback(&m->gb, pex); while (m->vbl < t) m->cyc += GB_run(&m->gb); return p_steps; }

/* the same with a second machine on the cable */
int m_prof2(M *m, M *o, uint32_t *p, int n, int over, int fr) { int t = m->vbl+n; if (!p_buf) p_buf = malloc(400000*8); if (prof != p) { prof = p; p_at = 0x400000; m->cyc = 0; if (o) o->cyc = 0; p_t = 0; p_over = over; p_fr = fr; p_n = p_sum = 0; GB_set_execution_callback(&m->gb, pex); } { static int was; if (m->vbl != was) p_n = p_sum = 0, p_t = m->cyc; was = t; } p_steps = 0; while (m->vbl < t) { if (!o || m->cyc <= o->cyc) m->cyc += GB_run(&m->gb); else o->cyc += GB_run(&o->gb); } return p_steps; }

/* a diary: when each of these places was reached (which, vertical blanks so far, screen line). For either machine */
static int tl_at[16], tl_k; typedef struct { int who, which, vbl, line; } tl_t; static tl_t *tl; static int tl_n, tl_max; static M *tl_a;
static void tlx(GB_gameboy_t *gb, uint16_t a, uint8_t op) { int i; (void)op; for (i = 0; i < tl_k; i++) if (a == (tl_at[i] & 0xFFFF) && (a < 0x4000 || gb->mbc_rom_bank == tl_at[i] >> 16) && tl_n < tl_max) { M *m = GB_get_user_data(gb); tl[tl_n].who = m != tl_a; tl[tl_n].which = i; tl[tl_n].vbl = m->vbl; tl[tl_n++].line = (gb->current_line+10)%154; } }
void m_diary(M *a, M *b, int *at, int k, tl_t *out, int max) { int i; for (i = 0; i < k; i++) tl_at[i] = at[i]; tl_k = k; tl = out; tl_n = 0; tl_max = max; tl_a = a; GB_set_execution_callback(&a->gb, tlx); if (b) GB_set_execution_callback(&b->gb, tlx); }
int m_diary_n(void) { return tl_n; }
