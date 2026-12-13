; ENCOFREITOR screen RLE. HL=host-validated count/value stream;
; DE=destination with exact decoded capacity; 0 count terminates.
; HL/DE advance; A/B clobbered.
platform_unrle:
    ld a,(hl)
    inc hl
    or a
    ret z
    ld b,a
    ld a,(hl)
    inc hl
platform_unrle_run:
    ld (de),a
    inc de
    djnz platform_unrle_run
    jr platform_unrle
