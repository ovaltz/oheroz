"""Caixa de dialogo da cena final da fase 1: fonte proporcional com minusculas e acentos,
paginas pre-desenhadas em tiles 2bpp (BG3), retratos 48x48 e quadros de pose."""
import numpy as np
from PIL import Image

# ---------------------------------------------------------------- fonte
# celula de 10 linhas: 0 acento de maiuscula, 1-7 maiusculas (base na linha 7),
# 3-7 minusculas, 1-2 acento de minuscula, 8-9 descendentes.
# cada glifo: (linha inicial, [linhas])
G = {}


def g(ch, top, rows):
    G[ch] = (top, rows.split())


CAPS = {
    'A': ".###. #...# #...# ##### #...# #...# #...#",
    'B': "####. #...# #...# ####. #...# #...# ####.",
    'C': ".###. #...# #.... #.... #.... #...# .###.",
    'D': "####. #...# #...# #...# #...# #...# ####.",
    'E': "##### #.... #.... ####. #.... #.... #####",
    'F': "##### #.... #.... ####. #.... #.... #....",
    'G': ".###. #...# #.... #.### #...# #...# .###.",
    'H': "#...# #...# #...# ##### #...# #...# #...#",
    'I': "### .#. .#. .#. .#. .#. ###",
    'J': "..### ...#. ...#. ...#. ...#. #..#. .##..",
    'K': "#...# #..#. #.#.. ##... #.#.. #..#. #...#",
    'L': "#... #... #... #... #... #... ####",
    'M': "#...# ##.## #.#.# #.#.# #...# #...# #...#",
    'N': "#...# ##..# #.#.# #..## #...# #...# #...#",
    'O': ".###. #...# #...# #...# #...# #...# .###.",
    'P': "####. #...# #...# ####. #.... #.... #....",
    'Q': ".###. #...# #...# #...# #.#.# #..#. .##.#",
    'R': "####. #...# #...# ####. #.#.. #..#. #...#",
    'S': ".#### #.... #.... .###. ....# ....# ####.",
    'T': "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    'U': "#...# #...# #...# #...# #...# #...# .###.",
    'V': "#...# #...# #...# #...# #...# .#.#. ..#..",
    'W': "#...# #...# #...# #.#.# #.#.# ##.## #...#",
    'X': "#...# #...# .#.#. ..#.. .#.#. #...# #...#",
    'Y': "#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..",
    'Z': "##### ....# ...#. ..#.. .#... #.... #####",
}
for k, v in CAPS.items():
    g(k, 1, v)

g('a', 3, ".##. ...# .### #..# .###")
g('b', 1, "#... #... ###. #..# #..# #..# ###.")
g('c', 3, ".### #... #... #... .###")
g('d', 1, "...# ...# .### #..# #..# #..# .###")
g('e', 3, ".##. #..# #### #... .###")
g('f', 1, ".## #.. ### #.. #.. #.. #..")
g('g', 3, ".### #..# #..# #..# .### ...# .##.")
g('h', 1, "#... #... ###. #..# #..# #..# #..#")
g('i', 1, "# . # # # # #")
g('j', 1, ".# .. .# .# .# .# .# .# #.")
g('k', 1, "#... #... #..# #.#. ##.. #.#. #..#")
g('l', 1, "#. #. #. #. #. #. .#")
g('m', 3, "####. #.#.# #.#.# #.#.# #.#.#")
g('n', 3, "###. #..# #..# #..# #..#")
g('o', 3, ".##. #..# #..# #..# .##.")
g('p', 3, "###. #..# #..# #..# ###. #... #...")
g('q', 3, ".### #..# #..# #..# .### ...# ...#")
g('r', 3, "#.## ##.. #... #... #...")
g('s', 3, ".### #... .##. ...# ###.")
g('t', 1, ".#. .#. ### .#. .#. .#. ..#")
g('u', 3, "#..# #..# #..# #..# .###")
g('v', 3, "#...# #...# .#.#. .#.#. ..#..")
g('w', 3, "#...# #...# #.#.# #.#.# .#.#.")
g('x', 3, "#..# #..# .##. #..# #..#")
g('y', 3, "#..# #..# #..# #..# .### ...# .##.")
g('z', 3, "#### ..#. .#.. #... ####")
g('.', 7, "#")
g(',', 7, ".# #.")
g('!', 1, "# # # # # . #")
g('?', 1, ".##. #..# ...# ..#. .#.. .... .#..")
g(':', 3, "# . . . #")
g('-', 4, "###")
for ch, rows in {
    '0': ".##. #..# #.## ##.# #..# #..# .##.", '1': ".#. ##. .#. .#. .#. .#. ###",
    '2': ".##. #..# ...# ..#. .#.. #... ####", '3': "###. ...# ...# .##. ...# ...# ###.",
    '4': "..#. .##. #.#. #..# #### ...# ...#", '5': "#### #... ###. ...# ...# #..# .##.",
    '6': ".##. #... #... ###. #..# #..# .##.", '7': "#### ...# ..#. ..#. .#.. .#.. .#..",
    '8': ".##. #..# #..# .##. #..# #..# .##.", '9': ".##. #..# #..# .### ...# ...# .##.",
}.items():
    g(ch, 1, rows)
