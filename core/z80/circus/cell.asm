; Original Circus Tony V1.1, MIT, Tony C. Ware; see LICENSE.
; B=cell row 0..23, C=column 0..31; caller validates coordinates.
cell_addr:
        ld a,b
        and 0x18
        or 0x40
        ld d,a
        ld a,b
        rrca
        rrca
        rrca
        and 0xE0
        or c
        ld e,a
        ret

attr_addr:
        ld a,b
        rrca
        rrca
        rrca
        ld l,a
        and 3
        or 0x58
        ld h,a
        ld a,l
        and 0xE0
        or c
        ld l,a
        ret

; B=fila C=col HL=tile A=atributo (conserva BC; HL avanza 8)
draw_cell:
        push hl
        push af
        call attr_addr
        pop af
        ld (hl),a
        call cell_addr
        pop hl
        push bc
        ld b,8
dc_l:   ld a,(hl)
        ld (de),a
        inc hl
        inc d
        djnz dc_l
        pop bc
        ret
