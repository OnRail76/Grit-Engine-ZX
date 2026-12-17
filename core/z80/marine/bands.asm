; GRIT ZX original cell-band primitives, 48K/128K.
; The destination band contains eight 32-byte pixel rows, then 32 attributes.
; IX points to row 4 at the selected column, IY to the attribute.
; Source, code, stack and target must not alias. No paging or IRQ changes.

; HL = contiguous 8 bitmap bytes + attribute; IX/IY destination.
; Clobber AF HL; IX/IY unchanged.
grit_band_copy_cell:
    ld a,(hl)
    ld (ix-128),a
    inc hl
    ld a,(hl)
    ld (ix-96),a
    inc hl
    ld a,(hl)
    ld (ix-64),a
    inc hl
    ld a,(hl)
    ld (ix-32),a
    inc hl
    ld a,(hl)
    ld (ix+0),a
    inc hl
    ld a,(hl)
    ld (ix+32),a
    inc hl
    ld a,(hl)
    ld (ix+64),a
    inc hl
    ld a,(hl)
    ld (ix+96),a
    inc hl
    ld a,(hl)
    ld (iy+0),a
    ret

; HL = left/base 8 bytes, DE = overlay 8 bytes.
; C = overlay selection bits (1 chooses DE), B = resolved colour attribute.
; IX/IY destination as above. Clobber AF HL DE; BC IX IY unchanged.
grit_band_mix_cell:
    ld a,(de)
    xor (hl)
    and c
    xor (hl)
    ld (ix-128),a
    inc de
    inc hl
    ld a,(de)
    xor (hl)
    and c
    xor (hl)
    ld (ix-96),a
    inc de
    inc hl
    ld a,(de)
    xor (hl)
    and c
    xor (hl)
    ld (ix-64),a
    inc de
    inc hl
    ld a,(de)
    xor (hl)
    and c
    xor (hl)
    ld (ix-32),a
    inc de
    inc hl
    ld a,(de)
    xor (hl)
    and c
    xor (hl)
    ld (ix+0),a
    inc de
    inc hl
    ld a,(de)
    xor (hl)
    and c
    xor (hl)
    ld (ix+32),a
    inc de
    inc hl
    ld a,(de)
    xor (hl)
    and c
    xor (hl)
    ld (ix+64),a
    inc de
    inc hl
    ld a,(de)
    xor (hl)
    and c
    xor (hl)
    ld (ix+96),a
    ld (iy+0),b
    ret

; HL=one or more contiguous 288 B bands; IX=9 LE addresses per band.
; A=band count 1..24. Address table can target arbitrary distinct bands.
; BC DE HL IX AF clobbered. Ordinary stack, no SMC, not a screen flip.
grit_band_present:
    push af
    ld a,9
grit_band_present_row:
    ld e,(ix+0)
    ld d,(ix+1)
    inc ix
    inc ix
    ld bc,32
    rept 32
    ldi
    endr
    dec a
    jr nz,grit_band_present_row
    pop af
    dec a
    jr nz,grit_band_present
    ret

; HL=packed 4 heights, high nibble first, each 0..8 (caller validated).
; A=local x 0..15, returns A=height; HL may advance 1 byte; flags clobbered.
grit_ground_height4:
    bit 3,a
    jr z,grit_ground_first
    inc hl
grit_ground_first:
    bit 2,a
    ld a,(hl)
    jr nz,grit_ground_low
    rrca
    rrca
    rrca
    rrca
grit_ground_low:
    and 15
    ret

; Benchmark baseline, same ABI as grit_band_present.
grit_band_present_reference:
    push af
    ld a,9
grit_band_present_reference_row:
    ld e,(ix+0)
    ld d,(ix+1)
    inc ix
    inc ix
    ld bc,32
    ldir
    dec a
    jr nz,grit_band_present_reference_row
    pop af
    dec a
    jr nz,grit_band_present_reference
    ret

; HL = fresh column, DE = physical column at old ring origin.
; B = number of rows 1..255; C = physical stride 1..255.
; Caller updates logical head modulo stride; renderer must handle wrap.
; Clobber AF B HL DE, C preserved. No movement of existing cells.
grit_column_write:
    ld a,(hl)
    ld (de),a
    inc hl
    ld a,e
    add a,c
    ld e,a
    jr nc,grit_column_no_carry
    inc d
grit_column_no_carry:
    djnz grit_column_write
    ret
