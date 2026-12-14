;************************************************
; snesmod soundbank data                        *
; total size:     120472 bytes                  *
;************************************************

.include "hdr.asm"

.BANK 16
.SECTION "SOUNDBANK0" ; need dedicated bank(s)

SOUNDBANK__0:
.incbin "res/soundbank.bnk" read $8000
.ENDS

.BANK 17
.SECTION "SOUNDBANK1" ; need dedicated bank(s)

SOUNDBANK__1:
.incbin "res/soundbank.bnk" skip $8000 read $8000
.ENDS

.BANK 18
.SECTION "SOUNDBANK2" ; need dedicated bank(s)

SOUNDBANK__2:
.incbin "res/soundbank.bnk" skip $10000 read $8000
.ENDS

.BANK 19
.SECTION "SOUNDBANK3" ; need dedicated bank(s)

SOUNDBANK__3:
.incbin "res/soundbank.bnk" skip $18000
.ENDS

