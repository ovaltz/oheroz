.include "hdr.asm"

.accu 16
.index 16
.16bit

.section ".vramcol_text" superfree

;---------------------------------------------------------------------------
; void dmaCopyVramCol(u8 *source, u16 address, u16 size);
; igual a dmaCopyVram, mas escreve de cima para baixo (uma coluna do mapa)
dmaCopyVramCol:
    php

    rep #$20
    lda 9,s
    sta.l   $2116           ; endereco na VRAM
    lda 11,s
    sta.l   $4305           ; numero de bytes
    lda 5,s
    sta.l   $4302           ; origem

    sep #$20
    lda #$81
    sta.l   $2115           ; incremento de 32 palavras = desce uma linha
    lda 7,s
    sta.l   $4304           ; banco da origem
    lda #1
    sta.l   $4300
    lda #$18
    sta.l   $4301

    lda #1
    sta.l   $420b

    lda #$80
    sta.l   $2115

    plp
    rtl

.ends
