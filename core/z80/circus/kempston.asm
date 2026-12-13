; Original Circus Tony MIT. kdet is external byte; 1=interface suspected.
; High bits test is a heuristic, not conclusive detection on every machine.
kdetect:
        in a,(0x1F)
        and 0xE0
        ld a,0
        jr nz,kd_1
        inc a
kd_1:   ld b,a
        ld a,(kdet)
        cp b
        ret z
        ld a,b
        ld (kdet),a
        ret
