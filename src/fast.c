#include "hb.h"
/* The loops that run for every shot, bullet and alien in every frame, in assembly. All in the first bank.
   High memory FFC0-FFCF is their scratch pad. */
shot __at(0xC480) sh[NS]; u8 __at(0xC5C0) box[8]; u8 __at(0xC5C8) shl[NS]; u8 __at(0xFFD0) shot_look[10]; bullet __at(0xC600) bu[NB]; alien __at(0xC700) en[NE]; u8 __at(0xDA00) fwa[256]; u8 __at(0xDB00) fwb[256]; u8 __at(0xDC00) fq[256];
u8 __at(0xC430) et[16];
u8 hitwall, sh_ev, bu_ev, fl_page, fl_go, fl_h, fl_t; u8 rot, shx, shy;

/* A = speed, HL = place (low, high): adds a sixteenth of the speed. Out: HL two further, A = the new pixel. Uses DE */
void adv1(void) __naked NONBANKED {
  __asm
    swap a
    ld e, a
    and a, #0x0F
    bit 3, a
    jr z, 1$
    or a, #0xF0
1$:
    ld d, a
    ld a, e
    and a, #0xF0
    add a, (hl)
    ld (hl+), a
    ld a, (hl)
    adc a, d
    ld (hl+), a
    ret
  __endasm;
}

/* bullets that fly: kinds 1-8. Leaves in ev: 1 out of time, 2 wall, 0x80+n alien n */
void bullets_fly(void) __naked NONBANKED {
  __asm
    xor a
    ld (_bu_ev), a
    ld hl, #0xC600
    ld b, #16
1$:
    ld a, (hl)
    or a
    jr z, 7$
    cp a, #9
    jr nc, 7$
    push bc
    ld c, l
    ld a, l
    add a, #7
    ld l, a
    dec (hl)
    jr nz, 2$
    ld a, c
    add a, #15
    ld l, a
    ld (hl), #1
    ld a, #1
    ld (_bu_ev), a
    ld a, c
    add a, #7
    ld l, a
2$:
    dec l
    ld a, (hl-)
    ld b, a                ; vy
    ld a, (hl)
    ld l, c
    inc l
    call _adv1
    ldh (0xC0), a
    ld a, b
    call _adv1
    ld e, a
    add a, #6
    and a, #0xF0
    ld l, a
    ldh a, (0xC0)
    ld b, a
    swap a
    and a, #0x0F
    or a, l
    ld l, a
    ld h, #0xC3
    ld a, #2
    bit 1, (hl)
    jr nz, 4$
    ld a, (_tick)
    swap a
    xor a, c
    and a, #0x10
    jr nz, 6$              ; aliens: every other frame is enough at this speed
    ld a, b
    push bc
    call _scan
    pop bc
    cp a, #0xFF
    jr z, 6$
    or a, #0x80
4$:
    ld b, a
    ld h, #0xC6
    ld a, c
    add a, #15
    ld l, a
    ld (hl), b
    ld a, #1
    ld (_bu_ev), a
6$:
    ld h, #0xC6
    ld l, c
    pop bc
7$:
    ld a, l
    add a, #16
    ld l, a
    dec b
    jr nz, 1$
    ret
  __endasm;
}

/* alien shots: 40 of 8 bytes, from C480 to C5BF, read in one go. box: x, y of both marines (y 240: can't be hit). Marks: 0x80 wall, 0x40 / 0x20
   marine 0 / 1, 0x10 it came near one of them for the first time (0x08 stays on). Gold (4) flies through everything. The marked ones are listed
   in shl: low byte of the place, bit 0 for the page; sh_ev counts them. A wall is looked for in every second step, unless a marine is near.
   FFC1, FFC2: x+12 of the marines; FFCB: near */
