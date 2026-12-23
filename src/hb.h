#pragma once
#include <gbdk/platform.h>
#include <gb/cgb.h>
#include <gb/isr.h>
#include <string.h>
typedef uint8_t u8; typedef int8_t i8; typedef uint16_t u16; typedef int16_t i16; typedef uint32_t u32;
typedef struct { u8 bank; const u8 *p; } far_t;
#include "assets.h"
#define ART(n) B_##n, A_##n              /* bank and address of a piece of art, always together */
#ifdef PROF
#define FN                             /* lets the profiler see the small functions */
#else
#define FN static
#endif

/* ---------------------------------------------------------------- fixed pages (the interrupt and the asm loops like them) */
extern u8 __at(0xC000) oam[160];
extern u8 __at(0xC100) vqb[256];      /* picture copies: bank, vram bank, src hi lo, dst hi lo, blocks-1, - */
extern u8 __at(0xC200) bgp[64];
extern u8 __at(0xC240) obp[64];
extern u8 __at(0xC280) hudb[64];      /* two rows of the status bar, 32 apart */
extern u8 __at(0xC2C0) mqb[64];       /* map changes: lo hi tile attr */
extern u8 __at(0xC300) cm[256];       /* what each 16x16 cell of the room is */
extern u8 __at(0xC400) ex[16];        /* aliens as the bullet loop sees them: middle x, middle y, reach */
extern u8 __at(0xC410) ey[16];
extern u8 __at(0xC420) er[16];
#define C_WALK 1                      /* stops legs */
#define C_SHOT 2                      /* stops bullets */
#define C_BAD  4                      /* burns, drowns, shocks */
#define C_PROP 8                      /* breaks when shot */
#define C_TANK 16                     /* ... and explodes */
#define C_DOOR 32
#define C_SLOW 64
#define C_COVER 128                   /* low enough to shoot over, high enough to duck behind */

/* ---------------------------------------------------------------- video */
extern volatile u8 ready, frames; extern u8 tick, vq_t, vq_e, vq_h, vq_left, mq_n, mq_g, pal_new, hud_new, hud_go, scx, scy, wy, lcdc_v, due;
void settle(void); void post(void); u8 lines(void);
#define P_BG 1
#define P_OB 2
void vq(u8 bank, u16 src, u16 dst, u8 n);          /* dst: bit 0 set = vram bank 1 */
void mq(u16 at, u8 t, u8 a);
void frame(void);                                  /* show what was prepared, wait for the next frame */
void wait(u8 n);
void copy_far(u8 bank, const void *src, void *dst, u16 n);
u8 peek_far(u8 bank, u16 src);
extern u8 on;                                      /* sprites used so far */
void spr(u8 y, u8 x, u8 t, u8 a);
void fig_draw(u8 y, u8 x);                         /* figure fd_p at a point, tiles from fd_t, fd_a xored in */
extern u8 *fd_p; extern u8 fd_t, fd_a, fd_bank;

/* ---------------------------------------------------------------- numbers */
extern u16 rs, vrs;
u8 rnd(void); u8 vrnd(void); u8 rndn(u8 n);
u8 ang_to(u8 x0, u8 y0, u8 x1, u8 y1);             /* 0-63, 0 south, clockwise */
extern const i8 sn64[80];                          /* sine, 64 steps, +-64; cosine 16 further on */
#define SX(a) (-sn64[(a) & 63])
#define SY(a) (sn64[((a) & 63)+16])
u8 dist8(u8 x0, u8 y0, u8 x1, u8 y1);
i8 mul6(i8 s, u8 k);                               /* s*k/64 */
#define ABS(a) ((a) < 0 ? -(a) : (a))

/* ---------------------------------------------------------------- pads */
#define J_A_ 16
extern u8 pad[2], pad0[2], hit[2], let[2];         /* held, held before, just pressed, just let go; by player */
extern u8 lead;                                    /* the marine everyone thinks about: the one in play, or player 1 of two */
extern u8 co, me;                                  /* two consoles; which player this one is */
extern u8 got_by, sides;                            /* who picked the prize up; sides: 1 = the first player is Mara */
extern u8 lk_on, lk_clock, lk_why; void pads(void); void link_stop(void); u8 link_try(void);      /* the cable: src/link.c */
u8 cross(u8 i, u8 own, u8 dmg); void cross_age(void); void cross_new(u8 i);

