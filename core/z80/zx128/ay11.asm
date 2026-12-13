; Original 60 CENT register-stream width, 11 registers (0..10).
; HL=11 bytes in fixed RAM. A/B/C/D clobbered, HL advances 11.
; Use from an ISR which saves registers. Each write at 50Hz; the
; original game advances its compressed music rows every fourth tick.
grit128_ay11:
    ld d,0
    ld c,$fd
grit128_ay11_loop:
    ld b,$ff
    ld a,d
    out (c),a
    ld b,$bf
    ld a,(hl)
    out (c),a
    inc hl
    inc d
    ld a,d
    cp 11
    jr nz,grit128_ay11_loop
    ret
