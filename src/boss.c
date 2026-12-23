#pragma bank 8
#include "hb.h"
#include "snd.h"
#include "ui.h"
#include "boss.h"
/* The giants. Their pictures are laid into the room's map, first out of sight and then in one go. This file has what they
   share, and the first of them; the others are in boss2.c and boss3.c. */
u8 bo_on, bo_f, bo_x, bo_y, bo_m, bo_sf, bo_sx, bo_sy, bo_sm; i16 bo_hp, bo_max;      /* wanted picture, place (in tiles) and side; the ones on the screen */
u8 who, b_st, b_i, b_hold, b_t, b_side, b_air, rage, mood, bx, by, px, py, fs, pm[6], bev; marine *prey; u8 __at(0xD000) seqr[64];
static u8 ph, k, n, nf, nx, ny, nm, sn, buf, head[19], flashing; static u16 fa, pain; u8 storms, film_r; static u8 ow, oh;
u8 boss_bar, mk_n, mk_x[6], mk_y[6], mk_t[6]; static u8 mk_k[6];
typedef struct { u8 b; u16 p; u8 w, h, cx, cy, x0, y0, x1, y1, hp, pain, bite; } giant;      /* bite: parts that don't hurt to touch */
#define GI(a) ART(FILM_##a), a##_W, a##_H, a##_CX, a##_CY, a##_X0, a##_Y0, a##_X1, a##_Y1
static const giant gi[10] = { { GI(HARROWER), 106, 130, 1 }, { GI(UNDERTOW), 70, 120, 0 }, { GI(CHASER), 150, 120, 0 }, { GI(MATRON), 125, 130, 0 }, { GI(BLOOM), 130, 140, 1 },
  { GI(SMELTER), 105, 140, 0 }, { GI(WALKER), 150, 140, 0 }, { GI(CLIMBER), 94, 130, 0 }, { GI(CALLER), 130, 140, 0 }, { GI(VOICE), 130, 130, 0 } };
static const giant *G;

/* where the giant can be hit follows the picture that can be seen. While it is stunned it is safe to touch */
FN void parts(void) {
  u8 i, w; u8 *p = head+1; alien *e = en;
  for (i = 0; i != 6; i++, p += 3, e++) if (e->kind == K_GIANT) { w = bo_sm ? (G->w << 3)-p[0] : p[0]; ex[i] = (bo_sx << 3)+w; ey[i] = (bo_sy << 3)+p[1]; w = b_air ? 0 : p[2]; er[i] = w; e->x = (u16)ex[i] << 8; e->y = (u16)ey[i] << 8; et[i] = i == G->bite || st == B_STUN ? 0 : w > 4 ? w-2 : 0; }
}
u8 film_busy(void) BANKED { return MOVING ? 1 : 0; }
u8 bo_col; static u8 sent;                                   /* 1: white, 2: its own colours again (draw() puts them in) */
void film_step(void) BANKED {
  u8 c;
  if (!fs) {
    if (bo_f == bo_sf && bo_x == bo_sx && bo_y == bo_sy && bo_m == bo_sm) return;
    nf = bo_f; nx = bo_x; ny = bo_y; nm = bo_m; copy_far(G->b, (u8 *)(G->p+((u16)nf << 2)), head, 4); fi_b = head[0]; fa = head[1] | (u16)head[2] << 8; n = head[3]; copy_far(fi_b, (u8 *)(fa+((u16)n << 4)), head, 19);
    fi_p = fa+((u16)n << 4)+19; k = 0; ph = 0; buf ^= 8; fs = 1; oh = 0;
    film_r = sn && bo_sy < ny ? bo_sy : ny; if (film_r > 11) film_r = 11;
    if (sn) {                                                 /* a far jump: 17 rows can't hold the old place and the new one. They go to the new one, and what is left of the old is cleaned by itself */
      c = (bo_sy > ny ? bo_sy : ny)+G->h;
      if (c > film_r+17) { if (bo_sy < ny) { film_r = ny > 11 ? 11 : ny; ow = bo_sy; oh = film_r-ow; } else { ow = film_r+17; oh = c-ow; } }
    }
  }
  if (fs == 1) {
    c = vq_left > 34 ? vq_left-28 : 0; if (c > 46) c = 46; if (c > n-k) c = n-k;
    if (c) { vq(fi_b, fa+((u16)k << 4), (0x9000+((u16)k << 4)) | (buf ? 1 : 0), c); k += c; }
    if (ph < 3 && sent) { settle(); sent = 0; }               /* the map of the last pose may still be waiting for its copy */
    if (ph == 0) wcopy(MT+((u16)film_r << 5), BMT, 34); else if (ph == 1) wcopy(MA+((u16)film_r << 5), BMA, 34); else if (ph == 2) { fi_x = nm ? nx+G->w-1 : nx; fi_r = ny-film_r; fi_h = G->h; fi_or = buf; if (nm) film_layr(); else film_lay(); }
    if (ph < 3) ph++; if (k == n && ph == 3) fs = 2; return;
  }
  if (oh) { c = oh << 1; if (vq_left < (u8)(c << 1)+6) return; vq(1, MT+((u16)ow << 5), (0x9800+((u16)ow << 5)) | 2, c); vq(1, MA+((u16)ow << 5), (0x9800+((u16)ow << 5)) | 3, c); oh = 0; return; }
  if (vq_left < 74) return;
  vq(1, BMT, (0x9800+((u16)film_r << 5)) | 2, 34); vq(1, BMA, (0x9800+((u16)film_r << 5)) | 3, 34); bo_sf = nf; bo_sx = nx; bo_sy = ny; bo_sm = nm; sn = n; fs = 0; sent = 1; parts();
}