/* ---------------------------------------------------------------- marines */
enum { COLE, MARA };
enum { A_RUN, A_DASH, A_TAG, A_DOWN, A_OUT };
enum { W_RIFLE, W_BREACH, W_DRAGON, W_ARC, W_LONG, W_SAW, W_SWARM, W_FROST, W_SING, W_THRESH, W_STICK, W_EDGE, N_WPN };
#define START_GUNS 0x0081u                                  /* rifle and frost. Not written as shifts: SDCC makes 1 << 7 a negative char and all high bits come on */
typedef struct {
  u16 x, y; i8 px, py;                                       /* feet, 8.8; push still to be worked off */
  u8 in, act, t, hp, hpmax, inv;                             /* pad; what they are doing, for how long; health; blinking */
  u8 run, walk, step, gun, a_t, a_dir, steer, tgt, last, gap; /* legs; gun direction 0-63; the A button; targets */
  u8 wpn, mk, cool, heat, jam, rest, fresh, kick, chg, trig;
  u8 dcd, scd, ddir, streak;
  u8 sv, cov, still;                                         /* the cutter's victim; on which sides there is cover (1 north, 2 east, 4 south, 8 west); steps without a step */
  u8 rl, hot;                                                /* the reload: steps since it began, +128 = fumbled; steps the shots stay strong */
} marine;
#define RL_JAM 90                                            /* steps a jam lasts when nobody does anything */
#define RL_LAG 8                                             /* before the marker starts; it takes two steps for a pixel */
extern const u8 rl_at[];                                     /* where on the bar each weapon has its mark: piece 1 to 3 */
extern u8 combo, combo_t; extern u8 mlist[2][24]; extern u16 mshown[2];  /* pieces of the marines' pictures, and which picture */
extern marine pl[2]; extern u8 cur;                          /* cur: the marine this screen follows */
#define PXH(m) (((u8 *)&(m)->x)[1])
#define PYH(m) (((u8 *)&(m)->y)[1])

/* ---------------------------------------------------------------- aliens */
#define NE 16
typedef struct {                                             /* 32 bytes; src/fast.c knows these places */
  u8 kind, st, t, dir; u16 x, y; i8 vx, vy; i16 hp;          /* speed in sixteenths of a pixel */
  u8 an, shown, r, flags, at, tile, sz, pal;                 /* at: colours, 0 = not drawn */
  u8 flash, stun, burn, cold, shock, a, b, c, tag, cell, want, d;
} alien;
extern alien __at(0xC700) en[NE]; extern u8 en_n, apal[3], nest_k[3], dark, weather; void aliens_clear(void) BANKED;
#define F_PLATE 1                                            /* nothing gets through the front */
#define F_FLY   2
#define F_HEAVY 4
#define F_GHOST 8                                            /* can't be hit now */
#define F_BOSS  16
#define F_MACH  32
#define F_HID   64                                         /* only a shimmer, or under the ground */
#define K_GIANT 200                                         /* a part of a giant: only a place to hit */

