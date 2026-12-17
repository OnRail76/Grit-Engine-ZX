; Experimental native AY sparse register writer (128K / +2 / +3).
; HL=validated (register,value) pairs in fixed RAM, A=count 0..14.
; Clobbers AF BC D HL. No paging/no interrupt toggles.
; Caller serialises access to AY and uses beeper/no-op backend on 48K.
; Caller emits register 13 explicitly when envelope needs retrigger.
grit_ay_write_pairs:
    or a
    ret z
    ld d,a
    ld c,253
grit_ay_write_pairs_loop:
    ld b,255
    ld a,(hl)
    out (c),a
    inc hl
    ld b,191
    ld a,(hl)
    out (c),a
    inc hl
    dec d
    jr nz,grit_ay_write_pairs_loop
    ret
