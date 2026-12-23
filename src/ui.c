#pragma bank 11
#include "hb.h"
#include "snd.h"
#include "ui.h"
#include "texts.h"
#undef FN
#define FN static
/* Title, story, armoury, the ends, and the cartridge's memory. Every screen is put together in the dark or in work RAM
   and arrives in one piece. */
u8 __at(0xD100) tm_[576]; u8 __at(0xD340) ta_[576];          /* the words of the screen: letters and their colours, 18 rows of 32 */
u16 __at(0xD580) want[64]; static u8 dirty_[18], black;
#define TXT 0x0F                                          /* colours 7, letters live in the second bank */
#define TX(p) (8 | (p))

FN void now_(void) { while (vq_left < 88) frame(); }
FN void show(void) { u8 y; for (y = 0; y != 18; y++) if (dirty_[y]) { if (vq_left < 12) return; vq(1, (u16)tm_+((u16)y << 5), 0x9800+((u16)y << 5), 2); vq(1, (u16)ta_+((u16)y << 5), 0x9801+((u16)y << 5), 2); dirty_[y] = 0; } }
FN void tick_(void) { show(); frame(); }
FN u16 lit(u16 c, u8 k) { u8 r = c & 31, g = (c >> 5) & 31, b = (c >> 10) & 31; r = (r*k) >> 3; g = (g*k) >> 3; b = (b*k) >> 3; return r | (u16)g << 5 | (u16)b << 10; }
FN void light(u8 k) { u8 i; u16 *b = (u16 *)bgp; for (i = 0; i != 64; i++) b[i] = lit(want[i], k); pal_new = P_BG | P_OB; }
FN void dark_(void) { u8 k; if (black) return; memcpy(want, bgp, 128); for (k = 7; k != 255; k--) { light(k); tick_(); } black = 1; }
FN void lit_(void) { u8 k; for (k = 1; k != 9; k++) { light(k); tick_(); } black = 0; }
FN void put(u8 x, u8 y, u8 c, u8 a) { u16 o = ((u16)y << 5)+x; tm_[o] = c-32; ta_[o] = a; dirty_[y] = 1; }
FN void print(u8 x, u8 y, const char *s, u8 a) { u8 x0 = x; while (*s) { if (*s == '\n') { y++; x = x0; } else put(x++, y, *s, a); s++; } }
FN void clear(u8 y, u8 n) { while (n) { u16 o = (u16)y << 5; memset(tm_+o, 0, 32); memset(ta_+o, TXT, 32); dirty_[y] = 1; y++; n--; } }
/* heavy letters, the ones of the status bar */
FN u8 heavy(char c) { return c >= 'A' && c <= 'Z' ? 201+c-'A' : c >= '0' && c <= '9' ? 227+c-'0' : c == '-' ? 239 : c == '/' ? 240 : c == ':' ? 241 : c == '!' ? 238 : c == '.' ? 237 : 200; }
FN void bold(u8 x, u8 y, const char *s, u8 a) { while (*s) { u16 o = ((u16)y << 5)+x; tm_[o] = heavy(*s++); ta_[o] = a; dirty_[y] = 1; x++; } }
FN u8 len(const char *s) { u8 n = 0; while (*s++) n++; return n; }
FN void num(u8 x, u8 y, u16 n, u8 a) { char b[6]; u8 i = 5; b[5] = 0; do { b[--i] = '0'+n%10; n /= 10; } while (n); print(x, y, b+i, a); }
FN void clock_(u8 x, u8 y, u16 s, u8 a) { u16 m = s/60; u8 r = s%60; if (m > 99) m = 99; put(x, y, '0'+(u8)m/10, a); put(x+1, y, '0'+(u8)m%10, a); put(x+2, y, ':', a); put(x+3, y, '0'+r/10, a); put(x+4, y, '0'+r%10, a); }