void shots_fly(void) __naked NONBANKED {
  __asm
    xor a
    ld (_sh_ev), a
    ld hl, #0xC5C0
    ld a, (hl+)
    add a, #12
    ldh (0xC1), a
    inc l
    ld a, (hl+)
    add a, #12
    ld b, a
    ld a, (hl)
    cp a, #240
    jr nz, 9$
    ld b, #12              ; nobody there: only the edge of the room is looked at twice
9$:
    ld a, b
    ldh (0xC2), a
    ld hl, #0xC480
    ld a, (_tick)
    rrca
    jp nc, 11$
1$:
    ld a, (hl)
    or a
    jr z, 6$
    ld c, a
    inc l
    dec (hl)
    jr z, 5$
    inc l
    ld a, (hl+)
    swap a
    ld e, a
    and a, #0x0F
    xor a, #0x08
    sub a, #0x08
    ld d, a
    ld a, e
    and a, #0xF0
    add a, (hl)
    ld (hl+), a
    ld a, (hl)
    adc a, d
    ld (hl+), a
    ld b, a
    ld a, (hl+)
    swap a
    ld e, a
    and a, #0x0F
    xor a, #0x08
    sub a, #0x08
    ld d, a
    ld a, e
    and a, #0xF0
    add a, (hl)
    ld (hl+), a
    ld a, (hl)
    adc a, d
    ld (hl+), a
    ld e, a                ; B, E: where it is now; HL: the next one
    ldh a, (0xC1)
    sub a, b
    cp a, #26
    jr c, 7$
    ldh a, (0xC2)
    sub a, b
    cp a, #26
    jr c, 7$
3$:
    bit 2, c
    jr nz, 4$
    ld a, e
    add a, #6
    and a, #0xF0
    ld e, a
    ld a, b
    swap a
    and a, #0x0F
    or a, e
    ld e, a
    ld d, #0xC3
    ld a, (de)
    and a, #2
    jr z, 4$
    ld d, #0x80
    call 20$
4$:
    ld a, l
    cp a, #0xC0
    jr nz, 11$
    ld a, h
    cp a, #0xC5
    jr nz, 11$
    ret
5$:                       ; its time is over
    dec l
    ld (hl), #0
6$:
    ld a, l
    add a, #8
    ld l, a
    jr nc, 4$
    inc h
    jr 4$
7$:
    call 21$
    jr 4$
11$:
    ld a, (hl)
    or a
    jr z, 16$
    ld c, a
    inc l
    dec (hl)
    jr z, 15$
    inc l
    ld a, (hl+)
    swap a
    ld e, a
    and a, #0x0F
    xor a, #0x08
    sub a, #0x08
    ld d, a
    ld a, e
    and a, #0xF0
    add a, (hl)
    ld (hl+), a
    ld a, (hl)
    adc a, d
    ld (hl+), a
    ld b, a
    ld a, (hl+)
    swap a
    ld e, a
    and a, #0x0F
    xor a, #0x08
    sub a, #0x08
    ld d, a
    ld a, e
    and a, #0xF0
    add a, (hl)
    ld (hl+), a
    ld a, (hl)
    adc a, d
    ld (hl+), a
    ld e, a                ; B, E: where it is now; HL: the next one
    ldh a, (0xC1)
    sub a, b
    cp a, #26
    jr c, 17$
    ldh a, (0xC2)
    sub a, b
    cp a, #26
    jr c, 17$
14$:
    ld a, l
    cp a, #0xC0
    jp nz, 1$
    ld a, h
    cp a, #0xC5
    jp nz, 1$
    ret
15$:                       ; its time is over
    dec l
    ld (hl), #0
16$:
    ld a, l
    add a, #8
    ld l, a
    jr nc, 14$
    inc h
    jr 14$
17$:
    call 21$
    jr 14$
20$:                       ; the shot before HL gets the mark D and goes on the list
    push hl
    ld a, l
    sub a, #8
    ld l, a
    jr nc, 22$
    dec h
22$:
    ld a, (hl)
    or a, d
    ld (hl), a
    ld a, h
    and a, #1
    or a, l
    ld c, a
    ld a, (_sh_ev)
    inc a
    ld (_sh_ev), a
    add a, #0xC7
    ld e, a
    ld d, #0xC5
    ld a, c
    ld (de), a
    pop hl
    ret
21$:                       ; a marine may be near the shot at B, E of kind C
    bit 2, c
    ret nz
    push hl
    ld a, e
    add a, #6
    and a, #0xF0
    ld l, a
    ld a, b
    swap a
    and a, #0x0F
    or a, l
    ld l, a
    ld h, #0xC3
    ld d, #0x80
    bit 1, (hl)
    jr nz, 24$
    xor a
    ldh (0xCB), a
    ld hl, #0xC5C0
    ld d, #0x40
    call 28$
    jr c, 24$
    ld l, #0xC2
    ld d, #0x20
    call 28$
    jr c, 24$
    pop hl
    ldh a, (0xCB)
    or a
    ret z
    bit 3, c
    ret nz
    ld d, #0x18
    jr 20$
24$:
    pop hl
    jr 20$
28$:                       ; the point B, E and the marine at HL. Carry: hit. FFCB: only near
    ld a, b
    sub a, (hl)
    add a, #13
    cp a, #26
    ret nc
    ldh (0xCD), a
    inc l
    ld a, e
    sub a, (hl)
    add a, #14
    cp a, #28
    ret nc
    ld l, a
    ld a, c
    cp a, #2
    ldh a, (0xCD)
    jr z, 29$
    sub a, #10             ; the light on the chest: 6 wide, 8 high
    cp a, #6
    jr nc, 30$
    ld a, l
    sub a, #10
    cp a, #8
    ld l, #0xC0
    ret c
30$:
    ld l, #0xC0
    ld a, #1
    ldh (0xCB), a
    or a
    ret
29$:                       ; fire on the ground: the whole marine
    sub a, #8
    cp a, #10
    ret nc
    ld a, l
    sub a, #7
    cp a, #14
    ret
  __endasm;
}