g('+', 2, ".#. .#. ### .#. .#.")
g("'", 1, "# #")

ACC = {'acute': "..#. .#..", 'grave': ".#.. ..#.", 'circ': ".##. #..#", 'tilde': ".#.# #.#."}
for base, mark, ch in [('a', 'acute', 'á'), ('a', 'grave', 'à'), ('a', 'circ', 'â'), ('a', 'tilde', 'ã'),
                       ('e', 'acute', 'é'), ('e', 'circ', 'ê'), ('o', 'acute', 'ó'), ('o', 'circ', 'ô'),
                       ('o', 'tilde', 'õ'), ('u', 'acute', 'ú')]:
    G[ch] = (1, ACC[mark].split() + G[base][1])
G['í'] = (1, ".# #. #. #. #. #. #.".split())
G['ç'] = (3, G['c'][1] + "..#. .##.".split())
SPACE_W = 3


def glyph_w(ch):
    if ch == ' ':
        return SPACE_W
    return len(G[ch][1][0])


def text_w(s):
    return sum(glyph_w(c) + 1 for c in s) - 1 if s else 0


def draw_text(img, x, y, s, ink):
    for ch in s:
        if ch != ' ':
            top, rows = G[ch]
            for dy, r in enumerate(rows):
                for dx, c in enumerate(r):
                    if c == '#':
                        img[y + top + dy, x + dx] = ink
        x += glyph_w(ch) + 1
    return x


def wrap(s, width):
    lines, cur = [], ''
    for w in s.split(' '):
        t = (cur + ' ' + w) if cur else w
        if text_w(t) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- paginas
TW, TH = 21, 5                  # area de texto: 21 x 5 tiles (168 x 40 px)
WHITE, NAVY, CYAN = 1, 2, 3


def render_page(name, text):
    img = np.full((TH * 8, TW * 8), NAVY, np.uint8)
    y = 0
    if name:
        draw_text(img, 2, 0, name, CYAN)
    lines = wrap(text, TW * 8 - 4)
    assert len(lines) <= 3, (text, lines)
    for i, ln in enumerate(lines):
        draw_text(img, 2, 10 + i * 10, ln, WHITE)
    tiles = []
    for ty in range(TH):
        for tx in range(TW):
            tiles.append(img[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8])
    return tiles, img


def box_tiles():
    """Tiles da moldura (paleta 0 do BG3): corpo, cantos, bordas e a setinha."""
    t = {}
    z = lambda: np.zeros((8, 8), np.uint8)
    body = np.full((8, 8), NAVY, np.uint8)
    top = z()
    top[4] = CYAN
    top[5:] = NAVY
    left = z()
    left[:, 4] = CYAN
    left[:, 5:] = NAVY
    tl = z()
    tl[5:, 5:] = NAVY
    tl[4, 5:] = CYAN
    tl[5:, 4] = CYAN
    t['BODY'] = body
    t['T'] = top
    t['B'] = top[::-1].copy()
    t['L'] = left
    t['R'] = left[:, ::-1].copy()
    t['TL'] = tl
    t['TR'] = tl[:, ::-1].copy()
    t['BL'] = tl[::-1].copy()
    t['BR'] = tl[::-1, ::-1].copy()
    ar = t['B'].copy()                       # borda de baixo com a setinha (aperte para continuar)
    for i, w in enumerate([5, 3, 1]):
        x0 = (8 - w) // 2
        ar[i + 1, x0:x0 + w] = WHITE
    t['ARROW'] = ar
    return t


BOX_ORDER = ['BODY', 'T', 'B', 'L', 'R', 'TL', 'TR', 'BL', 'BR', 'ARROW']

# roteiro: (retrato, nome, fala, pose do Dante, pose do oValtz)
PORTRAITS = ['D_ANGRY', 'D_CRY', 'D_HAPPY', 'V_TALK', 'V_SWEAT', 'M_ANGRY', 'M_SMILE', 'M_HAPPY', 'PHONE',
             # ref/f8/retratos_final.jpg
             'D_YAY', 'D_CONF', 'D_SAD', 'V_SAD', 'V_CRY', 'M_SHOCK', 'M_WORRY', 'M_WORRY2', 'V_CRY2',
             'M_JOY', 'SAHUR']   # ref/f8/mae_retratos2.jpg (sorrindo, sem telefone)