static const u16 txt_pal[4] = { 0x0C41, 0x0C41, 0x1E9F, 0x6FBF };
FN void letters_in(void) { vq(ART(LETTERS), 0x9001, 64); now_(); vq(ART(LETTERS)+1024, 0x9401, 32); vq(ART(HUD), 0x8C81, 50); now_(); vq(ART(HUD)+800, 0x8FA1, 6); now_(); }
FN void begin_(void) { dark_(); memset(bgp, 0, 128); pal_new = P_BG | P_OB; scx = scy = 0; wy = 144; now_(); frame(); }
/* a picture and room for words below it */
FN void picture(u8 n) {
  u8 b = pics[n].bank; u16 p = (u16)pics[n].p, k, d; u8 c;
  begin_(); k = peek_far(b, p) | (u16)peek_far(b, p+1) << 8; copy_far(b, (u8 *)(p+8), want, 56); memcpy(want+28, txt_pal, 8); memcpy(want+32, obj_pal, 40); copy_far(b, (u8 *)(p+64), tm_, 1152); for (c = 0; c != 18; c++) dirty_[c] = 0;
  vq(b, p+64, 0x9800, 36); vq(b, p+640, 0x9801, 36); now_(); p += 1216; d = 0x8800;
  while (k) { c = k > 64 ? 64 : k; vq(b, p, d, c); now_(); p += (u16)c << 4; k -= c; d += (u16)c << 4; if (d == 0x9800) d = 0x8801; }
  letters_in();
}
FN void plain(void) { begin_(); memset(want, 0, 128); memcpy(want+24, txt_pal, 8); memcpy(want+28, txt_pal, 8); memcpy(want+32, obj_pal, 40); clear(0, 18); show(); now_(); show(); now_(); show(); now_(); letters_in(); }
#define KEYS (hit[0] | hit[1])                              /* with two consoles both players can press */
#define HELD (pad[0] | pad[1])
#define OKAY (J_A | J_START)

/* ---------------------------------------------------------------- words that are typed */
FN u8 page(const char *s, u8 y) {                            /* 1: skip everything */
  u8 x = 0, x0 = y, n = 0, q; clear(y, 5); tick_();
  while (*s) {
    if (*s == '\n') { y++; x = 0; } else { put(x++, y, *s, TXT); if (*s != ' ' && !(n++ & 1)) sfx(S_TYPE); }
    q = s[0]; s++; tick_(); if (!(HELD & (J_A | J_B))) tick_(); if (q == '.' || q == ':') { for (q = 0; q != 8 && !(HELD & (J_A | J_B)); q++) tick_(); } if (KEYS & J_START) return 1;
  }
  for (n = 0; ; n++) { put(19, x0+4, n & 16 ? ' ' : 127, TXT); tick_(); if (KEYS & J_START) return 1; if (KEYS & J_A) break; }
  sfx(S_OK); return 0;
}
/* the pictures from a to b with their words */
void ui_story(u8 a, u8 b) BANKED { u8 i; for (; a <= b; a++) { picture(a+1); lit_(); for (i = st_first[a]; i != st_first[a+1]; i++) if (page(st_page[i], 13)) { if (a < 12) { dark_(); return; } } dark_(); } }

/* ---------------------------------------------------------------- the cartridge's memory. Two places take turns: the newest one that adds up counts, so
   the power can go at any moment and at most the last room is lost */
