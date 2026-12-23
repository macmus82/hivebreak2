#pragma once
/* names of the sounds, in the order tools/gen_sound.py makes them (it reads this list) */
enum { S_NONE, S_RIFLE, S_RIFLE2, S_BREACH, S_FLAME, S_FROST, S_ZAP, S_SAW, S_CATCH, S_BALL, S_THRESH, S_LOB, S_EDGE, S_JAM, S_READY, S_RAIL, S_ROCKET, S_LOCK,
  S_NO, S_PLANT, S_CHARGE, S_PHASE, S_SLOW, S_TAG, S_SLAM, S_HURT, S_DOWN, S_CLINK, S_BOOM, S_HIT, S_GORE, S_BIGGORE, S_FREEZE, S_SHATTER, S_SPIT, S_POUNCE, S_ROAR, S_STOMP, S_CRATE, S_SPAWN,
  S_GATE, S_OPEN, S_PICK, S_CORE, S_MOVE, S_OK, S_BACK, S_TYPE, S_THUNDER, S_ALARM, S_WARN, S_TITLE, S_CONTACT, S_CLEAR, S_WEAPON, S_VITALS, S_EVID, S_GO, S_WIN, S_SHRIEK, S_HUGE, S_BIGBOOM, S_CORE2, S_LOADED, S_PERFECT, S_FUMBLE, S_GRAZE, S_GOLD, S_CUT, S_SKY, S_BEAM, S_FULL, S_DUCK, N_SFX };
void sfx(u8 n);                                            /* plays a sound */
void song(u8 n);                                           /* starts a song (M_ names in assets.h), 0 = silence */
void snd_init(void);
extern u8 song_now, mus_on, sfx_on;
