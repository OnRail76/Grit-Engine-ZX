; Original Circus Tony MIT. sd_cnt external byte (1..3); HL=3-byte stride
; sprite row data, DE=screen address at cell start, 8 pixel rows.
; Caller guarantees clipping and erases before changing background.
draw8:  ld a,(sd_cnt)
        cp 3
        jr nz,d8_p
        ld b,8
d8_l:   ld a,(de)
        xor (hl)
        ld (de),a
        inc hl
        inc e
        ld a,(de)
        xor (hl)
        ld (de),a
        inc hl
        inc e
        ld a,(de)
        xor (hl)
        ld (de),a
        inc hl
        dec e
        dec e
        inc d
        djnz d8_l
        ret
d8_p:   ld b,8
d8_pl:  push de
        ld a,(sd_cnt)
        ld c,a
d8_pc:  ld a,(de)
        xor (hl)
        ld (de),a
        inc hl
        inc e
        dec c
        jr nz,d8_pc
        ld a,(sd_cnt)
        ld c,a
        ld a,3
        sub c
        add a,l
        ld l,a
        jr nc,d8_pn
        inc h
d8_pn:  pop de
        inc d
        djnz d8_pl
        ret