save_t __at(0xD600) sv; rec_t __at(0xD680) rec; u8 opt;
#define SLOT(i) ((u8 *)(0xA000+((u16)(i) << 8)))
FN u16 sum(const u8 *p, u8 n) { u8 a = 0x5A, b = 0xC3; while (n) { a += *p++; b += a; b = b << 1 | b >> 7; n--; } return a | (u16)b << 8; }
static u8 seq_[3], at_[3], alone;                           /* alone: the cable went, this game is nobody's to save */
FN u8 get_(u8 s, void *to, u8 n) {                           /* n: size with counter and sum at the end */
  u8 i, g, r = 255; ENABLE_RAM; SWITCH_RAM(0);
  for (i = 0; i != 2; i++) { u8 *p = SLOT(s+i); if (p[0] != 0x42 || (p[n-2] | (u16)p[n-1] << 8) != sum(p, n-2)) continue; g = p[1]; if (r == 255 || (i8)(g-seq_[s >> 1]) > 0) { r = i; seq_[s >> 1] = g; } }
  if (r != 255) { memcpy(to, SLOT(s+r), n); at_[s >> 1] = r; } DISABLE_RAM; return r != 255;
}
FN void set_(u8 s, void *from, u8 n) {
  u8 *f = from, *p, i; u16 c; f[0] = 0x42; f[1] = ++seq_[s >> 1]; c = sum(f, n-2); f[n-2] = (u8)c; f[n-1] = c >> 8; at_[s >> 1] ^= 1; p = SLOT(s+at_[s >> 1]);
  ENABLE_RAM; SWITCH_RAM(0); p[0] = 0; for (i = 1; i != n; i++) p[i] = f[i]; p[0] = 0x42; DISABLE_RAM;
}
void save_game(void) BANKED { if (lk_why) alone = 1; if (!alone) set_(co ? 4 : 0, &sv, sizeof sv); }      /* games for two have their own place */
void save_rec(void) BANKED { set_(2, &rec, sizeof rec); }
void ui_home(void) BANKED { alone = lk_why = 0; if (!get_(0, &sv, sizeof sv)) memset(&sv, 0, sizeof sv); }                 /* the game for one is the one to go on with */
void ui_boot(void) BANKED {
  black = 1; at_[0] = at_[1] = at_[2] = 1; seq_[0] = seq_[1] = seq_[2] = 0; ui_home(); if (!get_(2, &rec, sizeof rec)) { memset(&rec, 0, sizeof rec); rec.opt = O_SHAKE | O_FLASH | O_MUSIC; seq_[1] = 0; } opt = rec.opt; mus_on = opt & O_MUSIC ? 1 : 0;
  vq(ART(FX), 0x8200, 32); now_(); vq(ART(FX)+512, 0x8400, 64); now_();
}

