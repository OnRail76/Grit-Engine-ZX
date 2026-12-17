; GRIT ZX mirrored scanline ring (original generic implementation).
; 193 rows of 24 bytes (4608 visible + 24 guard), duplicated: 9264 bytes.
; Caller allocates writable contiguous disjoint buffers and validates parameters.
; Native routines don't page RAM, alter interrupts or repurpose SP.
; ISR must preserve used registers. For a hidden screen select bank externally.

; HL=head address within first half at 24-byte granularity, DE=ring base.
; Return HL=previous row (scroll down by one exposed top row).
; Clobbers BC, flags. DE preserved. Caller owns the corresponding mirror pointer.
grit_ring_prev24:
    or a
    sbc hl,de
    jr z,grit_ring_prev_wrap
    ld bc,0xffe8
    add hl,bc
    add hl,de
    ret
grit_ring_prev_wrap:
    ld hl,4608
    add hl,de
    ret

; HL=input row (24 bytes), DE=primary destination, IX=second destination.
; Mirrors a new background line; source and both destinations must be disjoint.
; BC,DE,HL clobbered, IX preserved. SP used only as normal balanced stack.
grit_ring_write24:
    push hl
    ld bc,24
    ldir
    pop hl
    push ix
    pop de
    ld bc,24
    ldir
    ret

; HL=start of contiguous packed 24-byte rows (e.g. mirrored window);
; IX=LE destination table, A=1..192 rows. BC,DE,HL,IX,A clobbered.
; Source nonoverlapping with target, table, code, stack.
; 48K visible screen 4000, 128K hidden screen C000, or other target.
grit_ring_present24:
    ld e,(ix+0)
    ld d,(ix+1)
    inc ix
    inc ix
    ld bc,24
    rept 24
    ldi
    endr
    dec a
    jr nz,grit_ring_present24
    ret

; Identical presentation with LDIR as benchmark reference.
grit_ring_present24_reference:
    ld e,(ix+0)
    ld d,(ix+1)
    inc ix
    inc ix
    ld bc,24
    ldir
    dec a
    jr nz,grit_ring_present24_reference
    ret

; Gather a scanline of 16px tiles: IX=LE pointers to two-byte tile row slices,
; DE=destination, A=1..12 tiles. HL,BC,IX,DE,A clobbered.
; Pointer table can be prepared once per incoming tile row, then advanced
; to the next tile scanline by caller. All pointers must remain mapped.
grit_tileline16:
    ld l,(ix+0)
    ld h,(ix+1)
    inc ix
    inc ix
    ldi
    ldi
    dec a
    jr nz,grit_tileline16
    ret

; Restore a clipped rectangular region from a clean background plane to
; compositing plane. HL=source, DE=target, C=width (1..24), A=height(1..192).
; Both plans packed stride 24; caller splits wrap and clips before calling.
; Source/dest disjoint. Clobbers AF BC DE HL.
grit_restore_rect24:
    push bc
    push af
    ld b,0
    ldir
    pop af
    pop bc
    dec a
    ret z
    push bc
    push af
    ld a,24
    sub c
    ld c,a
    ld b,0
    add hl,bc
    ex de,hl
    add hl,bc
    ex de,hl
    pop af
    pop bc
    jr grit_restore_rect24
