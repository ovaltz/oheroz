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

.section ".hdmaset_text" superfree

;---------------------------------------------------------------------------
; void hdmaSet(u8 *table, u16 ch, u16 param);
; prepara o canal ch de HDMA (nao liga: isso e o REG_HDMAEN).
; param = (registro do PPU << 8) | modo  (ex.: 0x2601 = janela WH0/WH1, modo 1)
; A tabela pode estar na ROM ou na RAM (o banco vem do ponteiro).
hdmaSet:
    php

    rep #$30
    lda 9,s                 ; canal
    asl a
    asl a
    asl a
    asl a
    tax
    lda 11,s
    sta.l   $004300,x       ; modo ($43x0) e registro de destino ($43x1)
    lda 5,s
    sta.l   $004302,x       ; endereco da tabela
    sep #$20
    lda 7,s
    sta.l   $004304,x       ; banco da tabela

    plp
    rtl

.ends

.section ".ramcopy_text" superfree

;---------------------------------------------------------------------------
; void dmaCopyRam(u8 *source, u8 *dest, u16 size, u16 fill);
; copia da ROM (ou RAM) para a WRAM por DMA (porta $2180). dest tem que estar em $7E/$7F.
; fill = 1: repete o mesmo byte da origem (enche a memoria com ele).
dmaCopyRam:
    php

    rep #$20
    lda 9,s
    sta.l   $2181           ; destino (16 bits de baixo)
    lda 13,s
    sta.l   $4305           ; numero de bytes
    lda 5,s
    sta.l   $4302           ; origem

    sep #$20
    lda 11,s
    and #$01
    sta.l   $2183           ; $7E ou $7F
    lda 7,s
    sta.l   $4304           ; banco da origem
    lda 15,s
    and #$01
    asl a
    asl a
    asl a
    sta.l   $4300           ; modo 0 (1 byte); bit 3 = origem fixa
    lda #$80
    sta.l   $4301           ; B-bus $2180 = WMDATA

    lda #1
    sta.l   $420b

    plp
    rtl

.ends