/* ---------------------------------------------------------------- one line to choose from: left and right */
FN void choice(const char *s, u8 y) { u8 n = len(s), x = (20-n) >> 1; clear(y, 1); bold(x, y, s, TXT); put(x-2, y, '{', TXT); put(x+n+1, y, '}', TXT); }
FN void under(const char *s, u8 y) { clear(y, 1); print((20-len(s)) >> 1, y, s, TXT); }
static const char *const mode_n[8] = { "CONTINUE", "NEW GAME", "LAST STAND", "BOSS RUSH", "LINK CABLE", "OPTIONS", "EASY", "HARD" };
static const char *const mode_t[8] = { "", "Port Meridian awaits", "How long can you?", "Ten giants, timed", "Two consoles", "", "Die: the room again", "Die: the area again" };
FN u8 pick_(const u8 *l, u8 n, u8 i) {                       /* 255: back */
  u8 was = co;
  while (1) {
    choice(mode_n[l[i]], 16); if (l[i] == M_CONT) { clear(17, 1); print(3, 17, "Area", TXT); put(8, 17, '0'+sv.area, TXT); print(10, 17, sv.diff ? "Hard" : "Easy", TXT); } else under(mode_t[l[i]], 17);
    do { tick_(); vrs += 77; rs += 3; } while (!KEYS && was == co); if (was != co) return 255;
    if (KEYS & J_LEFT) { i = i ? i-1 : n-1; sfx(S_MOVE); } else if (KEYS & J_RIGHT) { i = i+1 == n ? 0 : i+1; sfx(S_MOVE); }
    if (KEYS & OKAY) { sfx(S_OK); return i; } if (KEYS & J_B) { sfx(S_BACK); return 255; }
  }
}
FN void options(void) {
  static const char *const on_[4] = { "SCREEN SHAKE", "FLASHES", "MUSIC", "ERASE GAME" }; u8 i = 0, k, n, sure = 0;
  while (1) {
    choice(on_[i], 16); clear(17, 1); if (i == 3) print(2, 17, sure ? "A once more: gone" : "A: erase the game", TXT); else print(6, 17, opt & (1 << i) ? "A: is ON " : "A: is OFF", TXT);
    do tick_(); while (!hit[0]); k = hit[0]; n = sure; sure = 0;
    if (k & J_LEFT) { i = (i-1) & 3; sfx(S_MOVE); } if (k & J_RIGHT) { i = (i+1) & 3; sfx(S_MOVE); }
    if (k & J_A) { if (i == 3) { if (n) { memset(&sv, 0, sizeof sv); set_(0, &sv, sizeof sv); set_(0, &sv, sizeof sv); sfx(S_BOOM); return; } sure = 1; sfx(S_WARN); } else { opt ^= 1 << i; rec.opt = opt; if (i == 2) { mus_on = opt & O_MUSIC ? 1 : 0; song(mus_on ? M_TITLE : 0); } sfx(S_OK); } }
    if (k & (J_B | J_START)) { save_rec(); sfx(S_BACK); return; }
  }
}
/* -> which game; the difficulty goes to diff */
u8 ui_title(void) BANKED {
  u8 l[6], n, i = 0, r; static const u8 dl[2] = { M_EASY, M_HARD };
  picture(0); song(M_TITLE); clear(16, 2); choice("PRESS START", 16); lit_();
  while (!(hit[0] & (OKAY | J_B))) { tick_(); rs += 7; } sfx(S_TITLE);
  while (1) {
    n = 0; if (sv.area) l[n++] = M_CONT; l[n++] = M_NEW; l[n++] = M_STAND; l[n++] = M_RUSH; l[n++] = M_LINK; l[n++] = M_OPT; if (i >= n) i = 0;
    r = pick_(l, n, i); if (r == 255) continue; i = r; r = l[r];
    if (r == M_OPT) { options(); continue; }
    if (r == M_CONT) diff = sv.diff; else if (r != M_LINK) { u8 q = pick_(dl, 2, diff); if (q == 255) continue; diff = q; }
    if (!rs) rs = 0xACE1; song(0); dark_(); return r;
  }
}

/* two consoles: wait for the other one, then both see the same menu and either player can choose. Which game, or 255 */
u8 ui_link(void) BANKED {
  u8 l[4], n, i, r, t = 0; static const u8 dl[2] = { M_EASY, M_HARD };
  picture(0); lk_why = 0; if (!get_(4, &sv, sizeof sv)) memset(&sv, 0, sizeof sv); clear(16, 2); bold(3, 16, "LOOKING FOR", TXT); bold(15, 16, "P2", TXT); under("B: back", 17); lit_(); SC_REG = 0x80;
  while (1) { tick_(); if (hit[0] & J_B) { SC_REG = 0; sfx(S_BACK); dark_(); return 255; } if (!(++t & 15)) { put(18, 16, t & 16 ? '.' : ' ', TXT); } if (!(t & 1) && link_try()) break; }
  sfx(S_TAG); for (i = 0; i != 18; i++) dirty_[i] = 0; clear(16, 2); choice("LINKED", 16); under(me ? "You are player 2" : "You are player 1", 17); for (i = 0; i != 70; i++) tick_(); i = 0;
  while (co) {
    n = 0; if (sv.area) l[n++] = M_CONT; l[n++] = M_NEW; l[n++] = M_STAND; l[n++] = M_RUSH; if (i >= n) i = 0;
    r = pick_(l, n, i); if (!co) break; if (r == 255) { link_stop(); dark_(); return 255; } i = r; r = l[r];
    if (r == M_CONT) diff = sv.diff; else { u8 q = pick_(dl, 2, 0); if (q == 255) continue; diff = q; }
    sides = 0;
    while (co) { choice(me ^ sides ? "YOU ARE MARA" : "YOU ARE COLE", 16); under("left/right: swap", 17); do tick_(); while (co && !KEYS); if (KEYS & (J_LEFT | J_RIGHT)) { sides ^= 1; sfx(S_MOVE); } if (KEYS & J_B) { sfx(S_BACK); break; } if (KEYS & OKAY) { sfx(S_OK); song(0); dark_(); return co ? r : 255; } }
  }
  clear(16, 2); choice("LINK LOST", 16); sfx(S_NO); for (i = 0; i != 120; i++) tick_(); dark_(); return 255;
}