/* one alien moves by its speed; walls stop it, each direction on its own. DE = the alien (32 bytes, never over a page) */
void alien_go(void *e) __naked NONBANKED {
  e;
  __asm
    ld h, d
    ld a, e
    add a, #15
    ld l, a
    ld a, (hl-)
    ldh (0xC3), a          ; flags
    ld a, (hl)
    srl a
    ldh (0xC2), a          ; reach
    xor a
    ld (_hitwall), a
    ld a, e
    add a, #8
    ld l, a
    ld a, (hl)
    or a
    jr z, 5$
    call 9$
    ld a, e
    add a, #4
    ld l, a
    ld a, (hl+)
    add a, c
    ldh (0xC0), a
    ld a, (hl)
    adc a, b
    ldh (0xC1), a
    ld c, a
    ldh a, (0xC2)
    bit 7, b
    jr z, 1$
    cpl
    inc a
1$:
    add a, c
    swap a
    and a, #0x0F
    ld c, a
    inc l
    inc l
    ld a, (hl)
    and a, #0xF0
    or a, c
    ld l, a
    ld h, #0xC3
    ld a, (hl)
    ld h, d
    and a, #1
    jr z, 3$
    ldh a, (0xC3)
    and a, #2
    jr nz, 3$
    ld a, #1
    ld (_hitwall), a
    jr 5$
3$:
    ld a, e
    add a, #5
    ld l, a
    ldh a, (0xC1)
    ld (hl-), a
    ldh a, (0xC0)
    ld (hl), a
5$:
    ld a, e
    add a, #9
    ld l, a
    ld a, (hl)
    or a
    ret z
    call 9$
    ld a, e
    add a, #6
    ld l, a
    ld a, (hl+)
    add a, c
    ldh (0xC0), a
    ld a, (hl)
    adc a, b
    ldh (0xC1), a
    bit 7, b
    ld b, #2
    jr z, 6$
    ld b, #0xFC
6$:
    add a, b
    and a, #0xF0
    ld c, a
    dec l
    dec l
    ld a, (hl)
    swap a
    and a, #0x0F
    or a, c
    ld l, a
    ld h, #0xC3
    ld a, (hl)
    ld h, d
    and a, #1
    jr z, 7$
    ldh a, (0xC3)
    and a, #2
    jr nz, 7$
    ld a, (_hitwall)
    or a, #2
    ld (_hitwall), a
    ret
7$:
    ld a, e
    add a, #7
    ld l, a
    ldh a, (0xC1)
    ld (hl-), a
    ldh a, (0xC0)
    ld (hl), a
    ret
9$:                        ; BC = A * 16, signed
    swap a
    ld c, a
    and a, #0x0F
    bit 3, a
    jr z, 10$
    or a, #0xF0
10$:
    ld b, a
    ld a, c
    and a, #0xF0
    ld c, a
    ret
  __endasm;
}

