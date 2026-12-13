; GRIT ZX 128K banking API. New implementation, no game assets.
; sjasmplus syntax. All code/state/ISR/stack must reside in fixed bank 2.
; Standard 128/+2 or +2A/+3 already in normal paging mode.
; DI is the caller's responsibility. Never set paging lock.
; A = ROM bit selection (bit 4); initialise both screens before first present.
grit128_init:
    and $10
    or $07
    jr grit128_write
; After render completes and a frame interrupt has occurred, call with DI.
; A/flags clobbered, BC preserved. C000 always maps the hidden screen.
grit128_present:
    ld a,(grit128_page)
    xor $0A
    jr grit128_write
; A = asset bank 0,1,3,4,6; carry on invalid. BC preserved.
; Temporary mapping; restore before rendering/presenting.
grit128_map_asset:
    cp 8
    jr nc,grit128_invalid
    cp 2
    jr z,grit128_invalid
    cp 5
    jr z,grit128_invalid
    cp 7
    jr z,grit128_invalid
    push bc
    ld b,a
    ld a,(grit128_page)
    and $18
    or b
    ld bc,$7FFD
    out (c),a
    pop bc
    or a
    ret
grit128_invalid:
    scf
    ret
grit128_restore_draw:
    ld a,(grit128_page)
grit128_write:
    ld (grit128_page),a
    push bc
    ld bc,$7FFD
    out (c),a
    pop bc
    ret
grit128_page: db $07
