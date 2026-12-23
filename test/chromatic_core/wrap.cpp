// The Chromatic's own core behind the same calls as the SameBoy wrapper (test/sameboy_core/wrap.c), with a cartridge (MBC5, RAM) on its pins.
#include "Vgb.h"
#include "Vgb___024root.h"
#include <cstring>
#include <cstdlib>
#include <unistd.h>
double sc_time_stamp() { return 0; }
#define R(x) m->t->rootp->tb__DOT__e__DOT__u_gb__DOT__##x
#define T(x) t->rootp->tb__DOT__##x
/* the line that is really being drawn: early in line 153 the counter already shows 0, as on the real chip, and stays there for almost two lines */
#define LINE (R(video__DOT__vcnt_reset) ? 153 : (int)R(video__DOT__v_cnt))
typedef void (*hook_t)(void);
struct M { VerilatedContext *c; Vgb *t; uint8_t rom[0x800000], ram[0x8000]; int bank, rbank, ramon, mask; uint32_t px[23040], shown[23040]; int n, vbl; long idle; uint8_t wr1, vc; uint8_t vram[0x4000], pal[64]; unsigned w[16]; int at_snd, at_hook; hook_t hook; bool on, strobe, m1; uint16_t pc; int busy; unsigned v_last; uint8_t pend_bank; int full; int lost; };
static uint32_t ex(int c) { return c << 3 | c >> 2; }
static void cart(M *m) {
  Vgb *t = m->t; uint16_t a = T(A);
  if (!m->wr1 && T(WR)) {}                                     // the end of a write
  if (m->wr1 && !T(WR)) {                                      // a write begins: address and data are good
    uint8_t d = T(DO);
    if (a < 0x2000) m->ramon = (d & 15) == 10; else if (a < 0x3000) m->bank = (m->bank & 256) | d; else if (a < 0x4000) m->bank = (m->bank & 255) | (d & 1) << 8; else if (a < 0x6000) m->rbank = d & 15;
    else if (a >= 0xA000 && a < 0xC000 && m->ramon && !T(CS)) m->ram[(m->rbank & 3)*0x2000+(a & 0x1FFF)] = d;
  }
  m->wr1 = T(WR);
  t->din = a < 0x4000 ? m->rom[a] : a < 0x8000 ? m->rom[((m->bank & m->mask) << 14)+(a & 0x3FFF)] : a >= 0xA000 && a < 0xC000 && m->ramon ? m->ram[(m->rbank & 3)*0x2000+(a & 0x1FFF)] : 0xFF;
}
static inline void clk(M *m) {                                      // one cycle of hClk (16.8 MHz), two of pClk
  Vgb *t = m->t;
  t->hclk = 1; t->eval();                                           // pClk's edges next to hClk's rise change nothing that the later pair does not
  if (T(clkena) && m->n < 23040) { int d = T(data); m->px[m->n++] = ex(d & 31) | ex(d >> 5 & 31) << 8 | ex(d >> 10 & 31) << 16 | 0xFF000000u; }
  if (m->on) {
    if (R(hdma__DOT__hdma_rd) && T(lcdon) && !R(vram_cpu_allow)) { if (!m->lost++) { m->w[14]++; m->w[0]++; m->w[3] = m->pc; m->w[4] = R(hdma__DOT__hdma_target); } } else m->lost = 0;
    uint16_t a = R(cpu_addr); bool s = !R(cpu_wr_n_edge);
    if (s && !m->strobe) {
      int k = -1; if (a >= 0x8000 && a < 0xA000) k = R(vram_cpu_allow) ? -1 : 0; else if (a == 0xFF69 || a == 0xFF6B) k = R(vram_cpu_allow) ? -1 : 1; else if (a >= 0xFE00 && a < 0xFEA0) k = R(oam_cpu_allow) ? -1 : 2; else if (a == 0xFF55 && T(lcdon) && LINE < 144) m->w[12]++;
      if (k >= 0) { m->w[k]++; m->w[3] = m->pc; m->w[4] = a; }
    }
    m->strobe = s; bool f = !R(cpu_m1_n) && !R(cpu_rd_n);
    if (f && (!m->m1 || a != m->pc)) {
      m->pc = a; if ((a >= 0x8000 && a < 0xFF80)) m->w[6]++;
      if (a == m->at_snd) { int l = LINE; if (l < 144) { m->w[13]++; l += 154; } if (l > (int)m->w[7]) m->w[7] = l; }
      if (m->at_hook >= 0 && a == (m->at_hook & 0xFFFF) && (a < 0x4000 || m->bank == m->at_hook >> 16)) { m->w[10]++; if (m->busy && m->vbl-m->v_last > 1) m->w[11] += m->vbl-m->v_last-1; m->v_last = m->vbl; m->busy = 1; if (m->hook) m->hook(); }
    }
    m->m1 = f;
  }
  cart(m); t->hclk = 0; t->pclk = 1; t->eval(); cart(m); t->pclk = 0; t->eval();
  uint8_t v = R(video__DOT__v_cnt); bool end = v == 144 && m->vc != 144; m->vc = v;
  if (++m->idle > 4*70224+400) end = true;                          // no picture: the screen is off
  if (end) { m->full = m->n; memcpy(m->shown, m->px, sizeof m->px); m->n = 0; m->idle = 0; m->vbl++; }
}
static void look(M *m) { memcpy(m->vram, &R(vram0__DOT__dpram)[0], 0x2000); memcpy(m->vram+0x2000, &R(vram1__DOT__dpram)[0], 0x2000); }
extern "C" {
void m_key(M *m, int k, int d);
void m_dirty(M *m, unsigned r) { uint8_t *p = &R(wram__DOT__dpram)[0]; for (int i = 0; i < 32768; i++) { r = r*1103515245u+12345u; p[i] = r >> 16; } p = &R(zpram__DOT__dpram)[0]; for (int i = 0; i < 128; i++) { r = r*1103515245u+12345u; p[i] = r >> 16; } for (int i = 0; i < 32768; i++) { r = r*1103515245u+12345u; m->ram[i] = r >> 16; } }
M *m_new(const char *boot, const char *rom, int rate) {
  M *m = (M *)calloc(1, sizeof(M)); FILE *f = fopen(rom, "rb"); if (!f) return 0; { size_t n = fread(m->rom, 1, 0x800000, f); if (n < 0x8000 || n & (n-1)) return 0; m->mask = n/0x4000-1; } fclose(f); memset(m->ram, 0xFF, sizeof m->ram);
  char *old = getcwd(0, 0); if (chdir(getenv("CHROMA_DIR"))) return 0;                                   // the start-up program is read from there
  m->c = new VerilatedContext; m->c->randReset(0);                                               // as in the chip: what is not connected reads as zero (the save state port writes to all memories otherwise)
  m->t = new Vgb(m->c, "gb"); m->bank = 1; m->wr1 = 1; m->at_hook = -1;
  m_dirty(m, getenv("CHROMA_SEED") ? atoi(getenv("CHROMA_SEED")) : 7);                                // memory wakes up full of rubbish
  Vgb *t = m->t; t->reset_n = 0; t->keys = 0; t->din = 0xFF; for (int i = 0; i < 64; i++) clk(m); t->reset_n = 1; m->vbl = 0; m->n = 0; m->idle = 0; if (chdir(old)) {} free(old); return m;
}
void m_run(M *m, int n) { int t = m->vbl+n; while (m->vbl < t) clk(m); look(m); }
void m_key(M *m, int k, int d) { Vgb *t = m->t; if (d) t->keys |= 1 << k; else t->keys &= ~(1 << k); }
uint8_t *m_ram(M *m) { return &R(wram__DOT__dpram)[0]; }
uint8_t *m_cart(M *m) { return m->ram; }
uint8_t *m_dir(M *m, int w, int *n) { look(m); if (w == 3) { *n = 0x4000; return m->vram; } memcpy(m->pal, w == 8 ? &R(video__DOT__bgpd)[0] : &R(video__DOT__obpd)[0], 64); *n = 64; return m->pal; }
uint32_t *m_px(M *m) { return m->shown; }
int m_full(M *m) { return m->full; }
int m_rd(M *m, int a) { if (a < 0x4000) return m->rom[a]; if (a < 0x8000) return m->rom[((m->bank & m->mask) << 14)+(a & 0x3FFF)]; if (a >= 0xFE00 && a < 0xFEA0) return R(video__DOT__sprites__DOT__oam_data__DOT__dpram)[a & 255]; if (a >= 0xFF80) return R(zpram__DOT__dpram)[a & 127]; return 0xFF; }
void m_lines(M *m) { int n[144] = { 0 }, t = 0; for (int i = 0; i < 40; i++) { int o = m_rd(m, 0xFE00+i*4)-16; for (int y = o; y < o+16; y++) if (y >= 0 && y < 144) n[y]++; } for (int i = 0; i < 144; i++) { if (n[i] > (int)m->w[8]) m->w[8] = n[i]; if (n[i] > 10) t++; } m->w[9] += t; }
unsigned *m_watch(M *m, int snd, int hk, hook_t f) { memset(m->w, 0, sizeof m->w); m->w[5] = 0xE000; m->at_snd = snd; m->at_hook = hk; m->hook = f; m->busy = 0; m->on = true; return m->w; }
}