/* all aliens that are on the move (want: 1 every frame, 2 every other frame). Walls met are noted in d */
void aliens_move(void) __naked NONBANKED {
  __asm
    ld de, #0xC700
    ld b, #0
1$:
    ld a, (de)
    or a
    jr z, 8$
    ld h, d
    ld a, e
    add a, #30
    ld l, a
    ld a, (hl)
    or a
    jr z, 8$
    dec a
    jr z, 2$
    ld a, (_tick)
    and a, #1
    jr z, 8$
2$:
    push bc
    call _alien_go
    ld a, (_hitwall)
    or a
    jr z, 3$
    ld b, a
    ld a, e
    add a, #31
    ld l, a
    ld a, b
    or a, (hl)
    ld (hl), a
3$:
    pop bc
    ld h, d
    ld a, e
    add a, #5
    ld l, a
    ld a, (hl+)
    ld c, a                ; middle x
    inc l
    ld a, (hl)
    ldh (0xC0), a
    ld a, e
    add a, #14
    ld l, a
    ld a, (hl)
    srl a
    cpl
    inc a
    ld h, a
    ldh a, (0xC0)
    add a, h
    ld h, #0xC4
    push af
    ld a, b
    ld l, a
    ld (hl), c
    add a, #16
    ld l, a
    pop af
    ld (hl), a
8$:
    inc b
    ld a, e
    add a, #32
    ld e, a
    jr nc, 1$
    inc d
    ld a, d
    cp a, #0xC9
    jr nz, 1$
    ret
  __endasm;
}

/* copies an alien, DE to BC (both on 32-byte lines): work on one at a fixed place is twice as quick */
void copy32(const void *from, void *to) __naked NONBANKED {
  from; to;
  __asm
    ld h, d
    ld l, e
    ld d, b
    ld e, c
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ret
  __endasm;
}

/* Every fourth alien in turn: does it touch a neighbour (apart) or a marine (bite)? er+16: its reach, 0 = harmless now.
   box+4: middle x, y of both marines, y 0 = can't be hurt */
void apart(u8 i, u8 j); void bite(u8 i, u8 m);
void aliens_touch(void) __naked NONBANKED {
  __asm
    ld a, (_tick)
    add a, #2
    and a, #3
    ld c, a
1$:
    ld h, #0xC4
    ld a, c
    add a, #0x30
    ld l, a
    ld a, (hl)
    or a
    jr z, 9$
    ld d, a
    ld a, (_tick)
    srl a
    srl a
    add a, c
    and a, #15
    cp a, c
    jr z, 4$
    ld e, a
    add a, #0x20
    ld l, a
    ld a, (hl)
    or a
    jr z, 4$
    ld a, d
    add a, a
    ld b, a
    ld l, e
    ld a, (hl)
    ld l, c
    sub a, (hl)
    add a, d
    cp a, b
    jr nc, 4$
    set 4, e
    set 4, l
    ld a, (hl)
    ld l, e
    sub a, (hl)
    add a, d
    cp a, b
    jr nc, 4$
    ld a, e
    and a, #15
    ld e, a
    ld a, c
    push bc
    push de
    call _apart
    pop de
    pop bc
4$:
    ld hl, #0xC5C4
    call 7$
    ld e, #0
    call c, 8$
    ld hl, #0xC5C6
    call 7$
    ld e, #1
    call c, 8$
9$:
    ld a, c
    add a, #4
    ld c, a
    cp a, #16
    jr c, 1$
    ret
7$:                        ; carry: alien C touches the marine at HL
    ld a, (hl+)
    ld e, a
    ld a, (hl)
    or a
    ret z
    ld b, a
    ld h, #0xC4
    ld l, c
    ld a, d
    add a, a
    ld (_z_t), a
    ld a, e
    sub a, (hl)
    add a, d
    ld e, a
    ld a, (_z_t)
    dec a
    cp a, e
    ccf
    ret nc
    set 4, l
    ld a, b
    sub a, (hl)
    add a, d
    ld e, a
    ld a, (_z_t)
    dec a
    cp a, e
    ccf
    ret
8$:
    ld a, c
    push bc
    push de
    call _bite
    pop de
    pop bc
    ret
  __endasm;
}
u8 z_t;

/* copies a marine's record; 41 bytes, see hb.h */
void mcopy(void *to, const void *from) __naked NONBANKED {
  to; from;
  __asm
    ld l, e
    ld h, d                ; from: BC, to: DE
    .rept 41
    ld a, (bc)
    ld (hl+), a
    inc bc
    .endm
    ret
  __endasm;
}

/* The way to the marines from every cell: a flood from their feet, eight cells a frame. Two maps take turns: one is read
   while the other is filled. fl_page: the high byte of the one being filled */
