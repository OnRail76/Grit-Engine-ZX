; Stable ascending sort of byte depth keys with parallel actor IDs.
; HL=depth array, DE=ID array, B=number (0..255).
; In-place bubble sort; intended for small actor lists. No self-modifying code.
; Destroys AF,BC,DE,HL; preserves IX/IY.
grit128_sort_depth:
    ld a,b
    cp 2
    ret c
    dec b
grit128_sort_outer:
    push bc
    push hl
    push de
grit128_sort_inner:
    ld a,(hl)
    inc hl
    cp (hl)
    jr c,grit128_sort_next
    jr z,grit128_sort_next
    ld c,(hl)
    ld (hl),a
    dec hl
    ld (hl),c
    inc hl
    ld a,(de)
    ld c,a
    inc de
    ld a,(de)
    push af
    ld a,c
    ld (de),a
    dec de
    pop af
    ld (de),a
grit128_sort_next:
    inc de
    djnz grit128_sort_inner
    pop de
    pop hl
    pop bc
    djnz grit128_sort_outer
    ret
