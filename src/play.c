#pragma bank 1
#include "hb.h"
#include "snd.h"
/* The loop. */
extern u8 spawn_q[16], spawn_n;
FN void colours(u8 a, u8 b, u8 c) { u8 i; apal[0] = a; apal[1] = b; apal[2] = c; for (i = 0; i != 3; i++) memcpy(obp+40+(i << 3), alien_pal[apal[i]], 8); pal_new |= P_OB; }
FN void step(void) {
  if (slow_t) { slow_t--; if (tick & 1) { marines_step(); return; } }
  if (stop_t) { stop_t--; return; }
  marines_step(); bullets_step(); aliens_step(); shots_step(); boss_step(); room_step();
}
u8 dbg_kind, dbg_pal, dbg_n; u8 dbg_room;                                              /* tests write here to start in another room */
void play(void) BANKED {
  u8 i; memcpy(obp, obj_pal, 40); colours(AP_RUST, AP_VIOLET, AP_MOSS);
  vq(ART(FX), 0x8200, 32); frame(); vq(ART(FX)+512, 0x8400, 64); frame();
  hud_init(); area = 1; gate = 15; marines_init(); pl[0].act = A_RUN; pl[0].x = 0x8000; pl[0].y = 0xB000; cur = 0;
  i = dbg_room == 0xA5 ? ROOM_BOSS1 : ROOM_ASH1; room_load(i); camx = 48; camy = 70; pal_new = P_BG | P_OB; if (i == ROOM_BOSS1) boss_start(0); fade_in(); gates_set(1); song(i == ROOM_BOSS1 ? M_BOSS1 : M_ASH);
  while (1) {
    if (dbg_kind) { if (!spawn_n && en_n < dbg_n) { if (dbg_pal != 255) { colours(dbg_pal, dbg_pal, dbg_pal); dbg_pal = 255; } spawn_q[spawn_n++] = dbg_kind; } }
    else if (i == ROOM_ASH1 && !spawn_n && !en_n) { for (i = 0; i != 5; i++) spawn_q[spawn_n++] = K_MITE; spawn_q[spawn_n++] = K_HOUND; spawn_q[spawn_n++] = K_SPITTER; spawn_q[spawn_n++] = K_HOUND; spawn_q[spawn_n++] = K_RAM; i = ROOM_ASH1; }
    if (bo_on) film_step(); step(); if (spent() < 110) hud_step(); draw(); frame();
  }
}
