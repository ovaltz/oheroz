from snesdec import *
import glob
OD = os.path.join(OUT, 'cenarios'); os.makedirs(OD, exist_ok=True)
def tiles(name):
    b = rd(name); return [dec_tile(b[i*32:(i+1)*32]) for i in range(len(b)//32)]
def pals(name):
    b = rd(name); return [pal555(b, k*32) for k in range(len(b)//32)]
def render(entries, tl, off, P, th, tw, colmajor):
    img = np.zeros((th*8, tw*8, 4), np.uint8)
    for r in range(th):
        for c in range(tw):
            v = entries[c*th + r] if colmajor else entries[r*tw + c]
            t = (v & 0x3FF) - off; p = (v >> 10) & 7
            if t < 0 or t >= len(tl): continue
            a = tl[t]
            if v & 0x4000: a = a[:, ::-1]
            if v & 0x8000: a = a[::-1]
            pl = P[p] if p < len(P) else P[0]
            blk = np.zeros((8, 8, 4), np.uint8)
            for i in range(1, 16):
                m = a == i
                if m.any(): blk[m, :3] = pl[i]; blk[m, 3] = 255
            img[r*8:r*8+8, c*8:c*8+8] = blk
    return Image.fromarray(img, 'RGBA')
info = []
for f in sorted(glob.glob(os.path.join(GFX, 'lvl_map*.bin'))):
    sfx = os.path.basename(f)[7:-4]
    P = pals('bg_pal' + sfx)
    lm = rd('lvl_map' + sfx); lm = [lm[i] | (lm[i+1] << 8) for i in range(0, len(lm), 2)]
    l1 = tiles('bg1' + sfx); l2 = tiles('bg2' + sfx)
    sm = rd('sky_map' + sfx); sm = [sm[i] | (sm[i+1] << 8) for i in range(0, len(sm), 2)]
    n = len(l2); addr = 0x7000 - n*16; base = addr & ~0xFFF; ofs = (addr - base)//16
    sky = render(sm, l2, ofs, P, 32, 32, False).crop((0, 0, 256, 224))
    lvl = render(lm, l1, 32, P, 28, 224, True)
    # cena completa: BG2 em parallax por camera (aprox. a cada 256 px) atras do BG1
    full = Image.new('RGBA', (1792, 224), (0, 0, 0, 255))
    for cx in range(0, 1792, 8):
        cam = min(max(cx - 128, 0), 1536)
        bx = (cam * 9) >> 7
        col = (cx - cam + bx) % 256
        full.paste(sky.crop((col, 0, col + 8, 224)), (cx, 0))
    full.alpha_composite(lvl)
    full.convert('RGB').save(os.path.join(OD, 'fase%s_completa.png' % sfx))
    # emenda: imagem do fundo repetida 2x com a linha da emenda
    two = Image.new('RGB', (512 + 40, 224 * 2 + 60), (30, 30, 36))
    d = ImageDraw.Draw(two)
    t2 = Image.new('RGBA', (512, 224)); t2.paste(sky, (0, 0)); t2.paste(sky, (256, 0))
    bgc = Image.new('RGBA', (512, 224), (0, 0, 0, 255)); bgc.alpha_composite(t2)
    two.paste(bgc.convert('RGB'), (20, 20))
    d.line([20 + 256, 14, 20 + 256, 20 + 224 + 4], fill=(255, 0, 255), width=1)
    d.text((20, 4), 'BG2 %s: fundo (256 px) repetido; magenta = emenda (fim -> comeco)' % sfx, fill=(255, 255, 255))
    # tela no fim da fase (bg2_x max = 108)
    bx = (1536 * 9) >> 7
    scr = Image.new('RGBA', (256, 224), (0, 0, 0, 255))
    s2 = Image.new('RGBA', (256, 224)); s2.paste(t2.crop((bx, 0, bx + 256, 224)), (0, 0)); scr.alpha_composite(s2)
    scr2 = scr.copy(); scr2.alpha_composite(lvl.crop((1536, 0, 1792, 224)))
    two.paste(scr.convert('RGB').resize((256, 224)), (20, 260))
    two.paste(scr2.convert('RGB'), (20 + 266, 260))
    d.line([20 + 256 - bx, 254, 20 + 256 - bx, 260 + 224], fill=(255, 0, 255))
    d.line([286 + 256 - bx, 254, 286 + 256 - bx, 260 + 224], fill=(255, 0, 255))
    d.text((20, 246), 'tela no fim da area (bg2_x=%d): so BG2 | BG2+BG1' % bx, fill=(255, 255, 255))
    two.resize((two.width * 2, two.height * 2), Image.NEAREST).save(os.path.join(OD, 'emenda_bg2%s.png' % sfx))
    # metrica: diferenca de cor na emenda (coluna 255 x coluna 0) vs. media entre colunas vizinhas
    a = np.array(bgc.convert('RGB')).astype(np.float32)[:, :256]
    seam = np.abs(a[:, 255] - a[:, 0]).sum(axis=1).mean()
    inner = np.mean([np.abs(a[:, x] - a[:, x + 1]).sum(axis=1).mean() for x in range(255)])
    opaque = (np.array(sky)[:, :, 3] > 0).mean()
    info.append((sfx or '1', len(l1), len(l2), round(seam, 1), round(inner, 1), round(opaque, 2)))
    print(info[-1])