void flow_run(void) __naked NONBANKED {
  __asm
    ld b, #8
1$:
    ld a, (_fl_h)
    ld hl, #_fl_t
    cp a, (hl)
    jr z, 9$
    ld l, a
    inc a
    ld (_fl_h), a
    ld h, #0xDC
    ld c, (hl)             ; the cell
    ld a, (_fl_page)
    ld d, a
    ld a, c
    sub a, #16
    jr c, 2$
    ld e, #0
    call 7$
2$:
    ld a, c
    add a, #16
    cp a, #224
    jr nc, 3$
    ld e, #4
    call 7$
3$:
    ld a, c
    inc a
    ld e, a
    and a, #15
    ld a, e
    jr z, 4$
    ld e, #2
    call 7$
4$:
    ld a, c
    and a, #15
    jr z, 5$
    ld a, c
    dec a
    ld e, #6
    call 7$
5$:
    dec b
    jr nz, 1$
    ret
9$:
    xor a
    ld (_fl_go), a
    ret
7$:                        ; A: a neighbour, E: the way back
    ld l, a
    ld h, d
    ld a, (hl)
    inc a
    ret nz
    ld h, #0xC3
    ld a, (hl)
    and a, #5
    ret nz
    ld h, d
    ld (hl), e
    ld e, l
    ld a, (_fl_t)
    ld l, a
    inc a
    ld (_fl_t), a
    ld h, #0xDC
    ld (hl), e
    ret
  __endasm;
}

/* puts all aliens into the sprite table, starting with another one each frame, so that on a crowded line everyone gets a turn */
void aliens_draw(void) __naked NONBANKED {
  __asm
    ld a, (_on)
    add a, a
    add a, a
    ld e, a
    ld d, #0xC0
    ld a, (_rot)
    ld h, #0xC7
    bit 3, a
    jr z, 1$
    inc h
1$:
    and a, #7
    swap a
    add a, a
    ld l, a
    ld b, #16
2$:
    ld a, (hl)
    or a
    jp z, 20$
    push hl
    ld a, l
    add a, #16
    ld l, a
    ld a, (hl+)
    or a
    jp z, 19$
    ldh (0xC4), a          ; colours
    ld a, (hl+)
    ldh (0xC5), a          ; first piece
    ld a, (hl)
    ldh (0xC6), a          ; size
    ld a, l
    sub a, #13
    ld l, a
    ld a, (_shx)
    ld c, a
    ld a, (hl+)
    sub a, c
    ld c, a
    add a, #20
    cp a, #200
    jr nc, 19$
    ld a, c
    ldh (0xC7), a          ; x on the screen
    inc l
    ld a, (_shy)
    ld c, a
    ld a, (hl)
    sub a, c
    add a, #8
    cp a, #168
    jr nc, 19$
    ldh (0xC8), a          ; y + 8
    ldh a, (0xC6)          ; dx, dy, across, down of this size
    add a, a
    add a, a
    ld c, a
    push bc
    ld b, #0
    ld hl, #_z_box
    add hl, bc
    pop bc
    ldh a, (0xC7)
    add a, (hl)
    ldh (0xC7), a
    inc hl
    ldh a, (0xC8)
    add a, (hl)
    ldh (0xC8), a
    inc hl
    ld a, (hl+)
    ldh (0xC9), a
    ld h, (hl)             ; H: rows
    ld a, e                ; room for eight more at most
    cp a, #132
    jr nc, 19$
3$:
    ldh a, (0xC9)
    ld l, a                ; L: across
    ldh a, (0xC7)
    ld c, a
4$:
    ldh a, (0xC8)
    ld (de), a
    inc e
    ld a, c
    ld (de), a
    add a, #8
    ld c, a
    inc e
    ldh a, (0xC5)
    ld (de), a
    add a, #2
    ldh (0xC5), a
    inc e
    ldh a, (0xC4)
    ld (de), a
    inc e
    dec l
    jr nz, 4$
    dec h
    jr z, 19$
    ldh a, (0xC8)
    add a, #16
    ldh (0xC8), a
    jr 3$
19$:
    pop hl
20$:
    ld a, l
    add a, #32
    ld l, a
    jr nc, 21$
    ld a, h
    xor a, #0x0F
    ld h, a
21$:
    dec b
    jp nz, 2$
    ld a, e
    srl a
    srl a
    ld (_on), a
    ret
  __endasm;
}
/* x, y from the feet (y less 8), pieces across, pieces down */
const u8 z_box[20] = { 4, (u8)-3, 1, 1,  0, (u8)-4, 2, 1,  0, (u8)-19, 2, 2,  (u8)-4, (u8)-14, 3, 2,  (u8)-8, (u8)-16, 4, 2 };

