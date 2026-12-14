"""Mapas de level design do oHeroz (so LE gfx/*.bin; nao roda o build).
Saida: revisao/level/area_XX_nome.png + alcance.txt (simulacao do pulo, fisica copiada do main.c)."""
import os
import numpy as np
from PIL import Image, ImageDraw

G = r'C:\Users\Valter Kobayashi\Downloads\oHeroz\oheroz-claude-code\oheroz-snes\gfx'
OUT = os.path.dirname(os.path.abspath(__file__))
GROUND = 176
ARENA_X = 1536

AREAS = {1: ('', 'Cidade'), 2: ('_2', 'Escola rua'), 3: ('_2b', 'Escola patio'), 4: ('_2c', 'Escola corredor'),
         5: ('_2q', 'Escola quadra (arena 67)'), 6: ('_3', 'Praia calcadao'), 7: ('_3b', 'Praia areia'),
         8: ('_3q', 'Praia arena Bluey'), 9: ('_3l', 'Praia loja (secreta)'), 10: ('_4', 'Shopping corredor'),
         11: ('_4b', 'Shopping praca'), 12: ('_4q', 'Shopping atrio (arena Shin)'), 13: ('_4l', 'Shopping deposito (secreta)'),
         14: ('_5', 'Parque entrada'), 15: ('_5b', 'Parque trilha triciclo'), 16: ('_5q', 'Parque arena T-Rex'),
         17: ('_5l', 'Parque tenda (secreta)'), 18: ('_6', 'Minecraft superficie'), 19: ('_6b', 'Minecraft caverna'),
         20: ('_6q', 'Minecraft arena Skibidi'), 21: ('_6l', 'Minecraft mina (secreta)'), 22: ('_7', 'Espaco lua'),
         23: ('_7b', 'Espaco base'), 24: ('_7q', 'Espaco arena Sahur'), 25: ('_7l', 'Espaco NAO ENTRE (secreta)'),
         26: ('_8a', 'Matrix 67'), 27: ('_8b', 'Matrix Bluey'), 28: ('_8c', 'Matrix Shin'), 29: ('_8d', 'Matrix T-Rex'),
         30: ('_8e', 'Matrix Skibidi'), 31: ('_8s', 'Matrix sequestro'), 32: ('_8v', 'Matrix sala vazia')}
STAGE_OF = {1: 1}
for a in range(2, 6): STAGE_OF[a] = 2
for a in range(6, 10): STAGE_OF[a] = 3
for a in range(10, 14): STAGE_OF[a] = 4
for a in range(14, 18): STAGE_OF[a] = 5
for a in range(18, 22): STAGE_OF[a] = 6
for a in range(22, 26): STAGE_OF[a] = 7
for a in range(26, 33): STAGE_OF[a] = 8
ENAME = {1: ('minion', 'minion'), 2: ('minion', 'tartaruga'), 3: ('caranguejo', 'tubarao'), 4: ('bailarina', 'carrinho'),
         5: ('-', 'raptor'), 6: ('esqueleto', 'bomba/aranha'), 7: ('ET verde', 'disco'), 8: ('possuido', 'possuido grande')}
# main.c:1141-1154 (bola, coracao, letra) e defines de portas
FB = {1: 260, 2: 600, 6: 500, 10: 420, 14: 300, 18: 420, 22: 300}
HRT = {3: (300, GROUND - 156), 7: (1210, GROUND - 156), 11: (900, GROUND - 156), 14: (700, GROUND - 156), 18: (1500, GROUND - 156)}
LTR = {1: (1010, GROUND - 104, 'O'), 3: (1232, GROUND - 150, 'D'), 7: (944, GROUND - 112, 'A'), 11: (272, GROUND - 120, 'N'),
       15: (980, GROUND - 96, 'T'), 18: (688, GROUND - 150, 'Z')}