SCRIPT = [
    ('V_TALK', 'oValtz', 'Vamos pra casa.', 'IDLE0', 'VZ_TALK'),
    ('D_ANGRY', 'Dante', 'Não! Primeiro preciso recuperar meu macarrão!', 'IDLE0', 'VZ_IDLE'),
    ('PHONE', '', 'TRIIIM! TRIIIM!', 'ANGRYPH', 'VZ_IDLE'),
    ('M_ANGRY', 'Mãe', 'Vem pra casa já!', 'PHONE', 'VZ_IDLE'),
    ('D_CRY', 'Dante', 'Mas mãeee...', 'PHONE', 'VZ_IDLE'),
    ('M_SMILE', 'Mãe', 'Não acredito não, Charlene. Tá bom, então derrota logo esses Cuecas Duras...',
     'PHONE', 'VZ_IDLE'),
    ('M_HAPPY', 'Mãe', '...e chega em casa antes do jantar. Te amo.', 'PHONE', 'VZ_IDLE'),
    ('V_SWEAT', 'oValtz', 'Então vou na frente ver se descubro algo, e a gente vai se falando.',
     'IDLE0', 'VZ_SWEAT'),
]


def portrait_img(rgb, al, size=40, bg=(10, 18, 52)):
    """Recorte -> retrato 40x40 opaco sobre o azul da caixa, apoiado embaixo."""
    import sheets as SH
    rgb, al = SH.despill(rgb, al, band=8)          # sem a franja verde do fundo (contorno esverdeado e 2-3 cores gastas)
    h, w = al.shape
    sc = size / float(max(h, w * 0.92))
    nw, nh = max(1, round(w * sc)), max(1, round(h * sc))
    pre = rgb * al[:, :, None]
    P = np.array(Image.fromarray(pre.clip(0, 255).astype(np.uint8)).resize((nw, nh), Image.BOX)).astype(np.float32)
    A = np.array(Image.fromarray((al * 255).astype(np.uint8)).resize((nw, nh), Image.BOX)).astype(np.float32) / 255
    col = P / np.maximum(A, 1e-3)[:, :, None]
    out = np.zeros((size, size, 3), np.float32)
    out[:] = bg
    ox, oy = (size - nw) // 2, size - nh
    for y in range(nh):
        for x in range(nw):
            X, Y = x + ox, y + oy
            if 0 <= X < size and 0 <= Y < size and A[y, x] > 0.5:
                out[Y, X] = col[y, x]
    return out


def quantize_portrait(img, ncol=15):
    im = Image.fromarray(img.clip(0, 255).astype(np.uint8))
    q = im.quantize(colors=ncol, method=Image.MEDIANCUT, kmeans=3, dither=Image.NONE)
    pal = q.getpalette()[:ncol * 3]
    pal = [tuple((v >> 3) << 3 for v in pal[i * 3:i * 3 + 3]) for i in range(ncol)]
    idx = np.array(q, np.uint8) + 1
    frame = np.zeros((48, 48), np.uint8)
    frame[:40, :40] = idx
    return pal, frame