/* ---------------------------------------------------------------- shots */
#define NB 16
enum { B_NONE, B_TRACE, B_PELLET, B_SHARD, B_FLAME, B_FROST, B_ROCKET, B_SAW, B_BALL, B_STICK, B_PATCH, B_ROD };      /* the first eight fly */
typedef struct { u8 k; u16 x, y; i8 vx, vy; u8 t, dmg, own, hits, a, last, tile, at, ev; } bullet;      /* 16 bytes */
extern bullet __at(0xC600) bu[NB];
#define NS 40
enum { SH_NONE, SH_DROP, SH_FIRE, SH_BLUE, SH_GOLD };         /* gold: a shot that was called off; it flies to the marines and charges the skyfire. +8: it has been near a marine */
typedef struct { u8 k, t; i8 vx; u16 x; i8 vy; u16 y; } shot;          /* in the order in which shots_fly() reads them */
extern shot __at(0xC480) sh[NS]; extern u8 __at(0xC5C0) box[8]; extern u8 __at(0xC5C8) shl[NS];
#define NF 14
enum { X_NONE, X_MUZ, X_SPARK, X_GORE, X_BIT, X_SMOKE, X_RING, X_ZAP, X_BOOM, X_TEXT, X_STEAM };
typedef struct { u8 k, x, y, t, a, p, q, m; } effect;               /* p: tile, q: attributes, m: how it is drawn (src/fast.c) */
extern effect fx[NF];
#define NP 6
enum { I_NONE, I_MED, I_CORE, I_CRATE, I_LOG, I_HEART, I_BIGMED, I_CORES, I_BOSS };      /* the last four, and crates and logs, are prizes */
typedef struct { u8 k, x, y, t, a; } item;
extern item it[NP];
typedef struct { u8 on, x, y, t, a, own; } helper;           /* shield or sentry */
extern helper hp_[2];
#define NG 4
extern u8 sign[NG];                                          /* what waits behind each gate (I_ names), 0 = nothing */
extern u8 sp_x, sp_y, sp_r;                                  /* the ring to stand in, 0 = none */
extern u8 prog;                                              /* how far the task is, 0-44; 255 = no bar */
extern u16 cores, owned, logs, kills; extern u8 marks[12], diff, depth, got;      /* what the marines have gathered; got: a prize was just picked up */

extern u8 wx_dx, wx_dy, wx_t, wx_a, wx_n; void weather_draw(void);
extern u8 it_n, gate_open;                                    /* things lying about; signs are up */
extern u8 big_n, bu_sp; void fx_draw(void); void fx_clear(void);
void marines_init(void) BANKED; void marines_step(void) BANKED; void bullets_step(void) BANKED;
void marine_hurt(u8 i, u8 dmg, u8 from) BANKED;
void blast(u8 x, u8 y, u8 r, u8 dmg, u8 own) BANKED;         /* an explosion: hurts aliens, breaks things */
void aliens_step(void) BANKED; void shots_step(void) BANKED;
u8 alien_new(u8 kind, u8 x, u8 y) BANKED;
void alien_hit(u8 i, u8 dmg, u8 ang, u8 how) BANKED;         /* how: H_ flags */
#define H_FIRE 1
#define H_COLD 2
#define H_ZAP  4
#define H_PUSH 8
#define H_HAND 16
#define H_BLAST 32
#define H_SHATTER 64
#define H_ALL  128                                           /* plates don't help */
void shoot(u8 k, u8 x, u8 y, u8 ang, u8 v) BANKED;           /* an alien shot */
/* the skyfire and what charges it; storms; captains: src/storm.c */
#define CH_FULL 240
#define NSTORM 29
typedef struct { u8 on; u16 left; struct { u8 a, s, c, n; } l[2]; } storm_t;
extern storm_t __at(0xC460) sto; extern u8 charge, gold_n, sky_t, sky_x, sky_y, sh_i, near_t, capt, capt_w, cutting; extern u8 spawn_n;
void mcopy(void *to, const void *from); void gain(u8 n); void gold(u8 x, u8 y, u8 r) BANKED; void strike(u8 x, u8 y) BANKED; void storm_begin(u8 n, u16 t) BANKED; void storm_run(u8 x, u8 y) BANKED; void storm_step(void) BANKED; void storm_clear(void) BANKED;
u8 captain_kind(void) BANKED; void captain_new(u8 i) BANKED; void captain_dead(u8 x, u8 y) BANKED;
u8 fx_new(u8 k, u8 x, u8 y, u8 t, u8 a);
u8 scan(u8 x, u8 y);                                         /* which alien is at this point, or 255 */
u8 wall(u8 x, u8 y);                                         /* cell flags */
u8 spent(void); u8 see(u8 x0, u8 y0, u8 x1, u8 y1);                          /* nothing solid in between */
u8 cell_get(u8 n); void cell_free(u8 c, u8 n);

