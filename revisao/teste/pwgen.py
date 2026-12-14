"""gera codigo de save (mesma conta do pw_make do main.c)"""
def code(beaten, abil, letters, hearts, fin_done=0, fin_unl=0):
    w0 = (beaten & 0x3F) | ((abil & 0x1F) << 6) | ((letters & 0x1F) << 11)
    lo = ((letters >> 5) & 1) | ((hearts & 0x1F) << 1)
    chk = (((w0 * 13) & 0xFFFF) + lo * 7 + 0x2B) & 0xFF
    w1 = lo | ((fin_done & 1) << 6) | ((fin_unl & 1) << 7) | (chk << 8)
    w0 ^= 0x9E37; w1 ^= 0x5B3C
    n = (w1 << 16) | w0
    return '%010d' % n
if __name__ == '__main__':
    print(code(0x3F, 0x07, 0x0B, 0x07))
    print(code(0x3F, 0x1F, 0x3F, 0x1F, 1, 1))
