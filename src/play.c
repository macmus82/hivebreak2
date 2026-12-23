#pragma bank 1
#include "hb.h"
#include "snd.h"
#include "ui.h"
/* One room after another: what comes in, what has to be done, where the ways out lead and what they pay. */
extern u8 spawn_q[16], spawn_n;
u16 cores, owned, logs; u8 marks[12], diff, depth, prog; u16 secs, skipped, kills; u8 deaths, frac_, gmode; static u8 stage, hint, hint_i;
u8 task, gst;
static u8 order[6], entry, waves, budget, gt, mid_x, mid_y, prize, nk, tl, best;
#define ROOMS_N 6
typedef struct { u8 k[6], cost[1], col[3], song, wea; } area_t;
static const area_t ar[9] = {
  { { K_MITE, K_HOUND, K_SPITTER, K_RAM, K_HOUND, K_MITE }, { 0 }, { AP_RUST, AP_VIOLET, AP_MOSS }, M_ASH, 1 },
  { { K_SNAPPER, K_MITE, K_EEL, K_SPITTER, K_SNAPPER, K_EEL }, { 0 }, { AP_RUST, AP_PINK, AP_MOSS }, M_DOCKS, 2 },
  { { K_WASP, K_HOUND, K_LEAPER, K_WASP, K_DRONE, K_RAM }, { 0 }, { AP_EMBER, AP_VIOLET, AP_PINK }, M_TRAIN, 3 },
  { { K_HUSK, K_MITE, K_STALKER, K_SPITTER, K_HUSK, K_STALKER }, { 0 }, { AP_BONE, AP_ICE, AP_MOSS }, M_WARD, 0 },
  { { K_PUFFER, K_LEAPER, K_BLOOMER, K_MITE, K_WASP, K_BLOOMER }, { 0 }, { AP_PINK, AP_EMBER, AP_MOSS }, M_GLASS, 4 },
  { { K_SLAG, K_SAPPER, K_BORER, K_RAM, K_SLAG, K_BORER }, { 0 }, { AP_RUST, AP_BONE, AP_EMBER }, M_FOUNDRY, 5 },
  { { K_GUARD, K_DRONE, K_SHIELDER, K_SAPPER, K_STALKER, K_SHIELDER }, { 0 }, { AP_STEEL, AP_ICE, AP_EMBER }, M_TOWER, 0 },
  { { K_WASP, K_GUARD, K_LEAPER, K_DRONE, K_BRUTE, K_BORER }, { 0 }, { AP_STEEL, AP_RUST, AP_PINK }, M_CABLE, 6 },
  { { K_HOUND, K_STALKER, K_PRIEST, K_BRUTE, K_BLOOMER, K_LEAPER }, { 0 }, { AP_RUST, AP_ICE, AP_VIOLET }, M_CRADLE, 7 } };
static const u8 area_rooms[9][6] = { ROOMS_1, ROOMS_2, ROOMS_3, ROOMS_4, ROOMS_5, ROOMS_6, ROOMS_7, ROOMS_8, ROOMS_9 };
static const u8 cost[N_KINDS] = { 1,2,3,6,4,3,1,3,2,3,5,2,3,4,3,4,3,5,8,2,0 };
static const u8 arenas[9] = { ROOM_BOSS1, ROOM_BOSS2, ROOM_BOSS3, ROOM_BOSS4, ROOM_BOSS5, ROOM_BOSS6, ROOM_BOSS7, ROOM_BOSS8, ROOM_BOSS9 };
static const u8 boss_song[9] = { M_BOSS1, M_BOSS2, M_BOSS1, M_BOSS2, M_BOSS1, M_BOSS2, M_BOSS1, M_BOSS2, M_FINAL };
enum { O_CLEAR, O_HOLD, O_NEST, O_LINK, O_ELITE, O_BOSS };
static const u8 plan_[9][ROOMS_N] = {
  { O_CLEAR, O_CLEAR, O_NEST, O_CLEAR, O_HOLD, O_ELITE }, { O_CLEAR, O_HOLD, O_CLEAR, O_NEST, O_LINK, O_ELITE }, { O_HOLD, O_CLEAR, O_LINK, O_CLEAR, O_NEST, O_ELITE },
  { O_CLEAR, O_NEST, O_HOLD, O_CLEAR, O_LINK, O_ELITE }, { O_NEST, O_CLEAR, O_LINK, O_NEST, O_CLEAR, O_ELITE }, { O_CLEAR, O_HOLD, O_CLEAR, O_LINK, O_NEST, O_ELITE },
  { O_LINK, O_CLEAR, O_HOLD, O_CLEAR, O_NEST, O_ELITE }, { O_HOLD, O_CLEAR, O_LINK, O_HOLD, O_CLEAR, O_ELITE }, { O_CLEAR, O_NEST, O_LINK, O_CLEAR, O_HOLD, O_ELITE } };