/* ---------------------------------------------------------------- tools for all of them */
u8 roll(void) BANKED { u8 *q; if (hold) { hold--; return 0; } if (MOVING) return 0; q = seqr+((u8)(++i_) << 1); if (*q == 255) return 2; bo_f = *q++; hold = *q; return 1; }
void burst(u8 x, u8 y, u8 num, u8 v, u8 a) BANKED { u8 s = 64/num; while (num) { shoot(1, x, y, a, v); a += s; num--; } }
void gap(u8 x, u8 y, u8 v, u8 a) BANKED { u8 i; a += 8; for (i = 0; i != 13; i++) { shoot(1, x, y, a, v); a += 4; } }
void spray(u8 x, u8 y, u8 num, u8 step, u8 v) BANKED { u8 a = ang_to(x, y, px, py-8)-((num-1)*step >> 1); while (num) { shoot(1, x, y, a, v); a += step; num--; } }
void near_hit(u8 x, u8 y, u8 r, u8 dmg) BANKED { u8 i; marine *q = pl; for (i = 0; i != 2; i++, q++) if (q->act < A_DOWN && dist8(x, y, PXH(q), PYH(q)) < r) marine_hurt(i, dmg, ang_to(x, y, PXH(q), PYH(q))); }
void ghost(u8 on) BANKED { u8 i; for (i = 0; i != 6; i++) en[i].flags = on ? F_BOSS | F_HEAVY | F_GHOST : F_BOSS | F_HEAVY; }
void put_at(u8 x, u8 y) BANKED {
  u8 a; a = x > G->cx ? (u8)(x-G->cx+4) >> 3 : 0; bo_x = a < G->x0 ? G->x0 : a > G->x1 ? G->x1 : a; a = y > G->cy ? (u8)(y-G->cy+4) >> 3 : 0; bo_y = a < G->y0 ? G->y0 : a > G->y1 ? G->y1 : a;
}
/* places on the ground where something is about to come down (or up): 0 a blast, 1 a root, 2 slag that burns on, 3 an egg */
void mark(u8 x, u8 y, u8 tm, u8 kd) BANKED { u8 i; if (x < 20) x = 20; if (x > 236) x = 236; if (y < 24) y = 24; if (y > 204) y = 204; for (i = 0; i != 6; i++) if (!mk_t[i]) { mk_x[i] = x; mk_y[i] = y; mk_t[i] = tm; mk_k[i] = kd; mk_n++; return; } }
FN void marks_step(void) {
  u8 i, x, y;
  for (i = 0; i != 6; i++) if (mk_t[i] && !--mk_t[i]) {
    x = mk_x[i]; y = mk_y[i]; mk_n--;
    switch (mk_k[i]) {
      case 1: fx_new(X_BIT, x, y-4, 14, 0); fx_new(X_SMOKE, x, y-10, 12, 0); sfx(S_SLAM); quake(3); near_hit(x, y, 16, 1); break;
      case 3: fx_new(X_SMOKE, x, y-4, 12, 0); if (en_n < 6) alien_new(rnd() & 1 ? K_MITE : K_HUSK, x, y); break;
      case 4: break;
      default: fx_new(X_BOOM, x, y-4, 0, 0); sfx(S_BOOM); quake(4); near_hit(x, y, 20, 1); if (mk_k[i] == 2) shoot(2, x, y, 0, 0); splat(x, y);
    }
  }
}