/* ---------------------------------------------------------------- the armoury: which weapon each marine takes, and marks for the cores */
static u8 sel;
static const u8 mk_cost[3] = { 15, 30, 0 };
FN void small_(u8 n, u8 x, u8 y, u8 w, u8 h, u8 pal, u16 dst) {      /* a little picture: tiles to dst (second bank), colours into want */
  u8 b = smalls[n].bank, i, j, k = (dst-0x8800) >> 4; static u8 c[41]; u16 p = (u16)smalls[n].p; const u8 *q = c+16;
  copy_far(b, (u8 *)p, c, 16+w*h); memcpy(want+(pal << 2), c, n == 12 ? 8 : 16); p += (16+w*h+15) & 0xFFF0; vq(b, p, dst, w*h); k += 128;
  for (j = 0; j != h; j++) for (i = 0; i != w; i++) { u16 o = ((u16)(y+j) << 5)+x+i; tm_[o] = k++; ta_[o] = pal+*q++; } for (j = 0; j != h; j++) dirty_[y+j] = 1;
}
FN void gun_(u8 i) {
  u8 w = pl[i].wpn, y = i ? 8 : 2, m = marks[w], k; small_(w, 7, y, 8, 3, i ? 5 : 3, i ? 0x8CA0 : 0x8B20);
  for (k = 6; k != 20; k++) { put(k, y+3, ' ', TXT); put(k, y+4, ' ', TXT); } bold(7, y+3, arm_n[w], TXT); for (k = 0; k != 3; k++) put(17+k, y+1, k <= m ? '|' : '~', TXT);
  if (m < 2) { print(7, y+4, "A: better  `", TXT); num(18, y+4, mk_cost[m], TXT); } else print(7, y+4, "Best it gets", TXT);
}
FN void hold_(void) { u8 i; for (i = 0; i != 2; i++) { u8 y = i ? 8 : 2, n = len(arm_n[pl[i].wpn]); put(6, y+3, i == sel ? '{' : ' ', TXT); if (7+n < 20) put(7+n, y+3, i == sel ? '}' : ' ', TXT); } clear(14, 3); if (sel < 2) print(0, 14, arm_t[pl[sel].wpn], TXT); else print(3, 15, "Ready to move out", TXT); choice(sel == 2 ? "MOVE OUT" : "MOVE OUT", 17); if (sel != 2) { put(4, 17, ' ', TXT); put(15, 17, ' ', TXT); } }
FN void bank_(void) { print(15, 0, "     ", TXT); put(15, 0, '`', TXT); num(16, 0, cores, TXT); }
void ui_log(u8 n) BANKED { picture(PIC_LOG1-1+n); clear(12, 6); bold(2, 12, "EVIDENCE   OF 9", TXT); tm_[(12 << 5)+11] = 227+n; lit_(); sfx(S_EVID); page(log_t[n-1], 13); dark_(); }
void ui_armoury(u8 log) BANKED {
  u8 i, w; song(M_REST); if (log) ui_log(log); plain();
  bold(0, 0, "ARMOURY", TXT); bank_(); for (i = 0; i != 20; i++) { put(i, 1, '_', TXT); put(i, 13, '_', TXT); }
  small_(12, 0, 2, 5, 5, 0, 0x8800); now_(); small_(13, 0, 8, 5, 5, 1, 0x8990); now_();
  sel = 0; gun_(0); now_(); gun_(1); now_(); hold_(); tick_(); tick_(); lit_();
  if (co) {                                                    /* each player looks after one marine; when both are ready, out they go */
    u8 rd = 0, p; sel = 2; hold_(); for (i = 0; i != 2; i++) { put(6, i ? 11 : 5, '{', TXT); put(7+len(arm_n[pl[i].wpn]), i ? 11 : 5, '}', TXT); } clear(17, 1); bold(3, 17, "START: READY", TXT);
    while (co && rd != 3) {
      tick_();
      for (i = 0; i != 2; i++) {
        p = pl[i].in; w = pl[i].wpn; if (!hit[p]) continue;
        if (hit[p] & (J_START | J_B)) { rd ^= 1 << i; sfx(S_OK); bold(18, i ? 11 : 5, rd & (1 << i) ? "OK" : "  ", TXT); continue; } if (rd & (1 << i)) continue;
        if (hit[p] & (J_LEFT | J_RIGHT)) { do { if (hit[p] & J_RIGHT) w = w == 11 ? 0 : w+1; else w = w ? w-1 : 11; } while (!(owned & (1 << w))); pl[i].wpn = w; sfx(S_MOVE); }
        else if (hit[p] & J_A) { if (marks[w] < 2 && cores >= mk_cost[marks[w]]) { cores -= mk_cost[marks[w]]; marks[w]++; sfx(S_WEAPON); bank_(); } else sfx(S_NO); }
        frame(); gun_(0); now_(); gun_(1); now_(); for (p = 0; p != 2; p++) { put(6, p ? 11 : 5, '{', TXT); put(7+len(arm_n[pl[p].wpn]), p ? 11 : 5, '}', TXT); if (rd & (1 << p)) bold(18, p ? 11 : 5, "OK", TXT); }
        clear(14, 3); print(0, 14, arm_t[w], TXT); light(8);
      }
    }
    if (co) goto out; sel = 0; hold_();
  }
  while (1) {
    tick_(); if (!hit[0]) continue;
    if (hit[0] & J_START) break;
    if (hit[0] & J_UP) { if (sel) sel--; sfx(S_MOVE); hold_(); } if (hit[0] & (J_DOWN | J_B | J_SELECT)) { sel = sel == 2 ? (hit[0] & J_DOWN ? 2 : 0) : sel+1; sfx(S_MOVE); hold_(); }
    if (sel == 2) { if (hit[0] & J_A) break; continue; }
    w = pl[sel].wpn;
    if (hit[0] & (J_LEFT | J_RIGHT)) { do { if (hit[0] & J_RIGHT) w = w == 11 ? 0 : w+1; else w = w ? w-1 : 11; } while (!(owned & (1 << w))); pl[sel].wpn = w; sfx(S_MOVE); show(); now_(); gun_(sel); hold_(); light(8); }
    if (hit[0] & J_A) { if (marks[w] < 2 && cores >= mk_cost[marks[w]]) { cores -= mk_cost[marks[w]]; marks[w]++; sfx(S_WEAPON); bank_(); gun_(0); now_(); gun_(1); hold_(); } else sfx(S_NO); }
  }
out:
  for (i = 0; i != 2; i++) pl[i].mk = marks[pl[i].wpn]; sfx(S_GO); dark_(); song(0);
}