enum { G_IN, G_FIGHT, G_PRIZE, G_OPEN };

u8 dbg_kind, dbg_pal, dbg_n, dbg_room, dbg_area;            /* tests write here */
FN void colours(const u8 *c) { u8 i; for (i = 0; i != 3; i++) { apal[i] = c[i]; memcpy(obp+40+(i << 3), alien_pal[c[i]], 8); } pal_new |= P_OB; }

/* ---------------------------------------------------------------- who comes in */
FN void wave_in(void) {
  const area_t *a = ar+area-1; u8 b = budget, k, c, heavy = 0, try = 0;
  while (b && spawn_n < 14 && try < 30) {
    k = a->k[rndn(nk)]; c = cost[k-1]; if (c > b || (c > 4 && heavy > 1)) { try++; continue; }
    spawn_q[spawn_n++] = k; b -= c; if (c > 4) heavy++;
    if (k == K_MITE || k == K_WASP) { c = 2; while (c && b && spawn_n < 14) { spawn_q[spawn_n++] = k; b--; c--; } }
  }
  if (task == O_ELITE && !waves && spawn_n) { spawn_q[spawn_n-1] = captain_kind(); capt_w = 1; }      /* the captain comes in first */
}
FN void free_near(u8 x, u8 y) {                             /* -> mid_x, mid_y: the free cell closest to a point */
  u8 c = 224, d, m = 255; while (c) { c--; if (cm[c]) continue; d = dist8((c << 4)+8, (c & 0xF0)+10, x, y); if (d < m) { m = d; mid_x = (c << 4)+8; mid_y = (c & 0xF0)+10; } }
}
FN void task_start(void) {
  u8 i; const area_t *a = ar+area-1;
  nk = depth == 0 ? 2 : depth == 1 ? 3 : depth == 2 ? 4 : 6; if (area > 2 && nk < 3) nk = 3;
  budget = 6+area+depth+(depth >> 1); if (gmode == 1) { budget = 6+stage+(stage >> 1); if (budget > 44) budget = 44; nk = stage > 6 ? 6 : 3+(stage >> 1); } if (diff) budget += budget >> 2; if (co) budget += budget >> 1; waves = depth > 2 ? 4 : 3; prog = 255; tl = 0; gst = G_FIGHT;
  if (task == O_ELITE) { budget += budget >> 2; waves = 4; }
  if (task == O_NEST) { nest_k[0] = K_MITE; nest_k[1] = a->k[1]; nest_k[2] = a->k[0]; for (i = 0; i != 3; i++) { free_near(i == 0 ? 60 : i == 1 ? 196 : 128, i == 2 ? 54 : 150); alien_new(K_NEST, mid_x, mid_y); } waves = 0; say(Y_NESTS, 150); return; }
  if (task == O_HOLD) { prog = 44; tl = 0; budget = 4+(area >> 1); say(Y_HOLD, 150); wave_in(); return; }
  if (task == O_LINK) { free_near(128, 112); sp_x = mid_x; sp_y = mid_y; sp_r = 38; prog = 0; tl = 0; budget = 4+(area >> 1); say(Y_INSIDE, 150); wave_in(); return; }
  waves--; wave_in(); say(task == O_ELITE ? Y_ELITE : Y_CONTACT, 90);
}
/* 1 when the task is done */
FN u8 task_step(void) {
  u8 i, n;
  if (task == O_CLEAR || task == O_ELITE) { if (!spawn_n && en_n < 3) { if (waves) { waves--; wave_in(); sfx(S_CONTACT); } else if (!en_n) return 1; } return 0; }
  if (task == O_NEST) { for (n = i = 0; i != NE; i++) if (en[i].kind == K_NEST) n++; if (!n && !en_n) return 1; return 0; }
  if (task == O_BOSS) return !bo_on;
  if (prog && prog != 255 && task == O_HOLD) { if (++tl == 46) { tl = 0; prog--; hud_new = 1; if (!prog) { prog = 255; hud_new = 1; } } if (!spawn_n && en_n < 5) wave_in(); return 0; }
  if (task == O_LINK && prog != 255) {
    for (n = i = 0; i != 2; i++) if (pl[i].act < A_DOWN && dist8(PXH(pl+i), PYH(pl+i), sp_x, sp_y) < 38) n++;
    if (n) { tl += n; if (tl > 27) { tl = 0; prog++; hud_new = 1; sfx(S_TYPE); if (prog == 44) { prog = 255; sp_r = 0; flash(3, 8); sfx(S_BIGBOOM); quake(8); for (i = 0; i != NE; i++) if (er[i]) alien_hit(i, 60, 0, H_ALL | H_BLAST); spawn_n = 0; return 0; } } }
    if (!spawn_n && en_n < 5) wave_in(); return 0;
  }
  return !en_n && !spawn_n;
}

