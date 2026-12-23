#pragma bank 1
#include "hb.h"
#include "snd.h"
/* The loop. */
extern u8 spawn_q[16], spawn_n;
static void step(void) {
  if (slow_t) { slow_t--; if (frames & 1) { marines_step(); return; } }
  if (stop_t) { stop_t--; return; }
  marines_step(); bullets_step(); aliens_step(); shots_step(); room_step();
}
void play(void) BANKED {
  u8 i; memcpy(obp, obj_pal, 40); for (i = 0; i != 3; i++) memcpy(obp+40+(i << 3), alien_pal[i == 0 ? AP_RUST : i == 1 ? AP_VIOLET : AP_MOSS], 8);
  vq(B_FX, A_FX, 0x8200, 32); frame(); vq(B_FX, A_FX+512, 0x8400, 64); frame();
  hud_init(); area = 1; gate = 15; marines_init(); pl[0].act = A_RUN; pl[0].x = 0x8000; pl[0].y = 0x9600; cur = 0;
  room_load(0); camx = 48; camy = 70; pal_new = P_BG | P_OB; fade_in(); gates_set(1); snd_on = 0;
  while (1) {
    if (!spawn_n && !en_n) { for (i = 0; i != 5; i++) spawn_q[spawn_n++] = K_MITE; spawn_q[spawn_n++] = K_HOUND; spawn_q[spawn_n++] = K_SPITTER; spawn_q[spawn_n++] = K_HOUND; spawn_q[spawn_n++] = K_RAM; }
    step(); hud_step(); draw(); frame();
  }
}
void sfx(u8 n) NONBANKED { n; }
void song(u8 n) BANKED { n; }