void boss_start(u8 w) BANKED {
  u8 i; alien *e = en; who = w; G = gi+w; bo_on = 1; bo_sf = 255; sn = 0; bo_x = bo_sx = (G->x0+G->x1) >> 1; bo_y = bo_sy = w == 4 ? (G->y0+G->y1) >> 1 : G->y0; bo_m = bo_sm = 0; fs = 0; buf = 8; b_air = 0; bev = 0; mk_n = 0; memset(mk_t, 0, 6);
  bo_max = (i16)G->hp << 4; bo_max += bo_max >> 1; if (hard) bo_max += bo_max >> 2; if (co) bo_max += bo_max >> 1; bo_hp = bo_max; pain = 0; rage = 0; mood = 0; flashing = 0; storms = 0; sto.on = 0; memset(pm, 1, 6);
  for (i = 0; i != 6; i++, e++) { memset(e, 0, sizeof(alien)); e->kind = K_GIANT; e->flags = F_BOSS | F_HEAVY | F_GHOST; er[i] = et[i] = 0; }
  st = B_RISE; i_ = 254; hold = 0; bo_f = 0; boss_bar = 44; hud_new = 1;
}
void boss_hit(u8 p, u8 dmg, u8 ang, u8 how) BANKED {
  u8 b, m = pm[p];
  if (st >= B_DIE || st == B_RISE) return;
  if (how & H_BLAST) dmg >>= 1;                                /* a blast reaches several parts at once */
  if (how & H_COLD) dmg += 3; else if (how & H_FIRE) dmg += 2; else if (how & H_ZAP) dmg += dmg << 1; else if (!(how & (H_BLAST | H_ALL))) dmg += 2;      /* small shots and short arms: plates halve every hit, and whoever goes that near a giant is paid for it (test/ttk.py) */
  if (!m) { if (!(how & H_ALL)) { if (!(tick & 3)) fx_new(X_SPARK, ex[p]-(SX(ang) >> 2), ey[p]-(SY(ang) >> 2), 5, 0); sfx(S_CLINK); return; } dmg >>= 1; }
  else if (m == 1) dmg = (dmg+1) >> 1; else if (m == 3) dmg += dmg >> 1; else if (m == 4) dmg += dmg;
  if (!dmg) dmg = 1; if (m > 1) pain += dmg; if (m == 3) pain += dmg;
  if (!(how & H_FIRE) || !(tick & 7)) { sfx(S_HIT); if (!flashing && !light_now && (opt & O_FLASH)) flashing = 9; }      /* not more often than that: nobody wants a strobe */
  bo_hp -= dmg; if (bo_hp < 0) bo_hp = 0;
  b = (u16)(((u16)bo_hp >> 3)*11)/(u8)((u16)bo_max >> 5); if (b > 44) b = 44; if (!b && bo_hp) b = 1; if (b != boss_bar) { boss_bar = b; hud_new = 1; }
  if (!bo_hp) { ghost(1); bev = 2; st = B_DIE; if (who != 8) song(0); sfx(S_SHRIEK); quake(20); flash(3, 6); slow_t = 60; }
  else if (pain > (u16)G->pain << 1 && st != B_STUN) { pain = 0; bev = 1; sfx(S_SHRIEK); quake(10); flash(3, 4); }
}
#undef t                                                     /* items have a t of their own */
void finish(void) BANKED {
  u8 i;
  if (!(tick & 7)) { fx_new(X_BOOM, bx+(vrnd() & 63)-32, by-40+(vrnd() & 63), 0, 0); sfx(S_BOOM); quake(6); }
  if (roll() != 2) return;
  sfx(S_BIGBOOM); quake(30); flash(3, 10); for (i = 0; i != 6; i++) { en[i].kind = 0; er[i] = et[i] = 0; }
  if (who == 8) { room_alt(); boss_start(9); for (i = 0; i != 2; i++) { it[i].k = I_MED; it[i].x = 100+(i << 6); it[i].y = 180; it[i].t = 255; it[i].a = 0; } return; }      /* something steps out of the wreck */
  wreck = 1; light_now = 255; st = B_GONE; boss_bar = 0; hud_new = 1; bo_on = 0; say(Y_BOSS1+(who == 9 ? 8 : who), 200);
}
#define t b_t