# falas fora da cena da fase 1 (mesma caixa com retrato).
# 'g' = dentro da fase (BG3 2bpp, caixa em cima); 'p' = em cima de uma imagem (BG2 4bpp, caixa embaixo)
SAY = [
    ('SHOUT', 'g', 'D_ANGRY', 'Dante', 'Meu macarrããão!!'),
    ('VALTZ', 'g', 'V_TALK', 'oValtz', 'Sai daqui, Sahur!'),
    ('KID2', 'g', 'V_SAD', 'oValtz', 'Pelo visto cheguei tarde demais...'),
    ('KID3', 'g', 'V_SWEAT', 'oValtz', 'O que é isso?!'),
    ('VP1', 'g', 'D_SAD', 'Dante', 'Pai?! Sou eu, o Dante!'),
    ('VX3', 'g', 'D_CRY', 'Dante', 'Não consigo...'),
    ('MAE1', 'g', 'M_SHOCK', 'Mãe', 'Sai do meu filho!'),
    ('FOTO1', 'g', 'D_CONF', '', 'Um porta-retrato da família...'),
    ('FOTO2', 'g', 'D_CONF', 'Dante', 'Esse é o meu pai...'),
    ('FOTO3', 'g', 'D_CONF', 'Dante', 'Por que ele tem um X no rosto?'),
    ('BOSS1', 'g', 'D_ANGRY', 'Dante', 'O ET quer briga!'),
    ('BOSS2', 'g', 'D_ANGRY', 'Dante', 'O 67 quer briga!'),
    ('BOSS3', 'g', 'D_ANGRY', 'Dante', 'Bluey Exe apareceu!'),
    ('BOSS4', 'g', 'D_ANGRY', 'Dante', 'O Shin apareceu!'),
    ('BOSS5', 'g', 'D_ANGRY', 'Dante', 'O T-Rex apareceu!'),
    ('BOSS6', 'g', 'D_ANGRY', 'Dante', 'O Skibidi Gigante apareceu!'),
    ('SAHUR', 'g', 'SAHUR', 'Sahur', 'Tung tung tung Sahur!'),
    ('VX1', 'g', 'D_SAD', 'Dante', 'O Vírus da Matrix!'),
    ('TRIKE', 'g', 'D_ANGRY', 'Dante', 'Fuja dos raptors!'),
    ('RAGE7', 'g', 'D_YAY', 'Dante', 'O Bombardiro caiu!'),
    ('END1', 'g', 'D_CRY', 'Dante', 'O macarrão escapou!'),
    ('AURA', 'g', 'D_YAY', '', 'Passinho da vitória!'),
    ('WIN2', 'g', 'D_YAY', '', 'Você venceu o 67!'),
    ('WIN3', 'g', 'D_YAY', '', 'Você venceu o Bluey Exe!'),
    ('WIN4', 'g', 'D_YAY', '', 'Você venceu o Shin!'),
    ('WIN5', 'g', 'D_YAY', '', 'Você venceu o T-Rex!'),
    ('WIN6', 'g', 'D_YAY', '', 'Você venceu o Skibidi!'),
    ('WIN7', 'g', 'D_YAY', '', 'Você venceu o Sahur!'),
    ('OUT2', 'g', 'D_YAY', 'Nova roupa: Treinador!', 'L e R trocam a roupa.'),
    ('OUT3', 'g', 'D_YAY', 'Nova roupa: Pirata!', 'L e R trocam a roupa.'),
    ('OUT4', 'g', 'D_YAY', 'Nova roupa: Mega Man!', 'L e R trocam a roupa.'),
    ('OUT5', 'g', 'D_YAY', 'Nova roupa: Dragon Ball!', 'L e R trocam a roupa.'),
    ('OUT6', 'g', 'D_YAY', 'Nova roupa: Chapolin!', 'L e R trocam a roupa.'),
    ('MAC', 'g', 'D_YAY', '', 'Recuperou o macarrão!'),
    ('VIT', 'g', 'D_YAY', '', 'Vitória da família!'),
    ('MAE2', 'g', 'M_SHOCK', 'Mãe', 'Toma essa!!'),
    ('MAE3', 'g', 'D_YAY', '', 'O Vírus sumiu!'),
    ('SOMB1', 'g', 'D_CONF', 'Dante', 'O que é isso? Que sombra é essa?'),
    ('SOMB1B', 'g', 'D_ANGRY', 'Dante', 'Ela fugiu! Vou atrás dela.'),
    ('FIN1', 'g', 'D_CONF', 'Dante', 'O que aconteceu? Está tudo quebrado?'),
    ('FIN2', 'g', 'D_SAD', 'Dante', 'Os inimigos estão diferentes... parecem possuídos por algo.'),
    ('SOMB2', 'g', 'D_SAD', '', 'A sombra pegou o papai!'),
    ('VP2', 'g', 'D_SAD', '', 'A sombra saiu do papai!'),
    ('BAU2', 'g', 'D_YAY', 'Novo poder: farmar aura!', 'Segure Y parado para formar aura. Soco carregado mais forte!'),
    ('BAU3', 'g', 'D_YAY', 'Novo poder: dash no ar!', 'Aperte A para dar o dash, até no ar.'),
    ('BAU4', 'g', 'D_YAY', 'Novo poder: pulo duplo!', 'No ar, aperte B de novo.'),
    ('BAU5', 'g', 'D_YAY', 'Novo poder: pulo na cabeça!', 'Pise nos inimigos sem tomar dano.'),
    ('BAU6', 'g', 'D_YAY', 'Novo poder: pisão!', 'No ar, aperte baixo + Y.'),
    ('HOME1', 'p', 'D_YAY', 'Dante', 'Voltei, mamãe!'),
    ('HOME2', 'p', 'D_CONF', 'Dante', 'Ué, cadê o papai?'),
    ('HOME3', 'p', 'M_WORRY', 'Mãe', 'Achei que ele estava com você!'),
    ('DAD1', 'p', 'V_TALK', 'oValtz', 'Nem adianta tentar me forçar...'),
    ('DAD2', 'p', 'V_TALK', 'oValtz', 'Não vou gravar um vídeo pedindo socorro!'),
    ('END1', 'p', 'D_YAY', 'Dante', 'Paaaaai!'),
    ('END2', 'p', 'V_CRY2', 'oValtz', 'Você me salvou, filho!'),
    ('END3', 'p', 'M_JOY', 'Mãe', 'Vamos pra casa. O jantar está esfriando!'),
]
