; Original Circus Tony V1.1, MIT. NFRAMES=1..255; spr_data=48 bytes/frame
; (16 rows of 3 bytes, last byte zero), SPR_RAM=384*NFRAMES writable bytes.
; All ranges must be disjoint; no bounds checks.
init_sprites:
        ld hl,spr_data
        ld de,SPR_RAM
        ld a,NFRAMES
isp_f:  push af
        ld bc,48
        ldir
        ld b,7
isp_v:  push bc
        push hl
        ld h,d
        ld l,e
        ld bc,-48
        add hl,bc
        ld b,16
isp_r:  ld a,(hl)
        srl a
        ld (de),a
        inc hl
        inc de
        ld a,(hl)
        rra
        ld (de),a
        inc hl
        inc de
        ld a,(hl)
        rra
        ld (de),a
        inc hl
        inc de
        djnz isp_r
        pop hl
        pop bc
        djnz isp_v
        pop af
        dec a
        jr nz,isp_f
        ret
