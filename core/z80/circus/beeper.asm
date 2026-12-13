; Original Circus Tony MIT. fx_ptr (word), bordr and tn_o (bytes) external.
; Table: delay, half-period count words; 0=rest, 0xffff=end. Nonzero counts.
; CPU busy during a tone; caller must budget duration per logic update.
queue_fx:
        ld (fx_ptr),hl
        ret

; One short entry per game tick. No HALT or long wait in gameplay audio.
sfx_tick:
        ld hl,(fx_ptr)
        ld a,h
        or l
        ret z
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld (fx_ptr),hl
        ld a,d
        and e
        cp 0xFF
        jr z,fx_end
        ld a,d
        or e
        ret z
        ex de,hl
        ld d,b
        ld e,c
        jp tone
fx_end: ld hl,0
        ld (fx_ptr),hl
        ret

tone:   ld a,(bordr)
        ld (tn_o),a
tn_l:   ld a,(tn_o)
        xor 0x10
        ld (tn_o),a
        out (0xFE),a
        ld b,h
        ld c,l
tn_d:   dec bc
        ld a,b
        or c
        jr nz,tn_d
        dec de
        ld a,d
        or e
        jr nz,tn_l
        ld a,(bordr)
        out (0xFE),a
        ret