/* bullets with one plain picture */
void bullets_draw(void) __naked NONBANKED {
  __asm
    ld a, (_on)
    add a, a
    add a, a
    ld e, a
    ld d, #0xC0
    ld hl, #0xC600
    ld b, #16
1$:
    ld a, (hl)
    or a
    jr z, 3$
    ld a, e
    cp a, #160
    jr nc, 9$
    ld c, l
    ld a, l
    add a, #13
    ld l, a
    ld a, (hl-)
    or a
    jr z, 2$
    ldh (0xC4), a
    inc l
    inc l
    ld a, (hl)
    ldh (0xC5), a
    ld a, c
    add a, #2
    ld l, a
    ld a, (_shx)
    cpl
    add a, #5
    add a, (hl)            ; x - shx + 4
    cp a, #172
    jr nc, 2$
    ldh (0xC6), a
    inc l
    inc l
    ld a, (_shy)
    cpl
    add a, #9
    add a, (hl)
    cp a, #160
    jr nc, 2$
    ld (de), a
    inc e
    ldh (0xC7), a
    ldh a, (0xC5)
    bit 4, a
    jr nz, 5$
    ldh a, (0xC6)
    ld (de), a
    inc e
    ldh a, (0xC4)
    ld (de), a
    inc e
    ldh a, (0xC5)
    ld (de), a
    inc e
2$:
    ld l, c
3$:
    ld a, l
    add a, #16
    ld l, a
    dec b
    jr nz, 1$
9$:
    ld a, e
    srl a
    srl a
    ld (_on), a
    ret
5$:                        ; a wide one: two pieces, the second mirrored or the next picture
    and a, #0xEF
    ldh (0xC5), a
    ldh a, (0xC6)
    sub a, #4
    ld (de), a
    inc e
    ldh a, (0xC4)
    ld (de), a
    inc e
    ldh a, (0xC5)
    ld (de), a
    inc e
    ld a, e
    cp a, #160
    jr nc, 2$
    ldh a, (0xC7)
    ld (de), a
    inc e
    ldh a, (0xC6)
    add a, #4
    ld (de), a
    inc e
    ldh a, (0xC4)
    cp a, #120
    jr nc, 6$
    add a, #2
    ld (de), a
    inc e
    ldh a, (0xC5)
    ld (de), a
    inc e
    jr 2$
6$:
    ld (de), a
    inc e
    ldh a, (0xC5)
    xor a, #0x20
    ld (de), a
    inc e
    jr 2$
  __endasm;
}
void shots_draw(void) __naked NONBANKED {
  __asm
    ld a, (_shx)
    cpl
    add a, #5
    ldh (0xC6), a
    ld a, (_shy)
    cpl
    add a, #9
    ldh (0xC7), a
    ld a, (_on)
    add a, a
    add a, a
    ld e, a
    cp a, #160
    ret nc
    ld d, #0xC0
    ld hl, #0xC480
1$:
    ld a, (hl)
    or a
    jr z, 2$
    ld c, a
    ld a, l
    add a, #4
    ld l, a
    ldh a, (0xC6)
    add a, (hl)
    cp a, #172
    jr nc, 2$
    ld b, a
    inc l
    inc l
    inc l
    ldh a, (0xC7)
    add a, (hl)
    cp a, #160
    jr nc, 2$
    ld (de), a
    inc e
    ld a, b
    ld (de), a
    inc e
    ld a, c                ; its look: two bytes for each kind in high memory, with what changes from frame to frame put in by draw()
    and a, #7
    add a, a
    add a, #0xD0
    ld c, a
    ldh a, (c)
    ld (de), a
    inc e
    inc c
    ldh a, (c)
    ld (de), a
    inc e
    ld a, e
    cp a, #160
    jr nc, 3$
2$:
    ld a, l
    or a, #7
    ld l, a
    inc hl
    ld a, l
    cp a, #0xC0
    jr nz, 1$
    ld a, h
    cp a, #0xC5
    jr nz, 1$
3$:
    ld a, e
    srl a
    srl a
    ld (_on), a
    ret
  __endasm;
}