/* ---------------------------------------------------------------- the ways out */
FN u8 pick_prize(u8 not1, u8 not2) {
  u8 k, n = 20;
  while (n--) {
    k = rnd() & 7; k = k < 2 ? I_BIGMED : k < 4 ? I_CORES : k < 6 ? I_CRATE : k == 6 ? I_LOG : I_HEART;
    if (k == not1 || k == not2) continue;
    if (k == I_CRATE && owned == 0x0FFF) continue;
    if (k == I_LOG && ((logs >> (area-1)) & 1)) continue;
    if (k == I_HEART && (depth < 2 || pl[0].hpmax+pl[1].hpmax > 13)) continue;
    if (k == I_BIGMED && pl[0].hp == pl[0].hpmax && pl[1].hp == pl[1].hpmax) continue;
    return k;
  }
  return I_CORES;
}
FN void ways(void) {
  u8 g, a = 0, b = 0, n = 0; gate = 0;
  if (gmode == 1 ? stage % 6 == 4 : depth == ROOMS_N-1) { g = entry == 0 ? 1 : 0; gate = 1 << g; sign[g] = I_BOSS; }
  else for (g = 0; g != 4; g++) if (g != entry && n != 3) {
    a = n == 0 && depth && !((logs >> (area-1)) & 1) && depth > 1 ? I_LOG : pick_prize(n ? sign[g-1] ? sign[g-1] : b : 0, b); if (!n) b = a; n++; gate |= 1 << g; sign[g] = a;
  }
  gate_open = 1; gates_set(0);
}
/* the prize of this room */
static const u8 w_order[12] = { W_BREACH, W_DRAGON, W_SAW, W_ARC, W_STICK, W_LONG, W_THRESH, W_EDGE, W_SWARM, W_SING, W_FROST, W_RIFLE };
FN void take(void) {
  u8 i, k = got; marine *m = pl; got = 0;
  switch (k) {
    case I_BIGMED: for (i = 0; i != 2; i++, m++) { m->hp = m->hp+3 > m->hpmax ? m->hpmax : m->hp+3; if (m->act == A_DOWN) m->act = A_OUT; } sfx(S_VITALS); say(Y_PATCHED, 100); break;
    case I_CORES: cores += 8+area; sfx(S_CORE2); say(Y_CORES, 100); break;
    case I_HEART: for (i = 0; i != 2; i++, m++) { if (m->hpmax < 7) m->hpmax++; m->hp = m->hpmax; } sfx(S_VITALS); say(Y_STRONGER, 100); break;
    case I_LOG: logs |= 1 << (area-1); sfx(S_EVID); say(Y_LOG, 140); break;
    case I_CRATE: { u8 j = rndn(4); for (i = 0; i != 12; i++) { k = w_order[i]; if (owned & (1 << k)) continue; if (!j) break; j--; } if (i == 12) for (i = 0; i != 12; i++) if (!(owned & (1 << w_order[i]))) { k = w_order[i]; break; }
      owned |= 1 << k; m = pl+got_by; m->wpn = k; m->mk = marks[k]; m->heat = m->jam = m->chg = 0; m->fresh = 8; sfx(S_WEAPON); say(Y_NEWGUN, 90); break; }
  }
  hud_new = 1;
}