/* ---------------------------------------------------------------- the room */
extern u8 camx, camy, room_bank, light_now, light_want, bo_col, light_st, light_t, shake, gate, area, hard, slow_t, stop_t, wreck;      /* wreck: the giant is dead and burnt out */
#define MT 0xD000                                          /* the room's map and its colours live in work RAM bank 2, */
#define MA 0xD380                                          /* where C variables must not be used */
#define BMT 0xD700                                         /* ... and 17 rows of map with the giant in them */
#define BMA 0xDA00
u8 mt_get(u16 at); void mt_set(u16 o, u8 t, u8 a); void wcopy(u16 from, u16 to, u8 n16); void film_lay(void); void film_layr(void); extern u8 arena;
void room_load(u8 n) BANKED; void room_step(void) BANKED; void gates_set(u8 shut) BANKED; void room_light(u8 st) BANKED; void flash(u8 st, u8 t);
void prop_hit(u8 c, u8 dmg) BANKED; void splat(u8 x, u8 y) BANKED; void flow_step(void) BANKED;
extern u8 hitwall, sh_ev, bu_ev, fl_page, fl_go, fl_h, fl_t, rot, shx, shy; extern u8 __at(0xFFD0) shot_look[10]; /* FFC0-FFCF: scratch */ extern u8 __at(0xDC00) fq[256];
#define flow ((u8 *)((u16)(fl_page ^ 1) << 8))             /* the finished map: which way to go from each cell */
void bullets_fly(void); void shots_fly(void); void alien_go(void *e); void aliens_move(void); void aliens_touch(void); void copy32(const void *from, void *to);
extern u8 __at(0xC430) et[16];        /* reach of the aliens that bite now */ void flow_run(void); void aliens_draw(void); void bullets_draw(void); void shots_draw(void);
/* ---------------------------------------------------------------- giants: each picture is laid into the room's map */
extern u8 bo_on, bo_f, bo_x, bo_y, bo_sf, bo_sx, bo_sy; extern i16 bo_hp, bo_max; extern u8 boss_bar;
void boss_start(u8 n) BANKED; void boss_step(void) BANKED; void film_step(void) BANKED; u8 film_busy(void) BANKED; void boss_hit(u8 part, u8 dmg, u8 ang, u8 how) BANKED;
extern u8 mk_n, mk_x[6], mk_y[6], mk_t[6], bx; void mark(u8 x, u8 y, u8 tm, u8 kd) BANKED; void room_alt(void) BANKED;      /* places where something is about to land */
extern u8 fi_x, fi_r, fi_h, fi_or, fi_b; extern u16 fi_p;
void fade_out(void) BANKED; void fade_in(void) BANKED;
void draw(void) BANKED; void boom_reset(void) BANKED; void hud_init(void) BANKED; void hud_step(void) BANKED; void say(u8 n, u8 t) BANKED;            /* a line in the status bar for t frames: the words live in draw.c, in the bank that prints them */
enum { Y_NONE, Y_AREA1, Y_AREA2, Y_AREA3, Y_AREA4, Y_AREA5, Y_AREA6, Y_AREA7, Y_AREA8, Y_AREA9, Y_BOSS1, Y_BOSS2, Y_BOSS3, Y_BOSS4, Y_BOSS5, Y_BOSS6, Y_BOSS7, Y_BOSS8, Y_BOSS9, Y_NESTS, Y_HOLD, Y_INSIDE, Y_ELITE, Y_CONTACT, Y_CLEAR, Y_PATCHED, Y_CORES, Y_STRONGER, Y_LOG, Y_PAUSED, Y_NEWGUN, Y_H1, Y_H2, Y_H3, Y_H4, Y_BLACKOUT, Y_WAITING, Y_HELP0, Y_HELP1, Y_CLOSE, Y_RELOAD, Y_PERFECT, Y_SKYFIRE, Y_FULL, Y_CAPTAIN, Y_COVER, Y_H5, Y_H6, Y_H7, Y_H8, Y_H9, Y_H10, Y_STORM };      /* from Y_STORM on: the names of the twenty storms */

void quake(u8 n);
void cam_snap(void) BANKED;

/* ---------------------------------------------------------------- sound */
void snd_tick(void);