/* ---------------------------------------------------------------- giants: work RAM bank 2 */
/* copies n16 times 16 bytes inside bank 2 */
void wcopy(u16 from, u16 to, u8 n16) __naked NONBANKED {
  from; to; n16;
  __asm
    ldhl sp, #2
    ld a, (hl)
    ldh (0xC0), a
    ld h, d
    ld l, e
    ld a, #2
    ldh (_SVBK_REG + 0), a
1$:
    .rept 16
    ld a, (hl+)
    ld (bc), a
    inc c
    .endm
    jr nz, 2$
    inc b
2$:
    ldh a, (0xC0)
    dec a
    ldh (0xC0), a
    jr nz, 1$
    ld a, #1
    ldh (_SVBK_REG + 0), a
    pop hl
    inc sp
    jp (hl)
  __endasm;
}
u8 fi_x, fi_r, fi_h, fi_or, fi_b; u16 fi_p;
/* lays one picture of a giant over the copied rows. Rows are (skip, count, tiles, colours)..., 255 */
void film_lay(void) __naked NONBANKED {
  __asm
    ldh a, (__current_bank)
    push af
    ld a, (_fi_h)
    ldh (0xC0), a
    ld a, (_fi_or)
    ld b, a
    ld a, (_fi_x)
    ld e, a
    ld a, (_fi_r)
    swap a
    add a, a
    add a, e
    ld e, a
    ld d, #0xD7
    ld hl, #_fi_p
    ld a, (hl+)
    ld h, (hl)
    ld l, a
    ld a, (_fi_b)
    ldh (__current_bank), a
    ld (#0x2000), a
    ld a, #2
    ldh (_SVBK_REG + 0), a
1$:
    push de
2$:
    ld a, (hl+)
    cp a, #255
    jr z, 5$
    add a, e
    ld e, a
    ld a, (hl+)
    ld c, a
    ldh (0xC1), a
3$:
    ld a, (hl+)
    ld (de), a
    inc e
    dec c
    jr nz, 3$
    ldh a, (0xC1)
    ld c, a
    ld a, e
    sub a, c
    ld e, a
    inc d
    inc d
    inc d
4$:
    ld a, (hl+)
    or a, b
    ld (de), a
    inc e
    dec c
    jr nz, 4$
    dec d
    dec d
    dec d
    jr 2$
5$:
    pop de
    ld a, e
    add a, #32
    ld e, a
    jr nc, 6$
    inc d
6$:
    ldh a, (0xC0)
    dec a
    ldh (0xC0), a
    jr nz, 1$
    inc a
    ldh (_SVBK_REG + 0), a
    pop af
    ldh (__current_bank), a
    ld (#0x2000), a
    ret
  __endasm;
}
/* the same from right to left: the giant looks the other way */
void film_layr(void) __naked NONBANKED {
  __asm
    ldh a, (__current_bank)
    push af
    ld a, (_fi_h)
    ldh (0xC0), a
    ld a, (_fi_or)
    ld b, a
    ld a, (_fi_x)
    ld e, a
    ld a, (_fi_r)
    swap a
    add a, a
    add a, e
    ld e, a
    ld d, #0xD7
    ld hl, #_fi_p
    ld a, (hl+)
    ld h, (hl)
    ld l, a
    ld a, (_fi_b)
    ldh (__current_bank), a
    ld (#0x2000), a
    ld a, #2
    ldh (_SVBK_REG + 0), a
1$:
    push de
2$:
    ld a, (hl+)
    cp a, #255
    jr z, 5$
    ld c, a
    ld a, e
    sub a, c
    ld e, a
    ld a, (hl+)
    ld c, a
    ldh (0xC1), a
3$:
    ld a, (hl+)
    ld (de), a
    dec e
    dec c
    jr nz, 3$
    ldh a, (0xC1)
    ld c, a
    ld a, e
    add a, c
    ld e, a
    inc d
    inc d
    inc d
4$:
    ld a, (hl+)
    or a, b
    xor a, #0x20
    ld (de), a
    dec e
    dec c
    jr nz, 4$
    dec d
    dec d
    dec d
    jr 2$
5$:
    pop de
    ld a, e
    add a, #32
    ld e, a
    jr nc, 6$
    inc d
6$:
    ldh a, (0xC0)
    dec a
    ldh (0xC0), a
    jr nz, 1$
    inc a
    ldh (_SVBK_REG + 0), a
    pop af
    ldh (__current_bank), a
    ld (#0x2000), a
    ret
  __endasm;
}

/* sparks, smoke, blood, rings: counts them down and draws them. m: 0 one piece, 1 two, 2 mirrored; 0x80 every other frame,
   0x40 rises, 0x20 another picture near the end, 0x10 flips about */
void fx_draw(void) __naked NONBANKED {
  __asm
    ld a, (_on)
    add a, a
    add a, a
    ld e, a
    ld d, #0xC0
    ld hl, #_fx
    ld b, #14
1$:
    ld a, (hl)
    or a
    jp z, 9$
    cp a, #8
    jp z, 9$
    push hl
    inc hl
    ld a, (_shx)
    cpl
    add a, #5
    add a, (hl)
    ldh (0xC6), a
    inc hl
    ld a, (_shy)
    cpl
    add a, #9
    add a, (hl)
    ldh (0xC7), a
    inc hl
    ld a, (hl)
    dec a
    ld (hl), a
    ld c, a
    jr nz, 2$
    pop hl
    push hl
    ld (hl), #0
    jp 8$
2$:
    inc hl
    inc hl
    inc hl
    inc hl
    ld a, (hl)
    ldh (0xC8), a
    bit 7, a
    jr z, 3$
    bit 0, c
    jp z, 8$
    bit 6, a
    jr z, 3$
    pop hl
    push hl
    inc hl
    inc hl
    dec (hl)
    inc hl
    inc hl
    inc hl
    inc hl
    inc hl
3$:
    dec hl
    dec hl
    bit 5, a
    jr z, 4$
    ld a, c
    cp a, #6
    jr nz, 4$
    ld a, (hl)
    add a, #4
    ld (hl), a
4$:
    ld a, (hl+)
    ldh (0xC4), a
    ld a, (hl)
    ldh (0xC5), a
    ldh a, (0xC6)
    cp a, #173
    jr nc, 8$
    ldh a, (0xC7)
    cp a, #161
    jr nc, 8$
    ld a, e
    cp a, #160
    jr nc, 8$
    ldh a, (0xC8)
    bit 4, a
    jr z, 5$
    bit 0, c
    jr z, 5$
    ldh a, (0xC5)
    xor a, #0x60
    ldh (0xC5), a
    ldh a, (0xC8)
5$:
    and a, #3
    ld c, a
    jr z, 6$
    ldh a, (0xC6)
    sub a, #4
    ldh (0xC6), a
6$:
    ldh a, (0xC7)
    ld (de), a
    inc e
    ldh a, (0xC6)
    ld (de), a
    inc e
    ldh a, (0xC4)
    ld (de), a
    inc e
    ldh a, (0xC5)
    ld (de), a
    inc e
    ld a, c
    or a
    jr z, 8$
    ld a, e
    cp a, #160
    jr nc, 8$
    ldh a, (0xC7)
    ld (de), a
    inc e
    ldh a, (0xC6)
    add a, #8
    ld (de), a
    inc e
    dec c
    jr nz, 7$
    ldh a, (0xC4)
    add a, #2
    ld (de), a
    inc e
    ldh a, (0xC5)
    ld (de), a
    inc e
    jr 8$
7$:
    ldh a, (0xC4)
    ld (de), a
    inc e
    ldh a, (0xC5)
    xor a, #0x20
    ld (de), a
    inc e
8$:
    pop hl
9$:
    ld a, l
    add a, #8
    ld l, a
    jr nc, 10$
    inc h
10$:
    dec b
    jp nz, 1$
    ld a, e
    srl a
    srl a
    ld (_on), a
    ret
  __endasm;
}

/* rain, ash, sparks: seven points that drift and come back in on the other side */
u8 wx_dx, wx_dy, wx_t, wx_a, wx_n; static u8 wpt[14] = { 10,20, 48,130, 90,60, 134,100, 160,30, 70,150, 120,8 };
void weather_draw(void) __naked NONBANKED {
  __asm
    ld a, (_on)
    add a, a
    add a, a
    ld e, a
    ld d, #0xC0
    ld a, (_wx_n)
    ld b, a
    ld hl, #_wpt
1$:
    ld a, (_wx_dx)
    add a, (hl)
    ld (hl+), a
    ld c, a
    ld a, (_wx_dy)
    add a, (hl)
    cp a, #168
    jr c, 3$
    cp a, #212
    jr c, 2$
    sub a, #88             ; above the top: in at the bottom
    jr 4$
2$:
    sub a, #168
4$:
    dec hl
    push af
    ld a, c
    add a, #61             ; somewhere else, so it never looks like a pattern
    ld c, a
    ld (hl+), a
    pop af
3$:
    ld (hl+), a
    ld (de), a
    ld a, c
    cp a, #168
    jr nc, 5$
    inc e
    ld (de), a
    inc e
    ld a, (_wx_t)
    ld (de), a
    inc e
    ld a, (_wx_a)
    ld (de), a
    inc e
5$:
    dec b
    jr nz, 1$
    ld a, e
    srl a
    srl a
    ld (_on), a
    ret
  __endasm;
}
