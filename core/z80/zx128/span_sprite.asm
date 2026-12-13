; 60 CENT compatible count/skip/AND-OR row decoder.
; Include shadow.asm and render.asm. Fixed bank 2; not reentrant.
; DE=record payload in FIXED RAM (after u16 length), B=height (1..192),
; C=origin byte (0..31), A=top y. Caller must ensure spans in bounds,
; all rows inside screen, sufficient scratch, and hidden page mapped.
; Clipping must be done before calling. No writes to visible screen.
grit128_draw_spans:
    ld (grit128_span_y),a
    ld a,b
    ld (grit128_span_left),a
    ld a,c
    ld (grit128_span_x),a
grit128_span_row:
    ld a,(de)
    inc de
    or a
    jr z,grit128_span_next
    ld (grit128_span_n),a
    ld a,(grit128_span_x)
    ld c,a
    ld a,(de)
    inc de
    add a,c
    ld c,a
    ld a,(grit128_span_y)
    ld b,a
    call grit128_bitmap_addr
    ld a,(grit128_span_n)
    ld b,a
    call grit128_mask_run
grit128_span_next:
    ld hl,grit128_span_y
    inc (hl)
    ld hl,grit128_span_left
    dec (hl)
    jr nz,grit128_span_row
    ret
grit128_span_y: db 0
grit128_span_left: db 0
grit128_span_x: db 0
grit128_span_n: db 0

; Copy only the bank7 asset tail, DB00..FFFF, into fixed bank2 scratch.
; HL=source, DE=dest, BC=length (nonzero), DI required.
; Caller bounds-checks all ranges; no screen bytes written.
grit128_copy_bank7_tail:
    push bc
    ld a,(grit128_page)
    and $18
    or 7
    ld bc,$7ffd
    out (c),a
    pop bc
    ldir
    jp grit128_restore_draw
