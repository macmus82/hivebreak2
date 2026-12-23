#pragma once
/* screens and the cartridge's memory (src/ui.c) */
typedef struct { u8 magic, seq, area, diff, depth, entry, prize, order[6], wpn[2], hp[2], hpmax[2], cur, marks[12]; u16 cores, owned, logs, secs, kills; u8 deaths, sum[2]; } save_t;
typedef struct { u8 magic, seq, opt, ends; u16 stand[2], rush[2]; u8 sum[2]; } rec_t;
extern save_t __at(0xD600) sv; extern rec_t __at(0xD680) rec; extern u8 opt;
#define O_SHAKE 1
#define O_FLASH 2
#define O_MUSIC 4
enum { M_CONT, M_NEW, M_STAND, M_RUSH, M_LINK, M_OPT, M_EASY, M_HARD };
void ui_boot(void) BANKED; void ui_home(void) BANKED; u8 ui_title(void) BANKED; u8 ui_link(void) BANKED; void ui_story(u8 a, u8 b) BANKED; void ui_armoury(u8 log) BANKED; void ui_log(u8 n) BANKED; u8 ui_over(void) BANKED; void ui_result(u8 mode, u16 n) BANKED;
u8 ui_pause(void) BANKED; void save_game(void) BANKED; void save_rec(void) BANKED;
extern u16 secs, kills; extern u8 deaths;
