; Native hidden-screen byte primitives. Caller clips coordinates and owns paging.
; B=y (0..191), C=byte column (0..31). HL=address at C000.
; A clobbered, BC preserved. ULA bitmap interleave.
grit128_bitmap_addr:
    ld a,b
    and $07
    or $C0
    ld h,a
    ld a,b
    and $C0
    rrca
    rrca
    rrca
    or h
    ld h,a
    ld a,b
    and $38
    rlca
    rlca
    or c
    ld l,a
    ret
; B=y (0..191), C=column. HL=attribute address at D800.
grit128_attr_addr:
    ld a,b
    and $C0
    rlca
    rlca
    ld h,a
    ld a,b
    and $38
    rlca
    rlca
    or c
    ld l,a
    ; high attribute offset = y >> 6 (0..2)
    ld a,h
    add a,$D8
    ld h,a
    ret
; DE=interleaved keep/ink source, HL=destination, B=count (1..32).
; One clipped horizontal run. Does not advance across ULA rows.
grit128_mask_run:
    ld a,(de)
    and (hl)
    inc de
    ex de,hl
    or (hl)
    inc hl
    ex de,hl
    ld (hl),a
    inc hl
    djnz grit128_mask_run
    ret
; DE=clean background bytes, HL=destination, BC=length (nonzero).
grit128_restore_run:
    ex de,hl
    ldir
    ex de,hl
    ret
