; ENCOFREITOR-compatible terrain patch, new standalone implementation.
; HL=validated patch stream, DE=768-byte map base. 0xff terminator.
; Single: 80|hi,lo,tile. Run: hi,lo,tile,n-1. Input must be host-validated.
; HL advances past terminator; DE preserved; AF,BC destroyed.
platform_apply_patch:
    ld a,(hl)
    inc hl
    cp 0xff
    ret z
    ld b,a
    and 3
    ld c,(hl)
    inc hl
    push de
    push hl
    ld h,a
    ld l,c
    add hl,de
    ex de,hl
    pop hl
    ld a,(hl)
    inc hl
    bit 7,b
    jr nz,platform_single
    ld b,(hl)
    inc hl
    inc b
platform_run:
    ld (de),a
    inc de
    djnz platform_run
    jr platform_patch_next
platform_single:
    ld (de),a
platform_patch_next:
    pop de
    jr platform_apply_patch