/* ---------------------------------------------------------------- 1: the Harrower */
#define H(a) HARROWER_##a
static const u8 q_rise[] = { H(DIE)+4,30, H(DIE)+3,12, H(DIE)+2,10, H(DIE)+1,8, H(DIE),8, H(SPIT),6, H(SPIT)+2,50, H(IDLE),6, 255 };
static const u8 q_idle[] = { H(IDLE),6, H(IDLE)+1,6, H(IDLE)+2,6, H(IDLE)+3,6, 255 };
static const u8 q_slamL[] = { H(SLAML),8, H(SLAML)+1,26, H(SLAML)+2,4, H(SLAML)+3,5, H(SLAML)+4,44, H(SLAML)+5,8, 255 };
static const u8 q_slamR[] = { H(SLAMR),8, H(SLAMR)+1,26, H(SLAMR)+2,4, H(SLAMR)+3,5, H(SLAMR)+4,44, H(SLAMR)+5,8, 255 };
static const u8 q_spit[] = { H(SPIT),8, H(SPIT)+1,8, H(SPIT)+2,20, H(SPIT)+3,14, H(SPIT)+2,14, H(SPIT)+3,14, H(SPIT)+2,14, H(SPIT),8, 255 };
static const u8 q_stun[] = { H(DIE),6, H(STUN),10, H(STUN)+1,10, H(STUN)+2,10, H(STUN),10, H(STUN)+1,10, H(STUN)+2,10, H(STUN),10, H(STUN)+1,10, H(STUN)+2,10, H(STUN),10, H(STUN)+1,10, H(STUN)+2,10, H(DIE),8, H(SPIT),8, 255 };
static const u8 q_die[] = { H(STUN),20, H(DIE),20, H(DIE)+1,24, H(DIE)+2,24, H(DIE)+3,24, H(DIE)+4,60, 255 };
static const u8 p_shut[6] = { 1,1,1,1,2,2 }, p_slam[6] = { 1,1,1,1,3,3 }, p_open[6] = { 4,4,1,1,2,2 };
enum { S_FWD = 1, S_BACKW = 2 };
FN void walk(u8 s, u8 d, u8 steps) { st = B_MOVE; mood = (mood & 15) | s << 4; side = d; t = steps; hold = 0; }
FN void slam(void) { soft(p_slam); begin(B_A, px < bx ? q_slamL : q_slamR); side = px >= bx; }
FN void idle(void) { soft(p_shut); begin(B_IDLE, q_idle); }
FN void choose(void) {
  u8 dx = px > bx ? px-bx : bx-px, r = rnd(); mood &= 15;
  if (!rage && bo_hp < bo_max >> 1) { rage = 1; sfx(S_HUGE); quake(12); flash(6, 20); soft(p_open); begin(B_B, q_spit); return; }
  if (mood && dx < 56) { mood--; if (r < 100 && py > by+70 && bo_y < 8) { walk(S_FWD, 0, 8); return; } slam(); return; }
  if (dx > 24) { side = px > bx; if ((side && bo_x < G->x1) || (!side && bo_x > G->x0)) { mood = 2; walk(0, side, 8); return; } }
  if (r < 90 || !mood) { mood = 2; soft(p_open); begin(B_B, q_spit); sfx(S_ROAR); } else slam();
}
FN void harrower(void) {
  u8 r, x, y, w;
  HURT(q_stun, q_die) if (st == B_STUN) soft(p_open);
  if (st > B_RISE && st < B_STUN && !(tick & (rage ? 31 : 63))) { x = ex[1]; y = ey[1]; shoot(1, x, y, ang_to(x, y, px, py-8), 34); fx_new(X_MUZ, x, y, 3, 0); sfx(S_RIFLE); }      /* the wreck's gun still works */
  if (rage && en_n < 3 && !(tick & 255)) alien_new(K_MITE, bx, by+36);
  if (st == B_MOVE) {                                          /* eight pictures of four pixels; every fourth one the canvas moves two tiles */
    w = mood >> 4; if (hold) { hold--; return; } if (MOVING) return;
    if (!t) { if (w == S_FWD) { mood &= 15; slam(); return; } if (bo_y > 5) { walk(S_BACKW, 0, 8); return; } idle(); return; }
    r = 8-t; t--; if (!(t & 3)) { quake(2); sfx(S_STOMP); }
    if (!w) { if (side) { if (r == 4) bo_x += 2; bo_f = H(SIDE)+r; } else { if (r == 0 || r == 4) bo_x -= 2; bo_f = H(SIDE)+7-r; } }
    else if (w == S_FWD) { if (r == 4) bo_y += 2; bo_f = H(FWD)+r; } else { if (r == 0 || r == 4) bo_y -= 2; bo_f = H(FWD)+7-r; }
    if (!t) { if (!w && side) { bo_x += 2; bo_f = H(IDLE); } else if (w == S_FWD) { bo_y += 2; bo_f = H(IDLE); } }
    hold = rage ? 0 : 1; return;
  }
  if (st == B_DIE) { finish(); return; }
  if (i_ == 254) begin(B_RISE, q_rise);
  r = roll();
  switch (st) {
    case B_RISE: if (r == 1) { quake(6); fx_new(X_SMOKE, bx+(vrnd() & 63)-32, by+(vrnd() & 15), 16, 0); if (i_ == 1) sfx(S_BIGBOOM); if (i_ == 6) { sfx(S_HUGE); quake(16); flash(3, 4); } } if (r == 2) { ghost(0); idle(); } break;
    case B_IDLE: if (r == 2) choose(); break;
    case B_A:
      if (r == 1 && i_ == 1) sfx(S_WARN);
      if (r == 1 && i_ == 3) { x = ex[4+side]; y = ey[4+side]+(side ? 18 : 12); burst(x, y, rage ? 16 : 10, 22, rnd() & 7); quake(12); sfx(S_SLAM); fx_new(X_BOOM, x, y, 0, 0); near_hit(x, y, 26, 2); }
      if (r == 2) idle(); break;
    case B_B:
      if (i_ > 1 && i_ < 7 && !(tick & (rage ? 7 : 11))) { x = ex[0]; y = ey[0]+8; r = ang_to(x, y, px, py)+(SX(t << 2) >> 2); shoot(1, x, y, r, 26); if (rage) shoot(1, x, y, r+12, 22), shoot(1, x, y, r-12, 22); t += 3; if (!(t & 7)) sfx(S_SPIT); }
      if (r == 2) idle(); break;
    case B_STUN: if (r == 2) { mood = 0; idle(); } if (!(tick & 15)) fx_new(X_STEAM, ex[1]+(vrnd() & 15)-8, ey[1], 20, 1); break;
  }
}
/* twice in a fight, when a third of its health is gone and again when two are, a giant raises a storm: it stands where it is, can be
   hurt everywhere, and shots come out of it in a pattern of its own. Whoever lasts, or hurts it enough, sees it fall over. 1: that is all it does now */