DOORS = {2: (898 - 16, 950 + 16, 'portao secreto'), 6: (360 + 24 - 16, 360 + 96 - 16, 'loja'), 10: (600 + 20 - 16, 600 + 76 - 16, 'Black Friday'),
         14: (1240 + 22 - 16, 1240 + 70 - 16, 'tenda'), 18: (1180 + 28 - 16, 1180 + 72 - 16, 'mina'), 23: (1180 + 16 - 16, 1180 + 72 - 16, 'NAO ENTRE')}
ROCKS = [432, 672, 912, 1104, 1296, 1488]
ARENAS = {5, 8, 12, 16, 20, 24, 26, 27, 28, 29, 30, 31, 32}
SECRET = {9, 13, 17, 21, 25}


def rd(name, dt=np.uint8):
    return np.fromfile(os.path.join(G, name + '.bin'), dt)


def pal(sfx):
    v = rd('bg_pal' + sfx, np.uint16)
    r = (v & 31) << 3; g = ((v >> 5) & 31) << 3; b = ((v >> 10) & 31) << 3
    return np.stack([r, g, b], 1).astype(np.uint8)


def tiles4(raw):
    n = len(raw) // 32
    t = raw[:n * 32].reshape(n, 32)
    out = np.zeros((n, 8, 8), np.uint8)
    for y in range(8):
        for p in range(4):
            byte = t[:, (p // 2) * 16 + y * 2 + (p & 1)]
            for x in range(8):
                out[:, y, x] |= ((byte >> (7 - x)) & 1) << p
    return out


def render(sfx, mapname=None, cols=224):
    T = tiles4(rd('bg1' + sfx))
    P = pal(sfx)
    m = rd(mapname or ('lvl_map' + sfx), np.uint16)
    th = 28
    tw = len(m) // th
    m = m.reshape(tw, th).T
    img = np.zeros((th * 8, tw * 8, 3), np.uint8)
    img[:] = (18, 16, 30)
    for ty in range(th):
        for tx in range(tw):
            w = int(m[ty, tx])
            ti = (w & 1023) - 32
            if ti <= 0 or ti >= len(T):
                continue
            t = T[ti]
            if w & 0x4000: t = t[:, ::-1]
            if w & 0x8000: t = t[::-1, :]
            p = (w >> 10) & 7
            c = P[p * 16 + t]
            msk = t > 0
            blk = img[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
            blk[msk] = c[msk]
    return img


def coll_of(sfx, name=None):
    return rd(name or ('coll' + sfx)).reshape(14, 128)


# --------------------------------------------------------------- fisica (main.c:1743-1832)
JUMP_V, GRAV, MAX_FALL, CUT = 124, 6, 112, 40
HB_L, HB_R, HB_T, FEET = 9, 22, 12, 48


def flags(c, x, y):
    if x < 0 or y < 0: return 0
    cx, cy = x >> 4, y >> 4
    if cy >= 14 or cx >= 128: return 1 if cy >= 14 else 0
    return int(c[cy, cx])


def step(c, px, py, vy, ground, dj, d, act, holdB=True, djok=False):
    """um quadro. px em px inteiros, py e vy em 1/16. act: 0 nada, 1 pula, 2 pulo duplo."""
    if act == 1 and ground:
        vy = -JUMP_V
    elif act == 2 and not ground and djok and not dj:
        vy = -JUMP_V + (JUMP_V >> 3); dj = 1
    if vy < -CUT and not holdB: vy = -CUT
    nx = px + 2 * d
    nx = max(0, min(nx, 1792 - 32))
    y = py >> 4
    if d > 0 and (flags(c, nx + HB_R, y + HB_T) | flags(c, nx + HB_R, y + 24) | flags(c, nx + HB_R, y + 36) | flags(c, nx + HB_R, y + 47)) & 1:
        nx = px
    if d < 0 and (flags(c, nx + HB_L, y + HB_T) | flags(c, nx + HB_L, y + 24) | flags(c, nx + HB_L, y + 36) | flags(c, nx + HB_L, y + 47)) & 1:
        nx = px
    vy = min(vy + GRAV, MAX_FALL)
    ny = py + vy
    if ny < 0:
        ny = 0
        if vy < 0: vy = 0
    y = ny >> 4
    g = 0
    if vy >= 0:
        fy = y + FEET
        top = (fy >> 4) << 4
        f = flags(c, nx + HB_L, fy) | flags(c, nx + HB_R, fy)
        if (f & 1) or ((f & 2) and ((py >> 4) + FEET <= top)):
            ny = (top - FEET) << 4; vy = 0; g = 1
    if g: dj = 0
    return nx, ny, vy, g, dj


def touches(px, py, b):
    x0, x1, y0, y1 = b
    return px + HB_L < x1 and px + HB_R > x0 and py + FEET > y0 and (py >> 0) + HB_T < y1


def reach(c, box, djok, x0, x1):
    """BFS: da para tocar a caixa (x0..x1 = janela de busca)? Devolve (sim, menor sequencia em quadros)."""
    start = []
    for px in range(x0, x1, 2):
        for row in range(14):
            fy = row * 16
            if (flags(c, px + HB_L, fy) | flags(c, px + HB_R, fy)) & 3:
                start.append((px, (fy - FEET) << 4, 0, 1, 0))
    seen = set(start)
    fr = list(start)
    for _ in range(400):
        nf = []
        for (px, py, vy, g, dj) in fr:
            if touches(px, py >> 4, box):
                return True
            acts = [0]
            if g: acts.append(1)
            elif djok and not dj: acts.append(2)
            for d in (-1, 0, 1):
                for a in acts:
                    s = step(c, px, py, vy, g, dj, d, a, True, djok)
                    if s[0] < x0 or s[0] > x1: continue
                    if s not in seen:
                        seen.add(s); nf.append(s)
        fr = nf
        if not fr: break
    return False


def jump_arc(djok):
    px, py, vy, g, dj = 0, (GROUND - FEET) << 4, 0, 1, 0
    c = np.zeros((14, 128), np.uint8); c[11:] = 1
    pts = []
    for t in range(80):
        a = 1 if t == 0 else (2 if (djok and t == 20) else 0)
        px, py, vy, g, dj = step(c, px, py, vy, g, dj, 1, a, True, djok)
        pts.append((px, (py >> 4) + FEET))
        if g and t > 2: break
    return pts


# --------------------------------------------------------------- desenho
COL = {'en0': (255, 70, 70), 'en1': (255, 150, 40), 'ltr': (255, 230, 40), 'hrt': (255, 80, 200), 'ball': (255, 255, 255),
       'chest': (80, 220, 255), 'door': (80, 255, 120), 'cp': (120, 255, 255), 'plat': (90, 200, 255), 'water': (40, 120, 255),
       'lava': (255, 90, 0), 'belt': (200, 200, 60), 'arena': (255, 40, 40)}


def draw_area(a, img, c, ens):
    stage = STAGE_OF[a]
    H, W = img.shape[:2]
    base = Image.fromarray((img * 0.75).astype(np.uint8)).convert('RGBA')
    ov = Image.new('RGBA', base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for r in range(14):
        for cx in range(128):
            v = int(c[r, cx]); x, y = cx * 16, r * 16
            if v == 2:
                d.rectangle([x, y, x + 15, y + 3], fill=COL['plat'] + (230,))
            elif v == 1 and r < 11:
                d.rectangle([x, y, x + 15, y + 15], fill=(160, 160, 160, 120))
            if v & 4 and v != 1 and v & 1 and v not in (9,):
                d.rectangle([x, y, x + 15, y + 6], fill=COL['water'] + (200,))
            if v == 9:
                d.rectangle([x, y, x + 15, y + 6], fill=COL['lava'] + (220,))
            if v == 17:
                d.rectangle([x, y, x + 15, y + 6], fill=COL['belt'] + (220,))
                d.text((x + 3, y - 1), '>', fill=(0, 0, 0, 255))
    # referencia de pulo: simples (laranja) e duplo (rosa) a partir do chao, a cada 256 px
    for djok, colr in ((False, (255, 160, 40, 255)), (True, (255, 90, 220, 255))):
        arc = jump_arc(djok)
        for x0 in range(64, W, 512):
            pts = [(x0 + p[0], p[1]) for p in arc]
            d.line(pts, fill=colr, width=1)
    for yy, lab, colr in ((GROUND - 76, 'pulo simples 76px', (255, 160, 40, 160)), (GROUND - 128, 'pulo duplo ~128px (teto da tela: pes >= 48)', (255, 90, 220, 160))):
        d.line([(0, yy), (W, yy)], fill=colr, width=1)
        d.text((4, yy - 11), lab, fill=colr)
    # inimigos
    for (x, y, lo, hi, k) in ens:
        if x >= 4000: continue
        big = k and stage >= 3
        h = 64 if big else 32
        w = 64 if big else 32
        yy = GROUND - h
        if stage == 7 and big: yy = 60
        cl = COL['en1'] if k else COL['en0']
        d.line([(lo, GROUND + 6), (hi + w, GROUND + 6)], fill=cl + (255,), width=2)
        d.rectangle([x, yy, x + w, GROUND], outline=cl + (255,), width=2)
        d.text((x + 2, yy + 2), ENAME[stage][k][:9], fill=(255, 255, 255, 255))
    if a in FB:
        x = FB[a]; d.ellipse([x, GROUND - 16, x + 16, GROUND], outline=COL['ball'] + (255,), width=2); d.text((x - 4, GROUND - 28), 'bola', fill=(255, 255, 255, 255))
    if a in LTR:
        x, y, ch = LTR[a]; d.rectangle([x, y, x + 16, y + 16], outline=COL['ltr'] + (255,), width=3); d.text((x + 5, y + 3), ch, fill=COL['ltr'] + (255,))
        d.text((x + 20, y), 'LETRA', fill=COL['ltr'] + (255,))
    if a in HRT:
        x, y = HRT[a]; d.rectangle([x, y, x + 16, y + 16], outline=COL['hrt'] + (255,), width=3); d.text((x + 20, y), 'CORACAO', fill=COL['hrt'] + (255,))
    if a in DOORS:
        x0, x1, lab = DOORS[a]; d.rectangle([x0, GROUND - 60, x1 + 32, GROUND], outline=COL['door'] + (255,), width=2)
        d.text((x0, GROUND - 72), 'PORTA ' + lab + ' (cima)', fill=COL['door'] + (255,))
    if stage <= 2 or (stage == 8 and a == 26):
        if a not in ARENAS:
            d.rectangle([760, GROUND - 48, 792, GROUND], outline=COL['cp'] + (255,), width=2); d.text((744, GROUND - 60), 'TOTEM', fill=COL['cp'] + (255,))
    if a in SECRET or a == 2:
        cx = 176 if a == 2 else ARENA_X + 176
        if a == 25: d.text((cx - 20, 130), 'porta-retrato', fill=COL['chest'] + (255,))
        d.rectangle([cx, 144, cx + 32, 176], outline=COL['chest'] + (255,), width=2)
        d.text((cx, 132), 'BAU' if a != 2 else 'BAU (dentro da sala)', fill=COL['chest'] + (255,))
    if a == 15:
        for x in ROCKS: d.rectangle([x, GROUND - 28, x + 26, GROUND], outline=(220, 220, 220, 255), width=2); d.text((x, GROUND - 40), 'pedra', fill=(255, 255, 255, 255))
        d.text((10, 30), 'ROLAGEM AUTOMATICA 2px/quadro (25,6 s); raptors por tras; pterodatilos jogam pedra', fill=(255, 255, 255, 255))
    if a == 14 or a == 29:
        d.text((10, 30), 'pterodatilos passam pelo alto (y=52) e soltam pedra', fill=(255, 255, 255, 255))
    if a in ARENAS or (a not in SECRET and stage == 1):
        d.line([(ARENA_X, 0), (ARENA_X, H)], fill=COL['arena'] + (255,), width=2)
        d.text((ARENA_X + 4, 4), 'ARENA (trava camera; chefe em x>=%d)' % (ARENA_X + 110), fill=COL['arena'] + (255,))
    elif a in SECRET:
        d.text((ARENA_X + 4, 4), 'SALA SECRETA (1 tela)', fill=COL['chest'] + (255,))
    else:
        d.line([(1792 - 52 + 16, 0), (1792 - 52 + 16, H)], fill=(255, 255, 255, 200), width=1)
        d.text((1792 - 150, 4), 'saida -> proxima area', fill=(255, 255, 255, 255))
    for x in range(0, W, 256):
        d.line([(x, H - 6), (x, H)], fill=(255, 255, 255, 255)); d.text((x + 2, H - 14), str(x), fill=(255, 255, 255, 255))
    out = Image.alpha_composite(base, ov).convert('RGB')
    # 2 faixas de 896 px, uma embaixo da outra (fica legivel)
    W2 = 896
    sheet = Image.new('RGB', (W2, H * 2 + 40), (10, 10, 16))
    sheet.paste(out.crop((0, 0, W2, H)), (0, 20))
    sheet.paste(out.crop((W2, 0, 1792, H)), (0, H + 40))
    dd = ImageDraw.Draw(sheet)
    dd.text((4, 4), 'area %d - %s   (x 0-895)' % (a, AREAS[a][1]), fill=(255, 255, 255))
    dd.text((4, H + 24), '(x 896-1791)   legenda: vermelho=inimigo comum, laranja=inimigo tipo 1, azul claro=plataforma, azul=agua, laranja forte=lava/campo, amarelo=esteira/letra, rosa=coracao, verde=porta, ciano=totem/bau', fill=(200, 200, 200))
    return sheet


def enemies(sfx):
    e = rd('enemies' + sfx, np.uint16).reshape(-1, 4)
    return [(int(x), int(y), int(lo), int(hi) & 0x7FFF, int(hi) >> 15) for x, y, lo, hi in e]


def main():
    rep = []
    for a, (sfx, nm) in AREAS.items():
        img = render(sfx)
        c = coll_of(sfx)
        ens = enemies(sfx)
        sh = draw_area(a, img, c, ens)
        fn = 'area_%02d_%s.png' % (a, nm.split(' ')[0].lower() + '_' + '_'.join(nm.split(' ')[1:2]).lower().replace('(', ''))
        sh.save(os.path.join(OUT, fn))
        for key, tab in (('coracao', HRT), ('letra', LTR)):
            if a in tab:
                x, y = tab[a][0], tab[a][1]
                box = (x, x + 16, y, y + 16)
                s1 = reach(c, box, False, max(0, x - 220), min(1760, x + 220))
                s2 = reach(c, box, True, max(0, x - 220), min(1760, x + 220))
                rep.append('area %2d %-22s %-8s x=%4d y=%3d  pulo simples: %-3s  pulo duplo: %s' % (a, nm, key, x, y, 'SIM' if s1 else 'nao', 'SIM' if s2 else 'nao'))
    # sala secreta da Escola
    img = render('_2', 'room_map_2')
    sh = draw_area(2, np.pad(img, ((0, 0), (0, 1792 - img.shape[1]), (0, 0))), coll_of('', 'room_coll_2'), [])
    sh.crop((0, 0, 300, 264)).save(os.path.join(OUT, 'area_02s_escola_sala_secreta.png'))
    for djok in (False, True):
        arc = jump_arc(djok)
        top = min(p[1] for p in arc)
        rep.append('arco %s: pes sobem de 176 ate %d (%.0f px), %d quadros no ar, %d px de distancia andando' % (
            'duplo (2o pulo no quadro 20)' if djok else 'simples', top, 176 - top, len(arc), arc[-1][0]))
    open(os.path.join(OUT, 'alcance.txt'), 'w', encoding='utf-8').write('\n'.join(rep) + '\n')
    print('\n'.join(rep))


if __name__ == '__main__':
    main()
