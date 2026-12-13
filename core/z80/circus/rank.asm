; Original Circus Tony V1.1, MIT. score=16-bit value; rank_table=5 sorted words.
rank_score:
        ld hl,rank_table
        ld b,5
rank_scan:
        ld e,(hl)
        inc hl
        ld d,(hl)
        dec hl
        push hl
        ld hl,(score)
        or a
        sbc hl,de
        pop hl
        jr nc,rank_insert
        inc hl
        inc hl
        djnz rank_scan
        ret
rank_insert:
        ld de,(score)
rank_shift:
        ld c,(hl)
        ld (hl),e
        inc hl
        ld a,(hl)
        ld (hl),d
        inc hl
        ld e,c
        ld d,a
        djnz rank_shift
        ret