static const u8 p_all[6] = { 2,2,2,2,2,2 };
FN u8 storming(void) {
  if (sto.on) {
    if (!bev && sto.left) { if (roll() == 2) { i_ = 255; hold = 0; } if (!(tick & 15)) fx_new(X_STEAM, ex[0]+(vrnd() & 31)-16, ey[0]-(vrnd() & 15), 16, 1); storm_run(ex[0], ey[0]); return 1; }
    if (!bev) { bev = 1; pain = 0; quake(8); } sto.on = 0; gold(0, 0, 255); gain(20); sfx(S_SHRIEK); return 0;
  }
  if (st != B_IDLE || bev || storms > 1 || bo_hp > (storms ? (bo_max >> 2)+(bo_max >> 3) : (bo_max >> 1)+(bo_max >> 3)+(bo_max >> 4))) return 0;
  storm_begin((who << 1)+storms, hard ? 460 : 380); say(Y_STORM+(who << 1)+storms, 60); storms++; pain = 0; memcpy(pm, p_all, 6); sfx(S_ALARM); flash(6, 24); quake(10); return 1;
}
void boss_step(void) BANKED {
  if (mk_n) marks_step();
  if (!bo_on) return;
  prey = pl+lead; if (co && (pl[0].act >= A_DOWN || (pl[1].act < A_DOWN && dist8(bx, by, PXH(pl+1), PYH(pl+1)) < dist8(bx, by, PXH(pl), PYH(pl))))) prey = pl+1;
  px = PXH(prey); py = PYH(prey); bx = (bo_sx << 3)+(bo_sm ? (G->w << 3)-G->cx : G->cx); by = (bo_sy << 3)+G->cy;
  if (flashing) {
    flashing--;
    if (light_now) flashing = 0;                                /* the light has changed and with it every colour */
    else if (flashing == 8) bo_col = 1;
    else if (flashing == 6) bo_col = 2;
  }
  if (storming()) return;
  if (!who) harrower(); else if (who < 5) giants_a(); else giants_b();
}
