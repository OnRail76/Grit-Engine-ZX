; GRIT ZX experimental scanline operations (original implementation).
; Shared 48K and 128K, no paging, no DI/EI, no stack repurposing.
; All pointers and dimensions must be checked by caller; no overlap unless stated.
; Rightmost pointer HL, B=1..32, A=low incoming bits (1/2/4/8).
; Each shift is in-place; HL ends one byte before start, B=0.
; A/C/D/flags may be clobbered. Preserve IRQ policy externally.

grit_shift_left1:
    rra                     ; carry = incoming bit
grit_shift_left1_loop:
    rl (hl)
    dec hl
    djnz grit_shift_left1_loop
    ret

grit_shift_left2:
    and 3
    ld c,a
grit_shift_left2_loop:
    ld a,(hl)
    rlca
    rlca
    ld d,a
    and 252
    or c
    ld (hl),a
    ld a,d
    and 3
    ld c,a
    dec hl
    djnz grit_shift_left2_loop
    ret

grit_shift_left4:
    ; RLD exchanges nibbles, A low nibble carries across bytes.
grit_shift_left4_loop:
    rld
    dec hl
    djnz grit_shift_left4_loop
    ret

grit_shift_left8:
    ld c,a
grit_shift_left8_loop:
    ld a,(hl)
    ld (hl),c
    ld c,a
    dec hl
    djnz grit_shift_left8_loop
    ret

; Shared non-destructive present primitive:
; HL = packed source rows, IX = little-endian destination-address table,
; A = row count 1..192, each row exactly 28 bytes. BC, DE, HL, IX, A clobbered.
; Source & address table must not overlap destination or code/stack.
; Destination can be ULA $4000, 128K hidden $C000, or arbitrary buffer.
; Source rows can be contiguous dirty spans, not necessarily whole screen.
; Source advances 28*A; IX advances 2*A. BC=0. No interrupt changes.
grit_present28:
    ld e,(ix+0)
    ld d,(ix+1)
    inc ix
    inc ix
    ld bc,28
    rept 28
    ldi
    endr
    dec a
    jr nz,grit_present28
    ret

; Baseline with identical contract for benchmarking.
grit_present28_reference:
    ld e,(ix+0)
    ld d,(ix+1)
    inc ix
    inc ix
    ld bc,28
    ldir
    dec a
    jr nz,grit_present28_reference
    ret

; Two-stage masked span using separate source planes, rather than GRIT128's
; interleaved format. B = 1..32, HL = dest, DE = keep mask, IX = ink.
; Contract: keep & ink == 0; all planes disjoint. Clipping is caller's job.
grit_mask_planes:
    ld a,(de)
    and (hl)
    or (ix+0)
    ld (hl),a
    inc de
    inc ix
    inc hl
    djnz grit_mask_planes
    ret

; Repeatable 16-pixel-wide scrolling band (e.g. ground, water, stars).
; HL=big-endian two-byte rows, B=1..192. Rotate each row by one pixel.
; A/flags clobbered, HL advances 2*B. Caller draws band separately.
grit_rotate_pattern16:
    ld a,(hl)
    rlca
    inc hl
    rl (hl)
    dec hl
    rl (hl)
    inc hl
    inc hl
    djnz grit_rotate_pattern16
    ret