/* ---------------------------------------------------------------- when it is over */
FN const char *again_(void) { return !diff ? "in the same room" : depth > 5 ? "at the giant's door" : "the area from start"; }
u8 ui_over(void) BANKED {                                     /* 1: again */
  u8 i = 0; picture(PIC_OVER); song(M_OVER); clear(12, 6); bold(5, 13, "BOTH DOWN", TXT); choice("TRY AGAIN", 15); under(again_(), 16); lit_();
  while (1) { tick_(); if (KEYS & (J_LEFT | J_RIGHT)) { i ^= 1; sfx(S_MOVE); choice(i ? "GIVE UP" : "TRY AGAIN", 15); under(i ? "the game is saved" : again_(), 16); } if (KEYS & OKAY) break; }
  sfx(S_OK); dark_(); song(0); return !i;
}
/* what it came to: mode 0 campaign, 1 last stand, 2 boss rush */
void ui_result(u8 mode, u16 n) BANKED {
  u8 best = 0; picture(mode == 1 ? PIC_CRASH : mode ? n == 10 ? PIC_CABLE : PIC_OVER : n == 9 ? PIC_DAWN : PIC_FALL); song(mode ? M_CLEAR : M_STORY); clear(12, 6);
  bold(0, 12, mode == 1 ? "LAST STAND" : mode ? "BOSS RUSH" : "PORT MERIDIAN", TXT); bold(16, 12, diff ? "HARD" : "EASY", TXT);
  print(0, 14, "Time", TXT); clock_(5, 14, secs, TXT); print(0, 15, "Kills", TXT); num(6, 15, kills, TXT);
  if (mode == 1) { print(12, 14, "Rooms", TXT); num(18, 14, n, TXT); if (n > rec.stand[diff]) { rec.stand[diff] = n; best = 1; } print(12, 15, "Best", TXT); num(18, 15, rec.stand[diff], TXT); }
  else if (mode == 2) { print(11, 14, "Giants", TXT); num(18, 14, n, TXT); if (n == 10 && (!rec.rush[diff] || secs < rec.rush[diff])) { rec.rush[diff] = secs; best = 1; } if (rec.rush[diff]) { print(10, 15, "Best", TXT); clock_(15, 15, rec.rush[diff], TXT); } }
  else { print(12, 14, "Down", TXT); num(17, 14, deaths, TXT); print(12, 15, "Logs", TXT); put(17, 15, '0'+(u8)n, TXT); print(18, 15, "/9", TXT); rec.ends |= n == 9 ? 2 : 1; print(0, 17, n == 9 ? "The song is over." : "The song goes on.", TXT); }
  if (best) bold(5, 17, "NEW RECORD", TXT); save_rec(); lit_(); if (best) sfx(S_WIN); wait(30); while (!(KEYS & OKAY)) tick_(); sfx(S_OK); dark_(); song(0);
}

