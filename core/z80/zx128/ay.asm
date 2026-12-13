; A=AY register 0..13, E=value. BC/A clobbered.
; Caller serialises access with ISR and music player.
grit128_ay_write:
    ld bc,$FFFD
    out (c),a
    ld bc,$BFFD
    out (c),e
    ret