/* ---------------------------------------------------------------- the loop of one room */
static u8 kept[4];                                           /* what was pressed and let go while everything stood still after a hit: it counts when things move again */
FN void step(void) {
  if (slow_t) { slow_t--; if (tick & 1) { marines_step(); return; } }
  if (stop_t) { stop_t--; kept[0] |= hit[0]; kept[1] |= hit[1]; kept[2] |= let[0]; kept[3] |= let[1]; return; }
  hit[0] |= kept[0] & ~J_START; hit[1] |= kept[1] & ~J_START; let[0] |= kept[2]; let[1] |= kept[3]; memset(kept, 0, 4);
  marines_step(); bullets_step(); aliens_step(); shots_step(); boss_step(); storm_step(); room_step();
}
FN u8 leaving(void) {                                       /* which gate someone walks through, or 255 */
  u8 i, x, y; marine *m = pl; if (gst != G_OPEN) return 255;
  for (i = 0; i != 2; i++, m++) if (m->act < A_DOWN) { x = PXH(m); y = PYH(m); if (y < 9) return 0; if (x > 245) return 1; if (y > 215) return 2; if (x < 10) return 3; }
  return 255;
}
static const u8 ent_x[4] = { 128, 231, 128, 25 }, ent_y[4] = { 26, 116, 200, 116 };
FN void put_in(void) {                                      /* the marines come in at `entry` */
  u8 i; for (i = 0; i != 2; i++) { marine *m = pl+i; if (co && m->act >= A_DOWN) { m->act = A_RUN; if (!m->hp) m->hp = 1; } m->x = (u16)(ent_x[entry]+(co ? i ? 6 : -6 : 0)) << 8; m->y = (u16)ent_y[entry] << 8; m->px = m->py = 0; m->tgt = m->last = 255; m->a_t = m->steer = m->chg = 0; m->inv = 40; if (m->act < A_DOWN) m->act = A_RUN; }
}
enum { E_DEAD = 8, E_QUIT };
#ifdef PROF
u8 pg[4];                                                    /* for test/prof.py: when step() was over, what drawing should take, what it took, steps held */
#define PG(i, v) pg[i] = v
#else
#define PG(i, v)
#endif
FN u8 room_run(void) {
  u8 g, e, t, sc = 60, dc = 40, dead = 0, held = 0; static u8 pw; gt = 0; gst = G_IN; prog = 255; spawn_n = 0;
  while (1) {
    /* One step of the game for each frame. While there is time to spare, a step begins at the blank, so that a press is seen
       as soon as possible. In a crowd (sc: lines a step takes, dc: drawing it) it begins as soon as the last picture is done
       and only the drawing waits for the blank: what one step leaves over helps the next. When that isn't enough either,
       the last picture stays for one frame more (two at most) and the game keeps its speed. */
    if (sc+dc < 96) settle();
    /* Linked, a step needs what the partner pressed at the last one. The console that is almost a frame ahead of the other waits for that every
       time and has nothing left for a heavy step: it lets one frame pass, once, and then neither has to wait (pw: lines waited, on average, times 8) */
    if (lk_on) { t = lines(); pads(); t = lines()-t; pw += t > 60 ? 60 : t; pw -= pw >> 3; if (pw > 180) { pw = 0; due++; } } else pads();
    tick++; t = lines();
    if (bo_on) film_step(); step(); g = lines()-t; if (g > sc) sc = g; else if (sc) sc--; PG(3, g);
    settle(); while ((u8)(due-frames-2) < 100) { __asm__("halt\nnop"); }
    g = spent(); PG(0, g); PG(1, dc);
    if (held < 2 && (g == 255 || g+dc > 150)) {
      held++; skipped++;
      if (vq_left < 40 || mq_n > 4 || (lk_on && bo_on && film_busy())) { on = 40; post(); }      /* linked: a giant's next pose must take the same number of steps on both consoles */
    } else {
      held = 0; if (g == 255) { due = frames+1; g = spent(); }
      draw(); e = spent(); PG(2, e); if (e == 255) { if (dc < 80) dc += 3; } else { e -= g; dc = (u8)((dc+e+1) >> 1); }
      hud_step(); post();
    }
    due++;
    if (++frac_ == 60) { frac_ = 0; secs++; }
    if ((hit[0] | (co ? hit[1] : 0)) & J_START) { if (ui_pause()) return E_QUIT; hud_new = 1; }
    if (hint && !(tick & 127) && !(tick >> 7 & 1)) { hint--; say(co && hint_i == Y_H4 ? Y_CLOSE : hint_i, 170); hint_i++; }
    if (dbg_kind) { if (!spawn_n && en_n < dbg_n) { if (dbg_pal != 255) { u8 c[3]; c[0] = c[1] = c[2] = dbg_pal; colours(c); dbg_pal = 255; } spawn_q[spawn_n++] = dbg_kind; } continue; }
    switch (gst) {
      case G_IN: if (++gt == 26) { if (task == O_BOSS) { gst = G_FIGHT; } else { gates_set(1); sfx(S_GATE); task_start(); } } break;
      case G_FIGHT: if (task_step()) { gst = G_PRIZE; gt = 0; slow_t = 34; gold(0, 0, 255); sfx(S_CLEAR); say(Y_CLEAR, 100); prog = 255; } break;
      case G_PRIZE: if (++gt == 30) { item *q = it; u8 i; for (i = 0; i != NP-1 && q->k; i++) q++; free_near(128, 120); q->k = prize; q->x = mid_x; q->y = mid_y; q->t = 10; q->a = 0; fx_new(X_RING, mid_x, mid_y-6, 14, 0); } if (gt == 60) { if (task == O_BOSS) { gate = area == 2 ? 4 : 1; gate_open = 1; gates_set(0); tl = 0; } else ways(); gst = G_OPEN; } break;
      case G_OPEN: if (task == O_BOSS) { item *q = it; for (g = 0; g != NP; g++, q++) if (q->k == prize) break; if (g == NP && ++tl > 150) return 0; } break;      /* nothing more to do here */
    }
    if (got) take();
    g = leaving(); if (g != 255) return g;
    if (pl[0].act >= A_DOWN && pl[1].act >= A_DOWN && !(pl[lead].act == A_DOWN && pl[lead].t < 90)) { if (++dead > 40) return E_DEAD; } else dead = 0;
  }
}
FN void room_show(u8 n) { room_load(n); memcpy(obp, obj_pal, 40); { u8 c[3]; memcpy(c, ar[area-1].col, 3); if (arena) c[2] = AP_HOT; colours(c); } weather = ar[area-1].wea; put_in(); lead = co ? 0 : cur; cam_snap(); pal_new = P_BG | P_OB; }
/* the point to come back to: on Easy every room, on Hard the start of an area and the giant's door */
FN void keep(void) {
  u8 i; sv.area = area; sv.diff = diff; sv.depth = depth; sv.entry = entry; sv.prize = prize; memcpy(sv.order, order, 6); memcpy(sv.marks, marks, 12); sv.cores = cores; sv.owned = owned; sv.logs = logs; sv.secs = secs; sv.kills = kills; sv.deaths = deaths; sv.cur = cur;
  for (i = 0; i != 2; i++) { sv.wpn[i] = pl[i].wpn; sv.hp[i] = pl[i].hp; sv.hpmax[i] = pl[i].hpmax; }
  save_game();
}
FN void who_(void) { cur = co ? me ^ sides : cur; }
FN void fit(void) { u8 i; marine *m = pl; for (i = 0; i != 2; i++, m++) { m->mk = marks[m->wpn]; m->act = co || i == cur ? A_RUN : A_OUT; m->in = co ? i ^ sides : 0; m->heat = m->jam = m->chg = m->trig = m->hot = 0; m->fresh = 6; } mshown[0] = mshown[1] = 9999; }
FN void back(void) {
  u8 i, d = deaths; marines_init(); area = sv.area; diff = sv.diff; depth = sv.depth; entry = sv.entry; prize = sv.prize; memcpy(order, sv.order, 6); memcpy(marks, sv.marks, 12); cores = sv.cores; owned = sv.owned; logs = sv.logs; secs = sv.secs; kills = sv.kills; cur = sv.cur; who_(); deaths = d > sv.deaths ? d : sv.deaths;
  for (i = 0; i != 2; i++) { pl[i].wpn = sv.wpn[i]; pl[i].hpmax = sv.hpmax[i]; pl[i].hp = sv.hp[i] < 3 ? 3 : sv.hp[i]; } fit();
}
FN void fresh(u16 own) { marines_init(); memset(marks, 0, 12); cores = logs = secs = kills = 0; deaths = 0; frac_ = 0; owned = own; cur = 0; who_(); depth = 0; stage = 0; hint = 0; fit(); }
FN void heal(u8 n) { u8 i; marine *m = pl; for (i = 0; i != 2; i++, m++) { m->hp = m->hp+n > m->hpmax ? m->hpmax : m->hp+n; } fit(); }
FN void shuffle(void) { u8 i, j, g; for (i = 0; i != 6; i++) order[i] = i; for (i = 5; i; i--) { j = rndn(i+1); g = order[i]; order[i] = order[j]; order[j] = g; } }
/* one room or one giant. The way out, E_DEAD or E_QUIT */
FN u8 one(u8 room, u8 giant) {
  u8 g; hard = diff; if (giant) entry = 2; gate = giant ? 0 : 1 << entry; room_show(room); if (giant) { task = O_BOSS; prize = I_CORES; boss_start(giant-1); } if (lk_why) { say(Y_WAITING, 200); lk_why = 0; } fade_in(); if (giant) { song(boss_song[giant-1]); say(Y_BOSS1+giant-1, 120); }
  g = room_run(); if (g < 4) { prize = sign[g]; entry = (g+2) & 3; } fade_out(); bo_on = 0; weather = 0; return g;
}
/* one area: six rooms and the giant. 0: done */
FN u8 area_run(void) {
  u8 g; hud_init();
  while (1) {
    if (depth == ROOMS_N) { g = one(arenas[area-1], area); return g < 4 ? 0 : g; }
    task = plan_[area-1][depth]; if (song_now != ar[area-1].song) song(ar[area-1].song); if (!depth) say(Y_AREA1+area-1, 120);
    if (gmode == 0 && area == 1 && !dbg_area && depth && depth < 4) { hint = 2; hint_i = Y_H5+((depth-1) << 1); }      /* two lines more in each of the next three rooms, also after a break */
    g = one(area_rooms[area-1][order[depth]], 0); if (g > 3) return g;
    depth++; if (!diff || depth == ROOMS_N) keep();
  }
}
FN void campaign(u8 again) {
  u8 g, log;
  if (again) { deaths = 0; back(); } else { fresh(START_GUNS); area = 1; hint = 4; hint_i = Y_H1; ui_story(0, 3); }
  while (1) {
    if (!again) {
      if (area > 1) { ui_story(area+2, area+2); ui_armoury((logs >> (area-2)) & 1 ? area-1 : 0); fit(); }
      shuffle(); if (area == 1) for (g = 0; g != 6; g++) order[g] = g;
      entry = 2; prize = area == 1 ? I_CRATE : I_CORES; depth = 0; keep();
    }
    g = area_run(); again = 0;
    if (g == E_QUIT) { song(0); return; }
    if (g == E_DEAD) { deaths++; if (!ui_over()) return; back(); heal(9); again = 1; if (depth == ROOMS_N || (diff && area > 1)) { ui_armoury(0); fit(); keep(); } continue; }      /* other weapons may do better */
    heal(9); if (++area < 10) continue;
    g = 0; for (log = 0; log != 9; log++) if (logs & (1 << log)) g++;
    song(0); if (logs & 256) ui_log(9); if (g == 9) { ui_story(13, 14); } else ui_story(12, 12);
    ui_result(0, g); memset(&sv, 0, sizeof sv); save_game(); return;
  }
}
/* rooms without end; every sixth one is a giant */
FN void stand(void) {
  u8 g; fresh(START_GUNS); hud_init(); entry = 2; prize = I_CRATE; logs = 0x1FF; area = rndn(9)+1; shuffle();
  while (1) {
    if (stage % 6 == 5) g = one(arenas[area-1], area);
    else { task = stage ? rnd() & 7 : O_CLEAR; if (task > O_ELITE) task = O_CLEAR; if (!(stage % 3)) song(ar[area-1].song); depth = stage < 4 ? stage : 3; say(Y_AREA1+area-1, 90); g = one(area_rooms[area-1][order[stage % 6]], 0); }
    if (g > 3) break; stage++; if (stage % 3 == 0 && stage % 6 != 3) area = rndn(9)+1; if (!(stage % 6)) heal(2);
  }
  song(0); ui_result(1, stage);
}
FN void rush(void) {
  u8 g = 0; fresh(0x0FFF); cores = 60; area = 1;
  while (1) { ui_armoury(0); fit(); hud_init(); depth = ROOMS_N; g = one(arenas[area-1], area); if (g > 3) break; heal(2); cores += 10; if (area == 9) { area = 10; break; } area++; }
  g = area > 9 ? 10 : area-1; if (area > 9) area = 9; song(0); ui_result(2, g);
}
void play(void) BANKED {
  u8 m; ui_boot(); wait(3);
  if (dbg_area | dbg_room | dbg_kind) { fresh(START_GUNS); area = dbg_area ? dbg_area : 1; while (1) { entry = 2; prize = area == 1 ? I_CRATE : I_CORES; depth = dbg_room ? ROOMS_N : 0; shuffle(); if (area == 1) for (m = 0; m != 6; m++) order[m] = m; if (!area_run() && ++area > 9) area = 1; heal(9); } }      /* tests start here */
  while (1) {
    if (lk_on) link_stop(); ui_home(); m = ui_title(); if (m == M_LINK) { m = ui_link(); if (m == 255) continue; } gmode = m == M_STAND ? 1 : m == M_RUSH ? 2 : 0; if (m == M_CONT || m == M_NEW) campaign(m == M_CONT); else if (gmode == 1) stand(); else if (gmode == 2) rush();
  }
}