/* ---------------------------------------------------------------- the pause: the status bar slides up with a panel under it. 1: back to the title */
FN void wput(u8 x, u8 y, const char *s) { u16 at = 0x9C00+((u16)y << 5)+x; while (*s) { if (mq_n > 14) { on = 40; frame(); } mq(at++, heavy(*s++), 0x8F); } }
FN void wnum(u8 x, u8 y, u16 n) { char b[6]; u8 i = 5; b[5] = 0; do { b[--i] = '0'+n%10; n /= 10; } while (n); wput(x, y, b+i); }
static const char *const place[9] = { "CRASH SITE", "DOCKS", "NIGHT LINE", "QUARANTINE", "GLASSHOUSE", "FOUNDRY", "HALDEN HQ", "THE CABLE", "THE CRADLE" };
u8 ui_pause(void) BANKED {
  u8 i, x, y, sure = 0, w0 = wy; char c[6];
  on = 40; frame();
  for (y = 2; y != 9; y++) wput(0, y, "                    ");
  wput(1, 2, place[area-1]); c[0] = '0'+(u8)(secs/60)/10; c[1] = '0'+(u8)(secs/60)%10; c[2] = ':'; c[3] = '0'+(u8)(secs%60)/10; c[4] = '0'+(u8)(secs%60)%10; c[5] = 0; wput(14, 2, c);
  wput(1, 4, "CORES"); wnum(7, 4, cores); for (i = x = 0; i != 9; i++) if (logs & (1 << i)) x++; wput(11, 4, "LOGS"); wnum(16, 4, x); wput(17, 4, "/9");
  wput(1, 6, "START  GO ON"); wput(1, 7, "SELECT GIVE UP"); on = 40; frame(); sfx(S_OK); for (; wy > 74; wy -= 9) { on = 40; frame(); }
  while (1) { on = 40; frame(); if (KEYS & J_START) { i = 0; break; } if (KEYS & J_SELECT) { if (sure) { i = 1; break; } sure = 1; sfx(S_WARN); wput(1, 7, "SELECT AGAIN: QUIT"); } }
  sfx(S_BACK); for (; wy < w0; wy += 9) { on = 40; frame(); } wy = w0; return i;
}
